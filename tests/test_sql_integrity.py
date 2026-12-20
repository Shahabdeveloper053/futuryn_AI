"""Static integrity tests for database/schema.sql and database/seed.sql."""

import re
import unittest

from database.init_db import parse_sql_statements
from tests.seed_loader import SCHEMA_PATH, SEED_PATH


class TestSQLIntegrity(unittest.TestCase):
    def setUp(self) -> None:
        self.schema_text = SCHEMA_PATH.read_text(encoding="utf-8")
        self.seed_text = SEED_PATH.read_text(encoding="utf-8")

    def test_schema_contains_all_13_tables(self) -> None:
        tables = re.findall(r"CREATE TABLE (\w+)", self.schema_text)
        expected = {
            "users",
            "careers",
            "skills",
            "career_skills",
            "user_skills",
            "assessment_questions",
            "assessment_options",
            "option_career_weights",
            "assessments",
            "assessment_answers",
            "user_career",
            "roadmaps",
            "user_progress",
        }
        self.assertEqual(set(tables), expected)
        self.assertEqual(len(tables), 13)

    def test_quote_aware_parser_keeps_balanced_quotes(self) -> None:
        for path in (SCHEMA_PATH, SEED_PATH):
            stmts = parse_sql_statements(path)
            self.assertGreater(len(stmts), 10)
            for stmt in stmts:
                self.assertEqual(
                    stmt.count("'") % 2,
                    0,
                    f"Unbalanced single quote in {path.name}: {stmt[:90]}",
                )

    def test_seed_references_are_consistent(self) -> None:
        career_block = self.seed_text.split("-- 2. Skills")[0]
        career_slugs = set(re.findall(r"\('[^']+', '([a-z0-9-]+)', '", career_block))
        self.assertEqual(len(career_slugs), 8)

        skill_block = self.seed_text.split("-- 2. Skills")[1].split("-- 3. Career-to-Skill")[0]
        skill_names = set(re.findall(r"\('([^']+)', '", skill_block))
        self.assertEqual(len(skill_names), 32)

        cs_block = self.seed_text.split("-- 3. Career-to-Skill")[1].split("-- 4. Assessment Questions")[0]
        cs_slugs = set(re.findall(r"c\.slug = '([^']+)'", cs_block))
        cs_skills = set(re.findall(r"SELECT '([^']+)'", cs_block))
        self.assertEqual(cs_slugs, career_slugs)
        self.assertTrue(cs_skills.issubset(skill_names))

        rm_block = self.seed_text.split("-- 7. Learning Roadmaps")[1]
        rm_rows = re.findall(r"SELECT '([a-z0-9-]+)'(?: AS slug)?, (\d+)(?: AS step)?,", rm_block)
        self.assertEqual(len(rm_rows), 40)


if __name__ == "__main__":
    unittest.main()
