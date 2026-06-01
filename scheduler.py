"""
scheduler.py — Automated Email Notification Scheduler  (Owner: Dhanushree)
============================================================================
Uses APScheduler to run a background job once per day at midnight UTC.

The job performs two checks against the database:
  1. DUE_REMINDER  — books due within the next 3 days (Req 4.1)
  2. OVERDUE_ALERT — books past their due date (Req 4.2, sets is_overdue=True)

For each qualifying checkout, an email is sent via Flask-Mail and a
Notification record is created with is_sent=True to prevent duplicate
emails on subsequent job runs.

If email delivery fails (e.g. SMTP not configured), the error is logged
and the job continues — the overdue flag in the database is still set,
so the UI warning (Req 4.3) will still appear even without email.
"""

from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from flask_mail import Message


def send_due_reminders(app, mail):
    """Nightly job: send DUE_REMINDER and OVERDUE_ALERT emails.

    Must be called with the Flask app context so SQLAlchemy queries work.
    The `app` argument is used to push an app context manually since
    APScheduler runs this in a separate thread.

    Args:
        app  -- the Flask application instance (from create_app())
        mail -- the Flask-Mail extension instance
    """
    with app.app_context():
        # Import models inside the function to avoid circular import issues
        from models import db, Checkout, Notification, NotificationType

        now                = datetime.utcnow()
        reminder_threshold = now + timedelta(days=3)  # 3-day window for reminders

        # ── Step 1: Send DUE_REMINDER for books due in ≤ 3 days ──────────
        due_soon = Checkout.query.filter(
            Checkout.return_date.is_(None),       # not yet returned
            Checkout.due_date <= reminder_threshold,  # due within 3 days
            Checkout.due_date > now               # not already overdue
        ).all()

        for c in due_soon:
            # Skip if a reminder has already been sent for this checkout
            already_sent = Notification.query.filter_by(
                checkout_id=c.id,
                type=NotificationType.DUE_REMINDER,
                is_sent=True
            ).first()
            if already_sent:
                continue

            try:
                msg = Message(
                    subject='Library Book Due Soon',
                    recipients=[c.user.email],
                    body=(
                        f'Dear {c.user.name},\n\n'
                        f'Your book "{c.book.title}" is due on '
                        f'{c.due_date.strftime("%B %d, %Y")}.\n'
                        f'Please return it on time to avoid overdue charges.\n\n'
                        f'— UniLibrary'
                    )
                )
                mail.send(msg)

                # Record that the notification was sent
                notif = Notification(
                    checkout_id=c.id,
                    type=NotificationType.DUE_REMINDER,
                    is_sent=True
                )
                db.session.add(notif)

            except Exception as e:
                # Log error but don't abort — continue processing other checkouts
                print(f'[Scheduler] DUE_REMINDER failed for {c.user.email}: {e}')

        # ── Step 2: Send OVERDUE_ALERT for books past due date ────────────
        overdue_checkouts = Checkout.query.filter(
            Checkout.return_date.is_(None),   # still not returned
            Checkout.due_date < now           # due date has passed
        ).all()

        for c in overdue_checkouts:
            # Mark the checkout record as overdue in the database (Req 4.2)
            c.is_overdue = True

            # Skip if an overdue alert has already been sent
            already_sent = Notification.query.filter_by(
                checkout_id=c.id,
                type=NotificationType.OVERDUE_ALERT,
                is_sent=True
            ).first()
            if already_sent:
                continue

            try:
                msg = Message(
                    subject='Library Book Overdue Notice',
                    recipients=[c.user.email],
                    body=(
                        f'Dear {c.user.name},\n\n'
                        f'Your book "{c.book.title}" was due on '
                        f'{c.due_date.strftime("%B %d, %Y")} and is now overdue.\n'
                        f'Please return it as soon as possible.\n\n'
                        f'— UniLibrary'
                    )
                )
                mail.send(msg)

                # Record the overdue notification
                notif = Notification(
                    checkout_id=c.id,
                    type=NotificationType.OVERDUE_ALERT,
                    is_sent=True
                )
                db.session.add(notif)

            except Exception as e:
                print(f'[Scheduler] OVERDUE_ALERT failed for {c.user.email}: {e}')

        # Commit all changes (is_overdue flags + Notification records) at once
        db.session.commit()


def start_scheduler(app, mail):
    """Create and start the APScheduler background scheduler.

    Adds the daily notification job and starts the scheduler in the
    background so it doesn't block the Flask development server.

    Args:
        app  -- Flask application instance
        mail -- Flask-Mail extension instance
    """
    scheduler = BackgroundScheduler()

    # Run send_due_reminders every day at 00:00 UTC
    scheduler.add_job(
        func=send_due_reminders,
        args=[app, mail],
        trigger='cron',
        hour=0,
        minute=0,
        id='daily_notifications'
    )

    scheduler.start()
    print('[Scheduler] Daily notification job started (runs at midnight UTC).')
