"""Deterministic, explainable Rule-Based Career Recommendation Engine.

All career weights and skill requirements are loaded from MySQL tables
(`careers`, `option_career_weights`, `career_skills`, `skills`) so zero
match scores are hardcoded in Python.
"""

from collections import defaultdict
from typing import Any

from app.db import DatabaseManager
from app.models import CareerMatchResult

DIMENSION_WEIGHTS = {
    "interest": 0.40,
    "skill": 0.30,
    "education": 0.15,
    "workstyle": 0.15,
}


def _clamp01(value: float) -> float:
    return max(0.0, min(1.0, value))


class RecommendationEngine:
    """Evaluates a student profile against active careers using weighted rules."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    @staticmethod
    def score_from_data(
        careers: list[dict[str, Any]],
        option_weights: dict[tuple[int, int], float],
        option_dimensions: dict[int, str],
        career_skills_map: dict[int, list[dict[str, Any]]],
        selected_option_ids: list[int],
        selected_skill_ids: set[int],
    ) -> list[CareerMatchResult]:
        """Pure scoring function (easy to unit-test without a live database)."""
        selected_by_dim: dict[str, list[int]] = defaultdict(list)
        for opt_id in selected_option_ids:
            dim = option_dimensions.get(opt_id)
            if dim:
                selected_by_dim[dim].append(opt_id)

        interest_opts = selected_by_dim.get("interest", [])
        education_opts = selected_by_dim.get("education", [])
        workstyle_opts = selected_by_dim.get("workstyle", [])
        goal_opts = selected_by_dim.get("goal", [])

        results: list[CareerMatchResult] = []

        for career in careers:
            cid = int(career["id"])

            # 1. Interest score (40%): top interest leads (70%), others refine (30%)
            if interest_opts:
                int_scores = sorted(
                    (float(option_weights.get((oid, cid), 0.0)) for oid in interest_opts),
                    reverse=True,
                )
                if len(int_scores) == 1:
                    s_interest = int_scores[0]
                else:
                    rest_avg = sum(int_scores[1:]) / len(int_scores[1:])
                    s_interest = 0.70 * int_scores[0] + 0.30 * rest_avg
            else:
                s_interest = 0.0
            s_interest = _clamp01(s_interest)

            # 2. Skill score (30%) + real skill gap classification
            req_skills = career_skills_map.get(cid, [])
            total_skill_weight = sum(float(sk["weight"]) for sk in req_skills)
            matched_weight = 0.0
            matched_skills: list[str] = []
            missing_skills: list[str] = []

            ordered_skills = sorted(
                req_skills,
                key=lambda s: (-int(s.get("is_core", 0)), -float(s["weight"]), s["name"]),
            )
            for sk in ordered_skills:
                if int(sk["skill_id"]) in selected_skill_ids:
                    matched_weight += float(sk["weight"])
                    matched_skills.append(sk["name"])
                else:
                    missing_skills.append(sk["name"])

            s_skill = _clamp01(matched_weight / total_skill_weight) if total_skill_weight > 0 else 0.0

            # 3. Education readiness score (15%)
            if education_opts:
                s_education = max(
                    float(option_weights.get((oid, cid), 0.40)) for oid in education_opts
                )
            else:
                s_education = 0.50
            s_education = _clamp01(s_education)

            # 4. Work style & career goal fit (15%: 55% workstyle + 45% goal)
            ws_val = (
                max(float(option_weights.get((oid, cid), 0.25)) for oid in workstyle_opts)
                if workstyle_opts
                else 0.25
            )
            goal_val = (
                max(float(option_weights.get((oid, cid), 0.25)) for oid in goal_opts)
                if goal_opts
                else 0.25
            )
            s_workstyle = _clamp01(0.55 * ws_val + 0.45 * goal_val)

            # Final weighted score scaled to 0-100
            raw_total = (
                DIMENSION_WEIGHTS["interest"] * s_interest
                + DIMENSION_WEIGHTS["skill"] * s_skill
                + DIMENSION_WEIGHTS["education"] * s_education
                + DIMENSION_WEIGHTS["workstyle"] * s_workstyle
            )
            match_score = round(_clamp01(raw_total) * 100.0, 1)

            results.append(
                CareerMatchResult(
                    career_id=cid,
                    title=career["title"],
                    slug=career["slug"],
                    category=career["category"],
                    description=career["description"],
                    match_score=match_score,
                    interest_score=round(s_interest * 100.0, 1),
                    skill_score=round(s_skill * 100.0, 1),
                    education_score=round(s_education * 100.0, 1),
                    workstyle_score=round(s_workstyle * 100.0, 1),
                    matched_skills=matched_skills,
                    missing_skills=missing_skills,
                )
            )

        results.sort(key=lambda r: (-r.match_score, r.title))
        return results

    def evaluate(
        self, selected_option_ids: list[int], selected_skill_ids: list[int]
    ) -> list[CareerMatchResult]:
        """Load scoring rules from MySQL and return ranked CareerMatchResults."""
        careers = self.db.fetch_all(
            """
            SELECT id, title, slug, category, description
            FROM careers
            WHERE is_active = 1
            ORDER BY id ASC
            """
        )
        weight_rows = self.db.fetch_all(
            "SELECT option_id, career_id, score_weight FROM option_career_weights"
        )
        option_rows = self.db.fetch_all(
            """
            SELECT o.id AS option_id, q.dimension
            FROM assessment_options o
            JOIN assessment_questions q ON q.id = o.question_id
            """
        )
        career_skill_rows = self.db.fetch_all(
            """
            SELECT cs.career_id, cs.skill_id, cs.weight, cs.is_core, s.name
            FROM career_skills cs
            JOIN skills s ON s.id = cs.skill_id
            """
        )

        option_weights = {
            (int(row["option_id"]), int(row["career_id"])): float(row["score_weight"])
            for row in weight_rows
        }
        option_dimensions = {
            int(row["option_id"]): row["dimension"] for row in option_rows
        }
        career_skills_map: dict[int, list[dict[str, Any]]] = defaultdict(list)
        for row in career_skill_rows:
            career_skills_map[int(row["career_id"])].append(row)

        return self.score_from_data(
            careers=careers,
            option_weights=option_weights,
            option_dimensions=option_dimensions,
            career_skills_map=career_skills_map,
            selected_option_ids=[int(x) for x in selected_option_ids],
            selected_skill_ids={int(x) for x in selected_skill_ids},
        )
