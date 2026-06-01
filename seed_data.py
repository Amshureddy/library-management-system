"""
Run once to populate the database with sample data.
Usage: python seed_data.py
Creates:
  - 1 librarian: admin@library.edu / admin123
  - 1 patron:    student@university.edu / student123
  - 10 sample books
"""
from app import create_app, bcrypt
from models import db, User, Book, Role

app = create_app()

with app.app_context():
    db.create_all()

    # Admin / librarian account
    if not User.query.filter_by(email='admin@library.edu').first():
        admin = User(
            name='Library Admin',
            email='admin@library.edu',
            password_hash=bcrypt.generate_password_hash('admin123').decode('utf-8'),
            role=Role.LIBRARIAN
        )
        db.session.add(admin)

    # Sample patron
    if not User.query.filter_by(email='student@university.edu').first():
        patron = User(
            name='Jane Student',
            email='student@university.edu',
            password_hash=bcrypt.generate_password_hash('student123').decode('utf-8'),
            role=Role.PATRON
        )
        db.session.add(patron)

    # Sample books
    sample_books = [
        ('Clean Code', 'Robert C. Martin', '9780132350884',
         'A handbook of agile software craftsmanship.'),
        ('The Pragmatic Programmer', 'Andrew Hunt & David Thomas', '9780201616224',
         'Your journey to mastery.'),
        ('Design Patterns', 'Gang of Four', '9780201633610',
         'Elements of reusable object-oriented software.'),
        ('Introduction to Algorithms', 'Cormen et al.', '9780262033848',
         'The standard algorithms textbook.'),
        ('Python Crash Course', 'Eric Matthes', '9781593279288',
         'A hands-on, project-based introduction to Python.'),
        ('Fluent Python', 'Luciano Ramalho', '9781491946008',
         'Clear, concise, and effective Python programming.'),
        ('Database System Concepts', 'Silberschatz et al.', '9780078022159',
         'Comprehensive introduction to database systems.'),
        ('Operating System Concepts', 'Silberschatz et al.', '9781118063330',
         'The dinosaur book — classic OS textbook.'),
        ('Computer Networks', 'Andrew Tanenbaum', '9780132126953',
         'A top-down approach to modern networking.'),
        ('Artificial Intelligence', 'Stuart Russell & Peter Norvig', '9780134610993',
         'A modern approach to AI.'),
    ]

    for title, author, isbn, desc in sample_books:
        if not Book.query.filter_by(isbn=isbn).first():
            db.session.add(Book(title=title, author=author, isbn=isbn, description=desc))

    db.session.commit()
    print('Seed data loaded successfully!')
    print('Librarian: admin@library.edu / admin123')
    print('Patron:    student@university.edu / student123')
