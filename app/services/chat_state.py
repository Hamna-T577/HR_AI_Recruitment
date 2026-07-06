"""Per-session state manager backed by Supabase chat_sessions table."""

import uuid
import json
import copy
from app.config.database import supabase

PHASES = [
    "WAITING_TO_START",
    "SCREENING",
    "SCORING",
    "RESUME_UPLOAD",
    "RESUME_VALIDATION",
    "APPLICATION_COMPLETE",
    "STATUS_ENQUIRY",
    "REJECTED",
]

DEFAULT_CONTEXT = {
    "current_phase": "WAITING_TO_START",
    "screening_questions": [],
    "screening_answers": [],
    "current_screening_index": 0,
    "evaluation_score": 0,
    "evaluation_reason": "",
    "candidate_passed": False,
    "resume_uploaded": False,
    "candidate_data": {},
    "missing_fields": [],
    "current_missing_index": 0,
    "duplicate_checked": False,
    "history": [],
}

class SessionState:
    def __init__(self, session_id: str, raw: dict, context: dict):
        self.session_id = session_id
        self.raw = raw
        self.ctx = context

    @property
    def phase(self):
        return self.ctx.get("current_phase", "WAITING_TO_START")

    @phase.setter
    def phase(self, value):
        self.ctx["current_phase"] = value

    @property
    def job_id(self):
        return self.raw.get("job_id")

    @property
    def user_email(self):
        return self.raw.get("user_email")

    def save(self):
        supabase.table("chat_sessions").update(
            {
                "current_phase": self.phase,
                "context_snapshot": json.dumps(self.ctx),
            }
        ).eq("id", self.session_id).execute()

    def add_message(self, role: str, content: str):
        self.ctx.setdefault("history", []).append({"role": role, "content": content})
        supabase.table("chat_messages").insert(
            {"chat_session_id": self.session_id, "role": role, "message": content}
        ).execute()

def get_or_create_session(job_id: str, user_email: str):

    print("=" * 70)
    print("LOOKING FOR SESSION")
    print("JOB ID :", job_id)
    print("EMAIL  :", user_email)

    result = (
        supabase.table("chat_sessions")
        .select("*")
        .eq("job_id", job_id)
        .eq("user_email", user_email)
        .order("created_at", desc=True)
        .limit(5)
        .execute()
    )

    print("RESULT")
    print(result.data)

    if result.data:

        row = result.data[0]

        print("SELECTED ROW")
        print(row)

        ctx = _parse_context(row["context_snapshot"])

        print("CONTEXT")
        print(ctx)

        return SessionState(row["id"], row, ctx)

    print("NO SESSION FOUND -> CREATING NEW")

    session_id = str(uuid.uuid4())

    new_row = {
        "id": session_id,
        "job_id": job_id,
        "user_email": user_email,
        "current_phase": "WAITING_TO_START",
        "context_snapshot": json.dumps(DEFAULT_CONTEXT),
    }

    supabase.table("chat_sessions").insert(new_row).execute()

    return SessionState(session_id, new_row, copy.deepcopy(DEFAULT_CONTEXT))

def load_session(session_id: str) -> SessionState:
    result = (
        supabase.table("chat_sessions").select("*").eq("id", session_id).single().execute()
    )
    row = result.data
    ctx = _parse_context(row.get("context_snapshot"))
    return SessionState(row["id"], row, ctx)

def _parse_context(raw) -> dict:
    if raw is None:
        return copy.deepcopy(DEFAULT_CONTEXT)
    if isinstance(raw, str):
        try:
            return json.loads(raw)
        except (json.JSONDecodeError, TypeError):
            return copy.deepcopy(DEFAULT_CONTEXT)
    if isinstance(raw, dict):
        return raw
    return copy.deepcopy(DEFAULT_CONTEXT)