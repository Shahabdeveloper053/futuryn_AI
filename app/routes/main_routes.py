"""Main blueprint: Public Landing Page and Protected Student Dashboard."""

import MySQLdb
from flask import Blueprint, current_app, flash, render_template, session

from app.security import login_required
from app.services.dashboard_service import DashboardService

main_bp = Blueprint("main", __name__)


def _build_initials(full_name: str) -> str:
    parts = [p for p in full_name.strip().split() if p]
    if not parts:
        return "ST"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


@main_bp.get("/")
def landing():
    """Screen 1: Public landing page introducing Futuryn AI."""
    return render_template("landing.html")


@main_bp.get("/dashboard")
@login_required
def dashboard():
    """Screen 4: Protected student dashboard showing real MySQL metrics."""
    user_id = session["user_id"]
    full_name = session.get("user_name", "Student")
    first_name = full_name.split()[0] if full_name.strip() else "Student"
    initials = _build_initials(full_name)

    try:
        summary = DashboardService(current_app.db).get_dashboard_summary(user_id)
        db_error = False
    except MySQLdb.Error:
        current_app.logger.exception("Database error loading dashboard summary")
        flash(
            "Unable to load live metrics from MySQL. Confirm the database service is running.",
            "warning",
        )
        summary = {
            "has_assessment": False,
            "total_assessments": 0,
            "recommended_count": 0,
            "skills_to_learn_count": 0,
            "roadmap_steps_count": 0,
            "total_careers_catalog": 0,
            "latest_assessment_date": None,
            "top_matches": [],
        }
        db_error = True

    return render_template(
        "dashboard.html",
        active_page="dashboard",
        first_name=first_name,
        full_name=full_name,
        initials=initials,
        summary=summary,
        db_error=db_error,
    )
