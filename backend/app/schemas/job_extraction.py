from pydantic import BaseModel
from typing import List, Optional

class JobExtraction(BaseModel):
    title: Optional[str] = None
    company_name: Optional[str] = None
    location: Optional[str] = None
    salary_range: Optional[str] = None
    experience_years: Optional[str] = None
    employment_type: Optional[str] = None
    required_skills: List[str] = []

    education_requirement: List[str] = []