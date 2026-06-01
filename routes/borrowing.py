"""
routes/borrowing.py — Borrowing & Return Routes  (Owner: Sathvika)
===================================================================
Handles book checkout, book return, and the patron's "My Books" page.

Routes:
  POST /checkout/<book_id>       — Check out an available book (Req 3.1, 3.2)
  POST /return/<checkout_id>     — Return a borrowed book (Req 3.3)
  GET  /my-books                 — View active loans and history (Req 3.4, 3.5)

Business rules:
  - Due date is set to checkout date + 14 days (Req 3.2)
  - A book marked unavailable cannot be checked out (Req 3.1 alt flow)
  - A patron cannot check out the same book twice simultaneously
  - Overdue loans are highlighted in red on the My Books page (Req 4.3)
"""

from datetime import datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Book, Checkout

borrowing_bp = Blueprint('borrowing', __name__)


@borrowing_bp.route('/checkout/<int:book_id>', methods=['POST'])
@login_required
def checkout(book_id):
    """Check out an available book for 14 days (Req 3.1, 3.2).

    Creates a Checkout record and marks the book as unavailable.
    Redirects to My Books on success, or back to the detail page
    with an error flash if the book is not available.
    """
    book = Book.query.get_or_404(book_id)

    # Enforce availability — cannot checkout a book already on loan (Req 3.1 alt flow)
    if not book.is_available:
        flash('This book is not available for checkout.', 'danger')
        return redirect(url_for('books.detail', book_id=book_id))

    # Prevent duplicate checkouts by the same patron for the same book
    existing = Checkout.query.filter_by(
        user_id=current_user.id,
        book_id=book_id,
        return_date=None  # return_date=None means the book hasn't been returned
    ).first()
    if existing:
        flash('You already have this book checked out.', 'warning')
        return redirect(url_for('books.detail', book_id=book_id))

    # Set due date to 14 days from today (Req 3.2)
    due = datetime.utcnow() + timedelta(days=14)

    checkout_record = Checkout(
        user_id=current_user.id,
        book_id=book_id,
        due_date=due
    )

    # Mark book as unavailable so no one else can check it out
    book.is_available = False

    db.session.add(checkout_record)
    db.session.commit()

    flash(f'"{book.title}" checked out! Due by {due.strftime("%B %d, %Y")}.', 'success')
    return redirect(url_for('borrowing.my_books'))


@borrowing_bp.route('/return/<int:checkout_id>', methods=['POST'])
@login_required
def return_book(checkout_id):
    """Return a borrowed book (Req 3.3).

    Records the return date on the Checkout and marks the Book as
    available again so other patrons can borrow it.
    """
    checkout_record = Checkout.query.get_or_404(checkout_id)

    # Security check — patrons can only return their own books
    if checkout_record.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('borrowing.my_books'))

    # Guard against returning an already-returned book
    if checkout_record.return_date:
        flash('This book has already been returned.', 'warning')
        return redirect(url_for('borrowing.my_books'))

    # Record the return and restore availability
    checkout_record.return_date = datetime.utcnow()
    checkout_record.book.is_available = True

    db.session.commit()
    flash(f'"{checkout_record.book.title}" returned successfully.', 'success')
    return redirect(url_for('borrowing.my_books'))


@borrowing_bp.route('/my-books')
@login_required
def my_books():
    """Show the current patron's active loans and borrowing history (Req 3.4, 3.5).

    Active loans (return_date IS NULL) are separated from history.
    Overdue loans are flagged in red in the template (Req 4.3).
    The current UTC time is passed to the template so overdue detection
    can be done in Jinja without an extra database query.
    """
    now = datetime.utcnow()

    # Active = not yet returned
    active = Checkout.query.filter_by(
        user_id=current_user.id,
        return_date=None
    ).all()

    # History = previously returned, most recent first
    history = Checkout.query.filter(
        Checkout.user_id == current_user.id,
        Checkout.return_date.isnot(None)
    ).order_by(Checkout.return_date.desc()).all()

    return render_template('user/my_books.html', active=active, history=history, now=now)
