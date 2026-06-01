"""
routes/admin.py — Librarian / Admin Routes  (Owner: Maheswari)
================================================================
All routes in this blueprint are restricted to users with the LIBRARIAN role.
A custom decorator `librarian_required` enforces this on every route.

Routes (all prefixed with /admin):
  GET          /admin/             — Dashboard with statistics (Req 5.1)
  GET/POST     /admin/add-book     — Add a new book to inventory (Req 5.2)
  GET/POST     /admin/edit-book/<id> — Edit an existing book (Req 5.4)
  POST         /admin/delete-book/<id> — Delete a book (Req 5.3)
  GET          /admin/checkouts    — View all checkouts (Req 5.5, 5.6)
  GET          /admin/checkouts?filter=overdue — Filter to overdue only (Req 5.7)
"""

from datetime import datetime
from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Book, Checkout, User

# All routes in this blueprint are mounted under /admin
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def librarian_required(f):
    """Decorator that restricts a route to LIBRARIAN role users only (Req 5.1).

    Applied on top of @login_required so unauthenticated users are first
    redirected to login, then role is checked.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_librarian():
            flash('Access denied. Librarians only.', 'danger')
            return redirect(url_for('books.index'))
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/')
@login_required
@librarian_required
def dashboard():
    """Admin dashboard showing summary statistics and the full book list (Req 5.1).

    Statistics displayed:
      - Total books in catalog
      - Currently available books
      - Active (unreturned) checkouts
      - Overdue checkouts
      - Total registered users
    """
    total_books      = Book.query.count()
    available_books  = Book.query.filter_by(is_available=True).count()
    active_checkouts = Checkout.query.filter_by(return_date=None).count()

    # Count checkouts where due_date has passed and book is not returned
    overdue = Checkout.query.filter(
        Checkout.return_date.is_(None),
        Checkout.due_date < datetime.utcnow()
    ).count()

    total_users = User.query.count()

    # Fetch all books ordered alphabetically for the book management table
    books_list = Book.query.order_by(Book.title).all()

    return render_template('admin/dashboard.html',
        total_books=total_books,
        available_books=available_books,
        active_checkouts=active_checkouts,
        overdue=overdue,
        total_users=total_users,
        books_list=books_list
    )


@admin_bp.route('/add-book', methods=['GET', 'POST'])
@login_required
@librarian_required
def add_book():
    """Add a new book to the library inventory (Req 5.2).

    GET  — renders the add book form.
    POST — validates required fields, checks for duplicate ISBN,
           then persists the new Book with is_available=True.
    """
    if request.method == 'POST':
        title       = request.form.get('title', '').strip()
        author      = request.form.get('author', '').strip()
        isbn        = request.form.get('isbn', '').strip()
        description = request.form.get('description', '').strip()

        # All three key fields are required
        if not title or not author or not isbn:
            flash('Title, author, and ISBN are required.', 'danger')
            return render_template('admin/add_book.html')

        # ISBN must be unique across the catalog (Req 5.2 alt flow)
        if Book.query.filter_by(isbn=isbn).first():
            flash('A book with this ISBN already exists.', 'danger')
            return render_template('admin/add_book.html')

        # New books default to Available (is_available=True)
        book = Book(title=title, author=author, isbn=isbn, description=description)
        db.session.add(book)
        db.session.commit()

        flash(f'"{title}" added successfully.', 'success')
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/add_book.html')


@admin_bp.route('/edit-book/<int:book_id>', methods=['GET', 'POST'])
@login_required
@librarian_required
def edit_book(book_id):
    """Edit an existing book's details (Req 5.4).

    GET  — renders the edit form pre-filled with current values.
    POST — validates changes and updates the database record.
           ISBN uniqueness is re-checked, excluding the current book.
    """
    book = Book.query.get_or_404(book_id)

    if request.method == 'POST':
        title       = request.form.get('title', '').strip()
        author      = request.form.get('author', '').strip()
        isbn        = request.form.get('isbn', '').strip()
        description = request.form.get('description', '').strip()

        if not title or not author or not isbn:
            flash('Title, author, and ISBN are required.', 'danger')
            return render_template('admin/edit_book.html', book=book)

        # Check ISBN uniqueness excluding the book being edited
        existing = Book.query.filter_by(isbn=isbn).first()
        if existing and existing.id != book.id:
            flash('Another book with this ISBN already exists.', 'danger')
            return render_template('admin/edit_book.html', book=book)

        # Apply changes
        book.title       = title
        book.author      = author
        book.isbn        = isbn
        book.description = description
        db.session.commit()

        flash(f'"{title}" updated successfully.', 'success')
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/edit_book.html', book=book)


@admin_bp.route('/delete-book/<int:book_id>', methods=['POST'])
@login_required
@librarian_required
def delete_book(book_id):
    """Delete a book from inventory (Req 5.3).

    Blocks deletion if the book is currently checked out — removing a
    book while a patron still has it would corrupt the Checkout record.
    """
    book = Book.query.get_or_404(book_id)

    # Prevent deletion of currently borrowed books (Req 5.3 guard)
    active = Checkout.query.filter_by(book_id=book_id, return_date=None).first()
    if active:
        flash(f'Cannot delete "{book.title}" — it is currently checked out.', 'danger')
        return redirect(url_for('admin.dashboard'))

    db.session.delete(book)
    db.session.commit()
    flash(f'"{book.title}" deleted.', 'success')
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/checkouts')
@login_required
@librarian_required
def checkouts():
    """View all checkout records with optional filtering (Req 5.5 – 5.7).

    Query parameter:
      filter — 'all' (default) | 'active' | 'overdue'

    'overdue' filter satisfies Req 5.7 (View Overdue Borrowers).
    Results are ordered most-recent first.
    """
    filter_by = request.args.get('filter', 'all')
    now       = datetime.utcnow()

    query = Checkout.query

    if filter_by == 'overdue':
        # Books past due date that have not been returned (Req 5.7)
        query = query.filter(
            Checkout.return_date.is_(None),
            Checkout.due_date < now
        )
    elif filter_by == 'active':
        # All unreturned books regardless of due date
        query = query.filter(Checkout.return_date.is_(None))

    checkouts_list = query.order_by(Checkout.checkout_date.desc()).all()

    return render_template(
        'admin/checkouts.html',
        checkouts=checkouts_list,
        filter_by=filter_by,
        now=now
    )
