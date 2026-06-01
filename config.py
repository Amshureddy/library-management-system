"""
config.py — Application Configuration
======================================
Loads environment variables from .env using python-dotenv and exposes
them as a Config class consumed by the Flask app factory in app.py.

Environment variables are read at import time so that a missing .env
file simply falls back to the hardcoded defaults (safe for local dev).
"""

import os
from dotenv import load_dotenv

# Load variables from .env into os.environ before reading them
load_dotenv()

class Config:
    """Central configuration class for the Flask application.

    All settings are pulled from environment variables so that
    sensitive values (SECRET_KEY, mail credentials) are never
    hard-coded in source control.
    """

    # Flask secret key — used to sign session cookies
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key')

    # SQLAlchemy database URI — defaults to a local SQLite file
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///library.db')

    # Disable modification tracking to save memory (not needed with SQLAlchemy 2.x)
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ── Flask-Mail settings (SMTP) ──────────────────────────────────────────
    MAIL_SERVER   = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT     = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS  = os.environ.get('MAIL_USE_TLS', 'True') == 'True'
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER')
