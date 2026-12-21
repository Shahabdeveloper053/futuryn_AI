"""Assessment workflow service: load questions, persist submissions, fetch results."""

from collections import defaultdict
from typing import Any, Optional

from app.db import DatabaseManager
from app.models import AssessmentOption, AssessmentQuestion
from app.services.recommendation_engine import RecommendationEngine


class AssessmentValidationError(Exception):
    """Raised when an assessment submission fails validation rules."""


class AssessmentService:
    """Coordinates assessment loading, rule-based evaluation, and MySQL persistence."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db
        self.engine = RecommendationEngine(db)

    def get_assessment_payload(self) -> dict[str, Any]:
        """Return ordered questions (Steps 1, 3, 4, 5) and grouped skills (Step 2)."""
        q_rows = self.db.fetch_all(
            """
            SELECT id, step_order, dimension, question_text, helper_text,
                   input_type, max_selections
            FROM assessment_questions
            ORDER BY step_order ASC
            """
        )
        opt_rows = self.db.fetch_all(
            """
            SELECT id, question_id, label, option_value, icon_class
            FROM assessment_options
            ORDER BY id ASC
            """
        )
        skill_rows = self.db.fetch_all(
            "SELECT id, name, category FROM skills ORDER BY category ASC, name ASC"
        )

        options_by_q: dict[int, list[AssessmentOption]] = defaultdict(list)
        for row in opt_rows:
            options_by_q[int(row["question_id"])].append(
                AssessmentOption(
                    id=int(row["id"]),
                    question_id=int(row["question_id"]),
                    label=row["label"],
                    option_value=row["option_value"],
                    icon_class=row.get("icon_class") or "bi-circle",
                )
            )

        questions_by_step: dict[int, AssessmentQuestion] = {}
        for row in q_rows:
            qid = int(row["id"])
            q = AssessmentQuestion(
                id=qid,
                step_order=int(row["step_order"]),
                dimension=row["dimension"],
                question_text=row["question_text"],
                helper_text=row.get("helper_text") or "",
                input_type=row["input_type"],
                max_selections=int(row["max_selections"]),
                options=options_by_q.get(qid, []),
            )
            questions_by_step[q.step_order] = q

        skills_by_category: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for sk in skill_rows:
            skills_by_category[sk["category"]].append(sk)

        return {
            "questions_by_step": questions_by_step,
            "skills_by_category": dict(skills_by_category),
            "total_skills": len(skill_rows),
        }

    def submit_assessment(
        self,
        user_id: int,
        raw_interest_ids: list[str],
        raw_skill_ids: list[str],
        raw_education_id: str,
        raw_workstyle_id: str,
        raw_goal_id: str,
    ) -> int:
        """Validate choices, run the rule-based engine, and save atomically in MySQL."""
        def _to_int_list(values: list[str]) -> list[int]:
            parsed: list[int] = []
            for v in values:
                try:
                    parsed.append(int(v))
                except (TypeError, ValueError) as exc:
                    raise AssessmentValidationError("Invalid assessment option submitted.") from exc
            return list(dict.fromkeys(parsed))

        interest_ids = _to_int_list(raw_interest_ids)
        skill_ids = _to_int_list(raw_skill_ids)
        education_ids = _to_int_list([raw_education_id] if raw_education_id else [])
        workstyle_ids = _to_int_list([raw_workstyle_id] if raw_workstyle_id else [])
        goal_ids = _to_int_list([raw_goal_id] if raw_goal_id else [])

        if not interest_ids:
            raise AssessmentValidationError("Please select at least 1 area of interest (Step 1).")
        if len(interest_ids) > 3:
            raise AssessmentValidationError("Please select at most 3 areas of interest (Step 1).")
        if len(education_ids) != 1:
            raise AssessmentValidationError("Please select your education level (Step 3).")
        if len(workstyle_ids) != 1:
            raise AssessmentValidationError("Please select your preferred work style (Step 4).")
        if len(goal_ids) != 1:
            raise AssessmentValidationError("Please select your primary career goal (Step 5).")

        selected_option_ids = interest_ids + education_ids + workstyle_ids + goal_ids

        # Confirm every submitted option ID exists and belongs to the expected dimension
        placeholders = ",".join(["%s"] * len(selected_option_ids))
        valid_opt_rows = self.db.fetch_all(
            f"""
            SELECT o.id, o.question_id, o.label, q.dimension
            FROM assessment_options o
            JOIN assessment_questions q ON q.id = o.question_id
            WHERE o.id IN ({placeholders})
            """,
            tuple(selected_option_ids),
        )
        valid_opt_map = {int(r["id"]): r for r in valid_opt_rows}
        if len(valid_opt_map) != len(selected_option_ids):
            raise AssessmentValidationError("One or more selected options are invalid.")

        expected_dims = [
            (interest_ids, "interest"),
            (education_ids, "education"),
            (workstyle_ids, "workstyle"),
            (goal_ids, "goal"),
        ]
        for ids, dim in expected_dims:
            if any(valid_opt_map[oid]["dimension"] != dim for oid in ids):
                raise AssessmentValidationError("Assessment answer dimension mismatch.")

        # Validate skill IDs if any selected
        if skill_ids:
            sk_ph = ",".join(["%s"] * len(skill_ids))
            sk_rows = self.db.fetch_all(
                f"SELECT id FROM skills WHERE id IN ({sk_ph})",
                tuple(skill_ids),
            )
            if len(sk_rows) != len(skill_ids):
                raise AssessmentValidationError("One or more selected skills are invalid.")

        education_label = valid_opt_map[education_ids[0]]["label"]

        # Compute deterministic rule-based career matches
        results = self.engine.evaluate(selected_option_ids, skill_ids)

        # Persist atomically inside one MySQL transaction
        with self.db.transaction() as cur:
            cur.execute(
                "INSERT INTO assessments (user_id, education_level) VALUES (%s, %s)",
                (user_id, education_label),
            )
            assessment_id = cur.lastrowid

            cur.execute(
                "UPDATE users SET education_level = %s WHERE id = %s",
                (education_label, user_id),
            )

            for oid in selected_option_ids:
                qid = int(valid_opt_map[oid]["question_id"])
                cur.execute(
                    """
                    INSERT INTO assessment_answers (assessment_id, question_id, option_id)
                    VALUES (%s, %s, %s)
                    """,
                    (assessment_id, qid, oid),
                )

            cur.execute("DELETE FROM user_skills WHERE user_id = %s", (user_id,))
            for sid in skill_ids:
                cur.execute(
                    "INSERT INTO user_skills (user_id, skill_id) VALUES (%s, %s)",
                    (user_id, sid),
                )

            for res in results:
                cur.execute(
                    """
                    INSERT INTO user_career (
                        user_id, assessment_id, career_id,
                        match_score, interest_score, skill_score,
                        education_score, workstyle_score
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        user_id,
                        assessment_id,
                        res.career_id,
                        res.match_score,
                        res.interest_score,
                        res.skill_score,
                        res.education_score,
                        res.workstyle_score,
                    ),
                )

        return assessment_id

    def get_latest_results(self, user_id: int) -> Optional[dict[str, Any]]:
        """Return latest assessment metadata and all ranked career matches."""
        assess = self.db.fetch_one(
            """
            SELECT id, education_level, submitted_at
            FROM assessments
            WHERE user_id = %s
            ORDER BY submitted_at DESC, id DESC
            LIMIT 1
            """,
            (user_id,),
        )
        if not assess:
            return None

        matches = self.db.fetch_all(
            """
            SELECT c.id, c.title, c.slug, c.category, c.description,
                   uc.match_score, uc.interest_score, uc.skill_score,
                   uc.education_score, uc.workstyle_score
            FROM user_career uc
            JOIN careers c ON c.id = uc.career_id
            WHERE uc.user_id = %s AND uc.assessment_id = %s
            ORDER BY uc.match_score DESC, c.title ASC
            """,
            (user_id, assess["id"]),
        )
        return {
            "assessment": assess,
            "matches": matches,
            "top_matches": matches[:3],
        }

    def get_career_detail(self, user_id: int, slug: str) -> Optional[dict[str, Any]]:
        """Return career overview, real skill-gap list, score breakdown, and roadmap."""
        career = self.db.fetch_one(
            """
            SELECT id, title, slug, category, description, job_outlook, avg_salary_range
            FROM careers
            WHERE slug = %s AND is_active = 1
            """,
            (slug,),
        )
        if not career:
            return None

        career_id = int(career["id"])

        # Latest score breakdown for this user & career (if assessment taken)
        score_row = self.db.fetch_one(
            """
            SELECT uc.match_score, uc.interest_score, uc.skill_score,
                   uc.education_score, uc.workstyle_score, a.submitted_at
            FROM user_career uc
            JOIN assessments a ON a.id = uc.assessment_id
            WHERE uc.user_id = %s AND uc.career_id = %s
            ORDER BY a.submitted_at DESC, a.id DESC
            LIMIT 1
            """,
            (user_id, career_id),
        )

        user_skill_rows = self.db.fetch_all(
            "SELECT skill_id FROM user_skills WHERE user_id = %s",
            (user_id,),
        )
        owned_skill_ids = {int(r["skill_id"]) for r in user_skill_rows}

        req_skills = self.db.fetch_all(
            """
            SELECT s.id, s.name, s.category, cs.weight, cs.is_core
            FROM career_skills cs
            JOIN skills s ON s.id = cs.skill_id
            WHERE cs.career_id = %s
            ORDER BY cs.is_core DESC, cs.weight DESC, s.name ASC
            """,
            (career_id,),
        )

        matched_skills = []
        missing_skills = []
        for sk in req_skills:
            if int(sk["id"]) in owned_skill_ids:
                matched_skills.append(sk)
            else:
                missing_skills.append(sk)

        roadmap_steps = self.db.fetch_all(
            """
            SELECT id, step_order, title, description, estimated_duration
            FROM roadmaps
            WHERE career_id = %s
            ORDER BY step_order ASC
            """,
            (career_id,),
        )

        return {
            "career": career,
            "score": score_row,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "total_skills": len(req_skills),
            "roadmap_steps": roadmap_steps,
        }
