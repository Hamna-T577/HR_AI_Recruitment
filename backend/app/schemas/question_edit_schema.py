from typing import List, Literal, Optional
from pydantic import BaseModel


ActionType = Literal[
    "add",
    "update",
    "delete"
]


class QuestionOperation(BaseModel):

    action: ActionType

    question_order: Optional[int] = None

    question: Optional[str] = None

    question_type: Optional[
        Literal[
            "technical",
            "experience",
            "behavioral",
            "hr"
        ]
    ] = None


class QuestionEditResponse(BaseModel):
    operations: List[QuestionOperation]