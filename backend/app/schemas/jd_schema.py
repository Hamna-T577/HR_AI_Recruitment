from pydantic import BaseModel

from typing import List
class JDOutput(BaseModel):
    summary: str
    responsibilities: str
    requirements: str
    benefits: str
    education_requirement: List[str] = []