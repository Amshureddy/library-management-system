"""
routes/auth.py — Authentication Routes  (Owner: Vaishnavi)
============================================================
Handles user registration, login, logout, and profile management.

Routes:
  GET/POST /register — Create a new patron account (Req 1.1)
  GET/POST /login    — Authenticate and start a session (Req 1.2)
  GET      /logout   — End the current session (Req 1.3)
  GET/POST /profile  — View and edit name/password (Req 1.4)
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, Role
from app import bcrypt

# Blueprint prefix — all routes in this file are registered without a URL prefix
auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Register a new Library Patron account (Req 1.1).

    GET  — renders the registration form.
    POST — validates fields, checks for duplicate email, hashes the
           password with bcrypt, and creates the User record.
    """
    # Redirect already-authenticated users away from the register page
    if current_user.is_authenticated:
        return redirect(url_for('books.index'))

    if request.method == 'POST':
        name     = request.form.get('name', '').strip()
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')

        # ── Field validation ───────────────────────────────────────────────
        if not name or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('auth/register.html')

        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('auth/register.html')

        # Enforce unique email addresses (Req 1.1 alternative flow)
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return render_template('auth/register.html')

        # Hash password before storing — never save plain text (Req 6.2)
        hashed = bcrypt.generate_password_hash(password).decode('utf-8')
        user   = User(name=name, email=email, password_hash=hashed, role=Role.PATRON)
        db.session.add(user)
        db.session.commit()

        flash('Account created! Please log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Log in an existing user and start a Flask-Login session (Req 1.2).

    GET  — renders the login form.
    POST — looks up the user by email, verifies the bcrypt password hash,
           and calls login_user() to create the session cookie.
    """
    if current_user.is_authenticated:
        return redirect(url_for('books.index'))

    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email).first()

        # Verify password hash — use a single generic error to prevent
        # user enumeration attacks
        if user and bcrypt.check_password_hash(user.password_hash, password):
            login_user(user)
            # Honour the ?next= redirect set by @login_required
            next_page = request.args.get('next')
            flash(f'Welcome back, {user.name}!', 'success')
            return redirect(next_page or url_for('books.index'))

        flash('Invalid email or password.', 'danger')

    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """End the current user session (Req 1.3)."""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """View and edit the logged-in user's profile (Req 1.4).

    GET  — renders the profile form pre-filled with current values.
    POST — updates the user's name and optionally their password.
           Password change requires providing the current password first.
    """
    if request.method == 'POST':
        name             = request.form.get('name', '').strip()
        current_password = request.form.get('current_password', '')
        new_password     = request.form.get('new_password', '')
        confirm_new      = request.form.get('confirm_new_password', '')

        if not name:
            flash('Name cannot be empty.', 'danger')
            return render_template('user/profile.html')

        # Update display name
        current_user.name = name

        # Only change password if the user filled in the new password field
        if new_password:
            # Verify current password before allowing a change (security)
            if not bcrypt.check_password_hash(current_user.password_hash, current_password):
                flash('Current password is incorrect.', 'danger')
                return render_template('user/profile.html')

            if new_password != confirm_new:
                flash('New passwords do not match.', 'danger')
                return render_template('user/profile.html')

            if len(new_password) < 6:
                flash('New password must be at least 6 characters.', 'danger')
                return render_template('user/profile.html')

            # Store new bcrypt hash
            current_user.password_hash = bcrypt.generate_password_hash(new_password).decode('utf-8')

        db.session.commit()
        flash('Profile updated successfully.', 'success')

    return render_template('user/profile.html')
