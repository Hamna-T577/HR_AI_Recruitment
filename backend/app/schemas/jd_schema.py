from pydantic import BaseModel


class JDOutput(BaseModel):
    summary: str
    responsibilities: str
    requirements: str
    benefits: str