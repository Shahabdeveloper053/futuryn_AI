"""Authentication blueprint: Register, Login, and Logout."""

from urllib.parse import urlsplit

import MySQLdb
from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from app.security import verify_csrf_token
from app.services.auth_service import AuthService, DuplicateEmailError

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


def _safe_next_url(next_arg: str | None) -> str:
    """Allow only relative internal redirects after login (prevents open redirects)."""
    if not next_arg:
        return url_for("main.dashboard")
    parsed = urlsplit(next_arg)
    if parsed.scheme or parsed.netloc or not next_arg.startswith("/"):
        return url_for("main.dashboard")
    return next_arg


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("main.dashboard"))

    form_data = {"full_name": "", "email": ""}

    if request.method == "POST":
        verify_csrf_token()
        full_name = request.form.get("full_name", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        form_data = {"full_name": full_name.strip(), "email": email.strip()}

        auth_service = AuthService(current_app.db)
        errors = auth_service.validate_registration(
            full_name, email, password, confirm_password
        )
        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("auth/register.html", form_data=form_data), 400

        try:
            auth_service.register_user(full_name, email, password)
            flash("Account created successfully! Please log in to continue.", "success")
            return redirect(url_for("auth.login"))
        except DuplicateEmailError as exc:
            flash(str(exc), "warning")
            return render_template("auth/register.html", form_data=form_data), 409
        except MySQLdb.Error:
            current_app.logger.exception("Database error during registration")
            flash(
                "Could not connect to the database. Please make sure MySQL is running and initialized.",
                "danger",
            )
            return render_template("auth/register.html", form_data=form_data), 503

    return render_template("auth/register.html", form_data=form_data)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("main.dashboard"))

    email_value = ""

    if request.method == "POST":
        verify_csrf_token()
        email_value = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not email_value or not password:
            flash("Please enter both your email address and password.", "danger")
            return render_template("auth/login.html", email_value=email_value), 400

        try:
            auth_service = AuthService(current_app.db)
            user = auth_service.authenticate_user(email_value, password)
        except MySQLdb.Error:
            current_app.logger.exception("Database error during login")
            flash(
                "Could not connect to the database. Please make sure MySQL is running and initialized.",
                "danger",
            )
            return render_template("auth/login.html", email_value=email_value), 503

        if not user:
            flash("Invalid email address or password.", "danger")
            return render_template("auth/login.html", email_value=email_value), 401

        # Regenerate clean session on login to prevent session fixation
        next_url = _safe_next_url(request.form.get("next") or request.args.get("next"))
        session.clear()
        session["user_id"] = user.id
        session["user_name"] = user.full_name
        session["user_email"] = user.email
        session["user_role"] = user.role

        flash(f"Welcome back, {user.full_name.split()[0]}!", "success")
        return redirect(next_url)

    return render_template("auth/login.html", email_value=email_value)


@auth_bp.post("/logout")
def logout():
    verify_csrf_token()
    session.clear()
    flash("You have been logged out safely.", "info")
    return redirect(url_for("main.landing"))
