"""Integration tests for Flask routes, authentication, CSRF, and assessment workflow."""

from contextlib import contextmanager
from datetime import datetime
import re
import unittest

from app import create_app
from tests.seed_loader import load_seed_data


class InMemoryTestDB:
    """Lightweight DB double mimicking DatabaseManager for offline route tests."""

    def __init__(self, seed: dict) -> None:
        self.seed = seed
        self.users: dict[int, dict] = {}
        self.next_user_id = 1
        self.assessments: list[dict] = []
        self.user_skills: set[int] = set()
        self.user_career: list[dict] = []

    def ping(self) -> bool:
        return True

    @contextmanager
    def transaction(self):
        db_ref = self

        class Cursor:
            def __init__(self) -> None:
                self.lastrowid = 0

            def execute(self, query: str, params=()) -> None:
                q = " ".join(query.lower().split())
                if q.startswith("insert into assessments"):
                    self.lastrowid = len(db_ref.assessments) + 1
                    db_ref.assessments.append(
                        {
                            "id": self.lastrowid,
                            "user_id": params[0],
                            "education_level": params[1],
                            "submitted_at": datetime(2026, 12, 18, 12, 0),
                        }
                    )
                elif q.startswith("delete from user_skills"):
                    db_ref.user_skills.clear()
                elif q.startswith("insert into user_skills"):
                    db_ref.user_skills.add(int(params[1]))
                elif q.startswith("insert into user_career"):
                    db_ref.user_career.append(
                        {
                            "user_id": params[0],
                            "assessment_id": params[1],
                            "career_id": params[2],
                            "match_score": params[3],
                            "interest_score": params[4],
                            "skill_score": params[5],
                            "education_score": params[6],
                            "workstyle_score": params[7],
                        }
                    )

        yield Cursor()

    def execute(self, query: str, params=()) -> int:
        if "insert into users" in query.lower():
            uid = self.next_user_id
            self.next_user_id += 1
            self.users[uid] = {
                "id": uid,
                "full_name": params[0],
                "email": params[1],
                "password_hash": params[2],
                "role": "student",
                "education_level": None,
            }
            return uid
        return 0

    def fetch_one(self, query: str, params=()):
        q = " ".join(query.lower().split())
        if "from users where email =" in q:
            return next((dict(u) for u in self.users.values() if u["email"] == params[0]), None)
        if "from users where id =" in q:
            u = self.users.get(params[0])
            return dict(u) if u else None
        if "from assessments where user_id =" in q and "count(*)" in q:
            return {"total": len(self.assessments)}
        if "from assessments where user_id =" in q:
            return self.assessments[-1] if self.assessments else None
        if "from careers where is_active = 1" in q:
            return {"total": len(self.seed["careers"])}
        if "from careers" in q and "where slug =" in q:
            return self.seed["career_by_slug"].get(params[0])
        if "from user_career uc join assessments a" in q:
            if not self.assessments:
                return None
            aid = self.assessments[-1]["id"]
            for row in self.user_career:
                if row["user_id"] == params[0] and row["assessment_id"] == aid and row["career_id"] == params[1]:
                    return {**row, "submitted_at": self.assessments[-1]["submitted_at"]}
            return None
        if "from career_skills cs" in q:
            req = self.seed["career_skills_map"][int(params[0])]
            return {"missing_count": sum(1 for sk in req if sk["skill_id"] not in self.user_skills)}
        if "from roadmaps where career_id =" in q:
            return {"step_count": 5}
        return None

    def fetch_all(self, query: str, params=()):
        q = " ".join(query.lower().split())
        if "from assessment_questions" in q and "order by step_order" in q:
            return self.seed["questions"]
        if "from assessment_options o join assessment_questions q" in q:
            if "where o.id in" in q:
                ids = {int(x) for x in params}
                return [o for o in self.seed["options"] if o["id"] in ids]
            return [{"option_id": o["id"], "dimension": o["dimension"]} for o in self.seed["options"]]
        if "from assessment_options" in q:
            return self.seed["options"]
        if "from skills where id in" in q:
            ids = {int(x) for x in params}
            return [s for s in self.seed["skills"] if s["id"] in ids]
        if "from skills" in q:
            return self.seed["skills"]
        if "from careers" in q:
            return self.seed["careers"]
        if "from option_career_weights" in q:
            return [{"option_id": k[0], "career_id": k[1], "score_weight": v} for k, v in self.seed["option_weights"].items()]
        if "from career_skills cs join skills s" in q:
            if "where cs.career_id =" in q:
                return [
                    {"id": sk["skill_id"], "name": sk["name"], "category": sk["category"], "weight": sk["weight"], "is_core": sk["is_core"]}
                    for sk in self.seed["career_skills_map"][int(params[0])]
                ]
            rows = []
            for lst in self.seed["career_skills_map"].values():
                rows.extend(lst)
            return rows
        if "from user_skills where user_id =" in q:
            return [{"skill_id": sid} for sid in self.user_skills]
        if "from roadmaps where career_id =" in q:
            return [
                {"id": i, "step_order": i, "title": f"Step {i}", "description": f"Milestone {i}", "estimated_duration": "3 weeks"}
                for i in range(1, 6)
            ]
        if "from user_career uc join careers c" in q:
            uid, aid = params
            joined = []
            for row in self.user_career:
                if row["user_id"] == uid and row["assessment_id"] == aid:
                    c = next(x for x in self.seed["careers"] if x["id"] == row["career_id"])
                    joined.append({**c, **row})
            joined.sort(key=lambda x: (-x["match_score"], x["title"]))
            return joined[:3] if "limit 3" in q else joined
        return []


