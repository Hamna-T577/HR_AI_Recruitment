# app/graph/state.py
from typing import TypedDict, Optional

class JDState(TypedDict, total=False):
    current_message: str

    title: str
    company_name: str
    location: str
    salary_range: str
    experience_years: str
    employment_type: str
    required_skills: list[str]

    # ADD THIS
    education_requirement: list[str]

    missing_fields: list
    generated_jd: str

    reply: str

    research_data: dict
    research_summary: str

    suggested_skills: list[str]
    suggested_salary: str

    jd_summary: str
    jd_responsibilities: str
    jd_requirements: str
    jd_benefits: str

    jd_generated: bool