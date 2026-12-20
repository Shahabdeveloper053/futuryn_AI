"""Assessment blueprint: Multi-step wizard, submission, results, and career details."""

import MySQLdb
from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from app.routes.main_routes import _build_initials
from app.security import login_required, verify_csrf_token
from app.services.assessment_service import (
    AssessmentService,
    AssessmentValidationError,
)

assessment_bp = Blueprint("assessment", __name__)


@assessment_bp.get("/assessment")
@login_required
def wizard():
    """Screen 5: Multi-step Career Assessment Wizard."""
    try:
        payload = AssessmentService(current_app.db).get_assessment_payload()
    except MySQLdb.Error:
        current_app.logger.exception("Database error loading assessment wizard")
        flash(
            "Unable to load assessment questions from MySQL. Ensure the database is running and initialized.",
            "danger",
        )
        return redirect(url_for("main.dashboard"))

    full_name = session.get("user_name", "Student")
    return render_template(
        "assessment.html",
        active_page="assessment",
        full_name=full_name,
        initials=_build_initials(full_name),
        payload=payload,
    )


@assessment_bp.post("/assessment/submit")
@login_required
def submit():
    """Validate answers, run Rule-Based Engine, save to MySQL, redirect to /results."""
    verify_csrf_token()
    user_id = session["user_id"]

    interest_ids = request.form.getlist("interest_ids")
    skill_ids = request.form.getlist("skill_ids")
    education_id = request.form.get("education_id", "")
    workstyle_id = request.form.get("workstyle_id", "")
    goal_id = request.form.get("goal_id", "")

    try:
        AssessmentService(current_app.db).submit_assessment(
            user_id=user_id,
            raw_interest_ids=interest_ids,
            raw_skill_ids=skill_ids,
            raw_education_id=education_id,
            raw_workstyle_id=workstyle_id,
            raw_goal_id=goal_id,
        )
    except AssessmentValidationError as exc:
        flash(str(exc), "warning")
        return redirect(url_for("assessment.wizard"))
    except MySQLdb.Error:
        current_app.logger.exception("Database error saving assessment")
        flash("Could not save your assessment to MySQL. Please try again.", "danger")
        return redirect(url_for("assessment.wizard"))

    flash("Assessment completed! Your personalized career matches are ready.", "success")
    return redirect(url_for("assessment.results"))


@assessment_bp.get("/results")
@login_required
def results():
    """Screen 6: Ranked Assessment Results computed by the Rule-Based Engine."""
    user_id = session["user_id"]
    try:
        data = AssessmentService(current_app.db).get_latest_results(user_id)
    except MySQLdb.Error:
        current_app.logger.exception("Database error loading assessment results")
        flash("Could not load assessment results from MySQL.", "danger")
        return redirect(url_for("main.dashboard"))

    full_name = session.get("user_name", "Student")
    return render_template(
        "results.html",
        active_page="results",
        full_name=full_name,
        initials=_build_initials(full_name),
        data=data,
    )


@assessment_bp.get("/careers/<slug>")
@login_required
def career_detail(slug: str):
    """Screen 7: Career Details, Score Breakdown, Skill Gap & Roadmap Preview."""
    user_id = session["user_id"]
    try:
        detail = AssessmentService(current_app.db).get_career_detail(user_id, slug)
    except MySQLdb.Error:
        current_app.logger.exception("Database error loading career detail")
        flash("Could not load career details from MySQL.", "danger")
        return redirect(url_for("main.dashboard"))

    if not detail:
        abort(404)

    full_name = session.get("user_name", "Student")
    return render_template(
        "career_detail.html",
        active_page="results",
        full_name=full_name,
        initials=_build_initials(full_name),
        detail=detail,
    )
