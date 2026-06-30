from typing import List, Literal
from pydantic import BaseModel, Field


QuestionType= Literal["technical", "experience",
                      "behavioral", "hr"]

class ScreeningQuestion(BaseModel):
    question:str= Field(
        ..., description="Screening Question"

    )
    question_type: QuestionType= Field(
        ..., description= "Category of the question"
    )

    required:bool = Field(
        default=True, description="Answering this question is mandatory"
    )


class ScreeningQuestionList(BaseModel):
    questions: List[ScreeningQuestion]