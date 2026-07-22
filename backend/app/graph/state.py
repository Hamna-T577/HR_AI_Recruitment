# app/graph/state.py

from typing import TypedDict
from fastapi import UploadFile


# =====================================================
# HR JD STATE
# =====================================================

class JDState(TypedDict, total=False):
    current_message: str

    title: str
    company_name: str
    location: str
    salary_range: str
    experience_years: str
    employment_type: str
    required_skills: list[str]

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


# =====================================================
# Candidate Chat State
# =====================================================

class ChatState(TypedDict, total=False):
    message: str

    history: list

    sql_query: str

    sql_result: list

    answer: str

    show_upload: bool

    resume_uploaded: bool

    job: dict

    file: UploadFile

    chat_session_id: str

    resume_path: str