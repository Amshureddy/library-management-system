"""
models.py — SQLAlchemy Database Models
========================================
Defines the four core database tables for the Library Management System
as Python classes, matching the class diagram from Part 2:

  User  ──(1 to 0..*)──  Checkout  ──(1 to 0..*)──  Notification
  Book  ──(1 to 0..*)──  Checkout

Enumerations:
  Role             — PATRON | LIBRARIAN  (stored on User)
  NotificationType — DUE_REMINDER | OVERDUE_ALERT  (stored on Notification)
"""

from datetime import datetime
from enum import Enum
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

# Shared SQLAlchemy instance — initialised in app.py via db.init_app(app)
db = SQLAlchemy()


# ── Enumerations ──────────────────────────────────────────────────────────────

class Role(str, Enum):
    """User roles that control access to librarian-only features."""
    PATRON    = 'PATRON'
    LIBRARIAN = 'LIBRARIAN'


class NotificationType(str, Enum):
    """Types of automated email notifications sent by the scheduler."""
    DUE_REMINDER  = 'DUE_REMINDER'   # Sent 3 days before due date (Req 4.1)
    OVERDUE_ALERT = 'OVERDUE_ALERT'  # Sent when book is past due date (Req 4.2)


# ── User Model ─────────────────────────────────────────────────────────────────

class User(UserMixin, db.Model):
    """Represents both Library Patrons and Librarians (Req 1.1 – 1.4, 5.1).

    Inherits UserMixin so Flask-Login can track the logged-in user via
    session. The role field determines which routes are accessible.

    Attributes:
        id            -- Auto-increment primary key
        name          -- Full name displayed in the UI
        email         -- Unique login identifier
        password_hash -- bcrypt hash of the user's password (never plain text, Req 6.2)
        role          -- PATRON or LIBRARIAN enum value
        checkouts     -- Backref to all Checkout records for this user
    """
    __tablename__ = 'users'

    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(100), nullable=False)
    email         = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role          = db.Column(db.String(20), nullable=False, default=Role.PATRON)

    # One user can have many checkout records (Req 3.4)
    checkouts = db.relationship('Checkout', backref='user', lazy=True)

    def is_librarian(self):
        """Return True if this user has the LIBRARIAN role (Req 5.1)."""
        return self.role == Role.LIBRARIAN


# ── Book Model ─────────────────────────────────────────────────────────────────

class Book(db.Model):
    """Represents a book in the library catalog (Req 2.1 – 2.5, 5.2 – 5.4).

    Attributes:
        id           -- Auto-increment primary key
        title        -- Book title (searchable, Req 2.1)
        author       -- Book author (searchable, Req 2.2)
        isbn         -- Unique ISBN (searchable, Req 2.3)
        description  -- Optional longer description shown on the detail page
        is_available -- True while the book is not checked out (Req 2.4, 3.1)
        checkouts    -- Backref to all Checkout records for this book
    """
    __tablename__ = 'books'

    id           = db.Column(db.Integer, primary_key=True)
    title        = db.Column(db.String(200), nullable=False)
    author       = db.Column(db.String(150), nullable=False)
    isbn         = db.Column(db.String(20), unique=True, nullable=False)
    description  = db.Column(db.Text, default='')
    is_available = db.Column(db.Boolean, default=True, nullable=False)

    # One book can appear in many checkout records (Req 5.5)
    checkouts = db.relationship('Checkout', backref='book', lazy=True)


# ── Checkout Model ─────────────────────────────────────────────────────────────

class Checkout(db.Model):
    """Links a User to a Book for a borrowing period (Req 3.1 – 3.5).

    Created when a patron checks out a book. Closed by setting return_date
    when the book is returned. The is_overdue flag is set by the nightly
    scheduler job (Req 4.2).

    Attributes:
        id            -- Auto-increment primary key
        user_id       -- FK to the borrowing User
        book_id       -- FK to the borrowed Book
        checkout_date -- Timestamp when checkout occurred (defaults to now)
        due_date      -- Due date = checkout_date + 14 days (Req 3.2)
        return_date   -- Timestamp when book was returned; NULL if still out
        is_overdue    -- True once due_date has passed without return (Req 4.2)
        notifications -- Backref to Notification records for this checkout
    """
    __tablename__ = 'checkouts'

    id            = db.Column(db.Integer, primary_key=True)
    user_id       = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    book_id       = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    checkout_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    due_date      = db.Column(db.DateTime, nullable=False)
    return_date   = db.Column(db.DateTime, nullable=True)
    is_overdue    = db.Column(db.Boolean, default=False, nullable=False)

    # One checkout can generate multiple notifications (e.g., reminder then alert)
    notifications = db.relationship('Notification', backref='checkout', lazy=True)

    @property
    def is_active(self):
        """Return True if the book has not yet been returned."""
        return self.return_date is None


# ── Notification Model ─────────────────────────────────────────────────────────

class Notification(db.Model):
    """Records automated email notifications sent to patrons (Req 4.1 – 4.2).

    Created by the scheduler (scheduler.py) when a book is due soon or
    overdue. The is_sent flag prevents duplicate emails from being sent
    on subsequent scheduler runs.

    Attributes:
        id          -- Auto-increment primary key
        checkout_id -- FK to the related Checkout record
        type        -- DUE_REMINDER or OVERDUE_ALERT enum value
        sent_date   -- Timestamp when the notification was created
        is_sent     -- True if the email was successfully delivered
    """
    __tablename__ = 'notifications'

    id          = db.Column(db.Integer, primary_key=True)
    checkout_id = db.Column(db.Integer, db.ForeignKey('checkouts.id'), nullable=False)
    type        = db.Column(db.String(30), nullable=False)
    sent_date   = db.Column(db.DateTime, default=datetime.utcnow)
    is_sent     = db.Column(db.Boolean, default=False)
