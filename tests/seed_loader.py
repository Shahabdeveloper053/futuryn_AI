"""Shared helper that loads real careers, skills, options, and weights from seed.sql."""

from pathlib import Path
import re

ROOT_DIR = Path(__file__).resolve().parent.parent
SEED_PATH = ROOT_DIR / "database" / "seed.sql"
SCHEMA_PATH = ROOT_DIR / "database" / "schema.sql"


def load_seed_data() -> dict:
    """Parse database/seed.sql into structured Python dicts for testing."""
    seed_text = SEED_PATH.read_text(encoding="utf-8")

    # 1. Careers
    careers = []
    career_by_slug = {}
    career_block = seed_text.split("-- 2. Skills")[0]
    for i, m in enumerate(
        re.finditer(
            r"\('([^']+)', '([a-z0-9-]+)', '([^']+)',\s*'([^']+)',\s*'([^']+)',\s*'([^']+)'\)",
            career_block,
        ),
        start=1,
    ):
        c = {
            "id": i,
            "title": m.group(1),
            "slug": m.group(2),
            "category": m.group(3),
            "description": m.group(4),
            "job_outlook": m.group(5),
            "avg_salary_range": m.group(6),
        }
        careers.append(c)
        career_by_slug[c["slug"]] = c

    # 2. Skills
    skills = []
    skill_by_name = {}
    skill_block = seed_text.split("-- 2. Skills")[1].split("-- 3. Career-to-Skill")[0]
    for i, m in enumerate(re.finditer(r"\('([^']+)', '([^']+)'\)", skill_block), start=1):
        sk = {"id": i, "name": m.group(1), "category": m.group(2)}
        skills.append(sk)
        skill_by_name[sk["name"]] = sk

    # 3. career_skills
    career_skills_map = {c["id"]: [] for c in careers}
    cs_block = seed_text.split("-- 3. Career-to-Skill")[1].split("-- 4. Assessment Questions")[0]
    for section in cs_block.split("INSERT INTO career_skills")[1:]:
        slug = re.search(r"c\.slug = '([^']+)'", section).group(1)
        cid = career_by_slug[slug]["id"]
        for m in re.finditer(
            r"SELECT '([^']+)'(?: AS sname)?, ([0-9.]+)(?: AS w)?, ([01])", section
        ):
            sname, w, core = m.group(1), float(m.group(2)), int(m.group(3))
            career_skills_map[cid].append(
                {
                    "career_id": cid,
                    "skill_id": skill_by_name[sname]["id"],
                    "name": sname,
                    "category": skill_by_name[sname]["category"],
                    "weight": w,
                    "is_core": core,
                }
            )

    # 4. Questions & Options
    questions = [
        {"id": 1, "step_order": 1, "dimension": "interest", "question_text": "What are your main areas of interest?", "helper_text": "Select up to 3 interests.", "input_type": "multi", "max_selections": 3},
        {"id": 2, "step_order": 3, "dimension": "education", "question_text": "What is your current education level?", "helper_text": "Choose one option.", "input_type": "single", "max_selections": 1},
        {"id": 3, "step_order": 4, "dimension": "workstyle", "question_text": "How do you prefer to work on projects?", "helper_text": "Choose one option.", "input_type": "single", "max_selections": 1},
        {"id": 4, "step_order": 5, "dimension": "goal", "question_text": "What is your primary career goal after graduation?", "helper_text": "Choose one option.", "input_type": "single", "max_selections": 1},
    ]
    options = []
    opt_by_val = {}
    opt_dims = {}
    opt_block = seed_text.split("-- 5. Assessment Options")[1].split("-- 6. Rule-Based")[0]
    oid = 1
    for q in questions:
        dim = q["dimension"]
        chunk = opt_block.split(f"WHERE dimension = '{dim}'")[0].split("INSERT INTO assessment_options")[-1]
        for m in re.finditer(
            r"SELECT '([^']+)'(?: AS label)?\s*,\s*'([a-z_]+)'(?: AS val)?,\s*'([^']+)'", chunk
        ):
            opt = {
                "id": oid,
                "question_id": q["id"],
                "label": m.group(1),
                "option_value": m.group(2),
                "icon_class": m.group(3),
                "dimension": dim,
            }
            options.append(opt)
            opt_by_val[opt["option_value"]] = opt
            opt_dims[oid] = dim
            oid += 1

    # 5. option_career_weights
    option_weights = {}
    ocw_block = seed_text.split("-- 6. Rule-Based")[1].split("-- 7. Learning Roadmaps")[0]
    for m in re.finditer(
        r"SELECT '([a-z_]+)'(?: AS oval)?,\s*'([a-z0-9-]+)'(?: AS slug)?,\s*([0-9.]+)", ocw_block
    ):
        oval, slug, w = m.group(1), m.group(2), float(m.group(3))
        option_weights[(opt_by_val[oval]["id"], career_by_slug[slug]["id"])] = w

    return {
        "careers": careers,
        "career_by_slug": career_by_slug,
        "skills": skills,
        "skill_by_name": skill_by_name,
        "career_skills_map": career_skills_map,
        "questions": questions,
        "options": options,
        "opt_by_val": opt_by_val,
        "opt_dims": opt_dims,
        "option_weights": option_weights,
    }
