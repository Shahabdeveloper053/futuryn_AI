"""Unit tests for the Rule-Based Career Recommendation Engine."""

import unittest

from app.services.recommendation_engine import RecommendationEngine
from tests.seed_loader import load_seed_data


class TestRecommendationEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.seed = load_seed_data()

    def _run_profile(self, opt_vals: list[str], skill_names: list[str]):
        return RecommendationEngine.score_from_data(
            careers=self.seed["careers"],
            option_weights=self.seed["option_weights"],
            option_dimensions=self.seed["opt_dims"],
            career_skills_map=self.seed["career_skills_map"],
            selected_option_ids=[self.seed["opt_by_val"][v]["id"] for v in opt_vals],
            selected_skill_ids={self.seed["skill_by_name"][n]["id"] for n in skill_names},
        )

    def test_expected_top_career_profiles(self) -> None:
        profiles = [
            (["int_web", "edu_bs_senior", "ws_builder", "goal_freelance"], ["HTML5", "CSS3 & Bootstrap", "JavaScript", "Git & GitHub"], "web-developer"),
            (["int_data", "edu_bs_senior", "ws_analytical", "goal_corporate"], ["SQL & Databases", "Excel & Spreadsheets", "Statistics & Probability"], "data-analyst"),
            (["int_design", "edu_bs_early", "ws_creative", "goal_product"], ["Figma & Prototyping", "Wireframing & User Flows"], "ui-ux-designer"),
            (["int_security", "edu_bs_senior", "ws_defender", "goal_infra"], ["Networking Fundamentals", "Linux Administration"], "cyber-security-analyst"),
            (["int_ai", "edu_ms", "ws_analytical", "goal_research"], ["Python", "Pandas & NumPy", "Machine Learning (Scikit-learn)"], "ai-ml-engineer"),
        ]
        for opts, skills, expected_slug in profiles:
            with self.subTest(expected=expected_slug):
                results = self._run_profile(opts, skills)
                self.assertEqual(len(results), 8)
                self.assertEqual(results[0].slug, expected_slug)
                self.assertGreaterEqual(results[0].match_score, results[1].match_score)
                for r in results:
                    self.assertGreaterEqual(r.match_score, 0.0)
                    self.assertLessEqual(r.match_score, 100.0)

    def test_skill_gap_conservation(self) -> None:
        results = self._run_profile(
            ["int_web", "edu_bs_senior", "ws_builder", "goal_freelance"],
            ["HTML5", "CSS3 & Bootstrap", "JavaScript"],
        )
        top = results[0]
        required_count = len(self.seed["career_skills_map"][top.career_id])
        self.assertEqual(len(top.matched_skills) + len(top.missing_skills), required_count)
        self.assertIn("HTML5", top.matched_skills)
        self.assertIn("React.js", top.missing_skills)

    def test_zero_skills_edge_case(self) -> None:
        results = self._run_profile(["int_web", "edu_inter"], [])
        self.assertEqual(results[0].skill_score, 0.0)
        self.assertGreater(results[0].match_score, 0.0)
        self.assertLessEqual(results[0].match_score, 100.0)

    def test_deterministic_scoring(self) -> None:
        first = self._run_profile(["int_data", "edu_ms", "ws_analytical", "goal_corporate"], ["Python", "SQL & Databases"])
        second = self._run_profile(["int_data", "edu_ms", "ws_analytical", "goal_corporate"], ["Python", "SQL & Databases"])
        self.assertEqual([(r.slug, r.match_score) for r in first], [(r.slug, r.match_score) for r in second])


if __name__ == "__main__":
    unittest.main()
