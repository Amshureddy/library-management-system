"""
app.py — Flask Application Factory
=====================================
Creates and configures the Flask application using the factory pattern.
This pattern allows the app to be created multiple times with different
configs (e.g., testing vs. production) without import-time side effects.

Extensions initialised here:
  - SQLAlchemy  (db)        — ORM for SQLite database
  - Flask-Bcrypt (bcrypt)   — Password hashing
  - Flask-Mail  (mail)      — Email sending for notifications
  - Flask-Login (login_mgr) — Session management for authenticated users

Blueprints registered:
  - auth_bp      — /register, /login, /logout, /profile
  - books_bp     — /, /search, /book/<id>
  - borrowing_bp — /checkout/<id>, /return/<id>, /my-books
  - admin_bp     — /admin/* (librarian-only)
"""

from flask import Flask
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_mail import Mail
from config import Config
from models import db, User

# ── Extension instances (bound to app inside create_app) ──────────────────────
bcrypt     = Bcrypt()
mail       = Mail()
login_manager = LoginManager()

# Redirect unauthenticated users to the login page
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'


def create_app():
    """Application factory — creates and returns a configured Flask app.

    Initialises all extensions, registers blueprints, and creates the
    database tables if they don't already exist.
    """
    app = Flask(__name__)
    app.config.from_object(Config)

    # Bind extensions to this app instance
    db.init_app(app)
    bcrypt.init_app(app)
    mail.init_app(app)
    login_manager.init_app(app)

    # ── Register route blueprints ──────────────────────────────────────────
    from routes.auth     import auth_bp
    from routes.books    import books_bp
    from routes.borrowing import borrowing_bp
    from routes.admin    import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(books_bp)
    app.register_blueprint(borrowing_bp)
    app.register_blueprint(admin_bp)

    # Create all database tables defined in models.py on first run
    with app.app_context():
        db.create_all()

    return app


@login_manager.user_loader
def load_user(user_id):
    """Tell Flask-Login how to reload the user object from the session.

    Called on every request where a user may be logged in. Returns the
    User model instance for the given ID, or None if not found.
    """
    return db.session.get(User, int(user_id))


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == '__main__':
    app = create_app()

    # Start the APScheduler background job for daily email notifications
    from scheduler import start_scheduler
    start_scheduler(app, mail)

    # debug=True enables hot-reload and the Werkzeug debugger (dev only)
    app.run(debug=True)