class TestFuturynRoutes(unittest.TestCase):
    def setUp(self) -> None:
        self.seed = load_seed_data()
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.app.db = InMemoryTestDB(self.seed)
        self.client = self.app.test_client()

    @staticmethod
    def _csrf(html: str) -> str:
        match = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
        assert match, "CSRF token missing from page HTML"
        return match.group(1)

    def _register_and_login(self, name="Ayesha Khan", email="ayesha@kust.edu.pk", password="Password123"):
        reg_token = self._csrf(self.client.get("/auth/register").get_data(as_text=True))
        self.client.post(
            "/auth/register",
            data={"csrf_token": reg_token, "full_name": name, "email": email, "password": password, "confirm_password": password},
        )
        login_token = self._csrf(self.client.get("/auth/login").get_data(as_text=True))
        return self.client.post(
            "/auth/login",
            data={"csrf_token": login_token, "email": email, "password": password},
            follow_redirects=False,
        )

    def test_landing_and_health(self) -> None:
        self.assertEqual(self.client.get("/").status_code, 200)
        health = self.client.get("/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.get_json()["phase"], 3)

    def test_protected_routes_redirect_when_anonymous(self) -> None:
        for path in ("/dashboard", "/assessment", "/results", "/careers/web-developer"):
            resp = self.client.get(path, follow_redirects=False)
            self.assertEqual(resp.status_code, 302)
            self.assertIn("/auth/login", resp.headers["Location"])

    def test_csrf_enforced_on_post_routes(self) -> None:
        self.assertEqual(self.client.post("/auth/register", data={}).status_code, 400)
        self.assertEqual(self.client.post("/auth/login", data={}).status_code, 400)
        self._register_and_login()
        self.assertEqual(self.client.post("/assessment/submit", data={}).status_code, 400)
        self.assertEqual(self.client.post("/auth/logout", data={}).status_code, 400)

    def test_full_end_to_end_student_journey(self) -> None:
        login_resp = self._register_and_login()
        self.assertEqual(login_resp.status_code, 302)
        self.assertTrue(login_resp.headers["Location"].endswith("/dashboard"))

        # Verify password was hashed
        stored_hash = self.app.db.users[1]["password_hash"]
        self.assertNotEqual(stored_hash, "Password123")

        # Dashboard empty state before assessment
        dash_before = self.client.get("/dashboard").get_data(as_text=True)
        self.assertIn("Hello, Ayesha", dash_before)
        self.assertIn("Start Career Assessment", dash_before)

        # Submit assessment
        wizard_html = self.client.get("/assessment").get_data(as_text=True)
        csrf = self._csrf(wizard_html)
        submit_resp = self.client.post(
            "/assessment/submit",
            data={
                "csrf_token": csrf,
                "interest_ids": [str(self.seed["opt_by_val"]["int_web"]["id"])],
                "skill_ids": [str(self.seed["skill_by_name"]["HTML5"]["id"]), str(self.seed["skill_by_name"]["JavaScript"]["id"])],
                "education_id": str(self.seed["opt_by_val"]["edu_bs_senior"]["id"]),
                "workstyle_id": str(self.seed["opt_by_val"]["ws_builder"]["id"]),
                "goal_id": str(self.seed["opt_by_val"]["goal_freelance"]["id"]),
            },
            follow_redirects=False,
        )
        self.assertEqual(submit_resp.status_code, 302)
        self.assertTrue(submit_resp.headers["Location"].endswith("/results"))

        # Results + Detail + Unknown slug + Logout
        results_html = self.client.get("/results").get_data(as_text=True)
        self.assertIn("Web Developer", results_html)
        self.assertIn("Full Career Ranking", results_html)

        detail_html = self.client.get("/careers/web-developer").get_data(as_text=True)
        self.assertIn("HTML5", detail_html)
        self.assertIn("React.js", detail_html)
        self.assertIn("Why You Got This Score", detail_html)
        self.assertEqual(self.client.get("/careers/does-not-exist").status_code, 404)

        logout_csrf = self._csrf(detail_html)
        self.assertEqual(
            self.client.post("/auth/logout", data={"csrf_token": logout_csrf}, follow_redirects=False).status_code,
            302,
        )
        self.assertEqual(self.client.get("/dashboard", follow_redirects=False).status_code, 302)

    def test_duplicate_email_and_bad_password(self) -> None:
        token = self._csrf(self.client.get("/auth/register").get_data(as_text=True))
        self.client.post(
            "/auth/register",
            data={"csrf_token": token, "full_name": "Ali", "email": "ali@kust.edu.pk", "password": "Password123", "confirm_password": "Password123"},
        )
        dup = self.client.post(
            "/auth/register",
            data={"csrf_token": token, "full_name": "Ali", "email": "ALI@kust.edu.pk", "password": "Password123", "confirm_password": "Password123"},
        )
        self.assertEqual(dup.status_code, 409)

        login_token = self._csrf(self.client.get("/auth/login").get_data(as_text=True))
        bad = self.client.post(
            "/auth/login",
            data={"csrf_token": login_token, "email": "ali@kust.edu.pk", "password": "WrongPassword!"},
        )
        self.assertEqual(bad.status_code, 401)


if __name__ == "__main__":
    unittest.main()
