from datetime import datetime
from pydantic import BaseModel
from uuid import UUID


class CreateNoteRequest(BaseModel):
    note_text: str


class CandidateNoteResponse(BaseModel):
    id: UUID
    candidate_id: UUID
    hr_user_id: UUID
    hr_name: str
    note_text: str
    created_at: datetime