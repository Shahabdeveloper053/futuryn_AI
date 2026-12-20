"""Domain dataclasses shared across services and templates."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class User:
    id: int
    full_name: str
    email: str
    role: str = "student"
    education_level: Optional[str] = None


@dataclass
class Skill:
    id: int
    name: str
    category: str
    weight: float = 1.0
    is_core: bool = True


@dataclass
class Career:
    id: int
    title: str
    slug: str
    category: str
    description: str
    job_outlook: str
    avg_salary_range: Optional[str] = None


@dataclass
class AssessmentOption:
    id: int
    question_id: int
    label: str
    option_value: str
    icon_class: str = "bi-circle"


@dataclass
class AssessmentQuestion:
    id: int
    step_order: int
    dimension: str
    question_text: str
    helper_text: str
    input_type: str
    max_selections: int
    options: list[AssessmentOption] = field(default_factory=list)


@dataclass
class CareerMatchResult:
    career_id: int
    title: str
    slug: str
    category: str
    description: str
    match_score: float
    interest_score: float
    skill_score: float
    education_score: float
    workstyle_score: float
    matched_skills: list[str] = field(default_factory=list)
    missing_skills: list[str] = field(default_factory=list)
