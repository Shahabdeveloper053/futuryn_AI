"""Dashboard aggregation queries backed strictly by real MySQL data."""

from typing import Any

from app.db import DatabaseManager


class DashboardService:
    """Computes real KPI metrics and top career suggestions for a student."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def get_dashboard_summary(self, user_id: int) -> dict[str, Any]:
        """Return real counts and latest top career matches (empty if none taken)."""
        assess_row = self.db.fetch_one(
            """
            SELECT id, submitted_at
            FROM assessments
            WHERE user_id = %s
            ORDER BY submitted_at DESC, id DESC
            LIMIT 1
            """,
            (user_id,),
        )
        count_row = self.db.fetch_one(
            "SELECT COUNT(*) AS total FROM assessments WHERE user_id = %s",
            (user_id,),
        )
        total_assessments = int(count_row["total"]) if count_row else 0

        catalog_row = self.db.fetch_one(
            "SELECT COUNT(*) AS total FROM careers WHERE is_active = 1"
        )
        total_careers_catalog = int(catalog_row["total"]) if catalog_row else 0

        if not assess_row:
            return {
                "has_assessment": False,
                "total_assessments": 0,
                "recommended_count": 0,
                "skills_to_learn_count": 0,
                "roadmap_steps_count": 0,
                "total_careers_catalog": total_careers_catalog,
                "latest_assessment_date": None,
                "top_matches": [],
            }

        latest_id = assess_row["id"]
        top_matches = self.db.fetch_all(
            """
            SELECT c.id, c.title, c.slug, c.category, c.description, uc.match_score
            FROM user_career uc
            JOIN careers c ON c.id = uc.career_id
            WHERE uc.user_id = %s AND uc.assessment_id = %s
            ORDER BY uc.match_score DESC, c.title ASC
            LIMIT 3
            """,
            (user_id, latest_id),
        )

        # Compute real missing skills and roadmap steps for the #1 matched career
        skills_to_learn = 0
        roadmap_steps = 0
        if top_matches:
            top_career_id = top_matches[0]["id"]
            gap_row = self.db.fetch_one(
                """
                SELECT COUNT(*) AS missing_count
                FROM career_skills cs
                WHERE cs.career_id = %s
                  AND cs.skill_id NOT IN (
                      SELECT us.skill_id FROM user_skills us WHERE us.user_id = %s
                  )
                """,
                (top_career_id, user_id),
            )
            skills_to_learn = int(gap_row["missing_count"]) if gap_row else 0

            rm_row = self.db.fetch_one(
                "SELECT COUNT(*) AS step_count FROM roadmaps WHERE career_id = %s",
                (top_career_id,),
            )
            roadmap_steps = int(rm_row["step_count"]) if rm_row else 0

        return {
            "has_assessment": True,
            "total_assessments": total_assessments,
            "recommended_count": len(top_matches),
            "skills_to_learn_count": skills_to_learn,
            "roadmap_steps_count": roadmap_steps,
            "total_careers_catalog": total_careers_catalog,
            "latest_assessment_date": assess_row["submitted_at"],
            "top_matches": top_matches,
        }
