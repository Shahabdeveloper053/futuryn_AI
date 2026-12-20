"""Lightweight security helpers: CSRF protection and login guard decorator."""

from functools import wraps
import secrets

from flask import abort, flash, redirect, request, session, url_for


def get_csrf_token() -> str:
    """Return the current session's CSRF token, creating one if absent."""
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_hex(32)
        session["_csrf_token"] = token
    return token


def verify_csrf_token() -> None:
    """Abort with HTTP 400 if the submitted CSRF token does not match session."""
    expected = session.get("_csrf_token")
    submitted = request.form.get("csrf_token", "")
    if not expected or not secrets.compare_digest(expected, submitted):
        abort(400, description="Invalid or missing CSRF token. Please refresh and try again.")


def login_required(view_func):
    """Redirect unauthenticated visitors to the login page."""

    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access your dashboard.", "warning")
            return redirect(url_for("auth.login", next=request.path))
        return view_func(*args, **kwargs)

    return wrapped
