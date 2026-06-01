"""
routes/books.py — Book Search & Browse Routes  (Owner: Amshu)
==============================================================
Provides the home page, search functionality, and book detail view.

Routes:
  GET /             — Home page with search form (Req 2.1)
  GET /search       — Search results filtered by title/author/ISBN (Req 2.1–2.3)
  GET /book/<id>    — Full book details and availability (Req 2.4, 2.5)
"""

from flask import Blueprint, render_template, request
from models import Book

books_bp = Blueprint('books', __name__)


@books_bp.route('/')
def index():
    """Render the home/search page (Req 2.1).

    The search form on this page submits to /search with GET parameters.
    """
    return render_template('index.html')


@books_bp.route('/search')
def search():
    """Search the catalog by title, author, or ISBN (Req 2.1 – 2.3).

    Query parameters:
      q      — the search term entered by the user
      filter — one of: all | title | author | isbn (defaults to 'all')

    Returns a page listing matching books with availability indicators (Req 2.4).
    An empty query string returns an empty results page rather than all books.
    """
    query     = request.args.get('q', '').strip()
    filter_by = request.args.get('filter', 'all')
    books     = []

    if query:
        like = f'%{query}%'  # SQL LIKE pattern for partial matching

        if filter_by == 'title':
            # Search only the title column (Req 2.1)
            books = Book.query.filter(Book.title.ilike(like)).all()
        elif filter_by == 'author':
            # Search only the author column (Req 2.2)
            books = Book.query.filter(Book.author.ilike(like)).all()
        elif filter_by == 'isbn':
            # Search only the ISBN column (Req 2.3)
            books = Book.query.filter(Book.isbn.ilike(like)).all()
        else:
            # Default: search across all three fields with OR logic
            books = Book.query.filter(
                Book.title.ilike(like)  |
                Book.author.ilike(like) |
                Book.isbn.ilike(like)
            ).all()

    return render_template(
        'books/search_results.html',
        books=books,
        query=query,
        filter_by=filter_by
    )


@books_bp.route('/book/<int:book_id>')
def detail(book_id):
    """Display full details for a single book (Req 2.5).

    Shows title, author, ISBN, description, and current availability (Req 2.4).
    Logged-in patrons see a Checkout button if the book is available.
    Returns 404 if the book ID does not exist.
    """
    book = Book.query.get_or_404(book_id)
    return render_template('books/detail.html', book=book)
