from app.database.supabase_client import supabase
from app.core.logger import logger


def create_note(
    *,
    candidate_id: str,
    hr_user_id: str,
    note_text: str,
):
    """
    Create a recruiter note.
    """

    logger.info(
        f"Creating recruiter note for candidate={candidate_id}"
    )

    response = (
        supabase.table("candidate_notes")
        .insert(
            {
                "candidate_id": candidate_id,
                "hr_user_id": hr_user_id,
                "note_text": note_text,
            }
        )
        .execute()
    )

    return response.data[0]


def get_notes(candidate_id: str):
    """
    Get recruiter notes for a candidate.
    Latest note first.
    """

    logger.info(
        f"Loading recruiter notes for candidate={candidate_id}"
    )

    response = (
        supabase.table("candidate_notes")
        .select(
            """
            id,
            candidate_id,
            hr_user_id,
            note_text,
            created_at,
            users!candidate_notes_hr_user_id_fkey(
                full_name
            )
            """
        )
        .eq("candidate_id", candidate_id)
        .order(
            "created_at",
            desc=True
        )
        .execute()
    )

    notes = []

    for row in response.data:

        notes.append(
            {
                "id": row["id"],
                "candidate_id": row["candidate_id"],
                "hr_user_id": row["hr_user_id"],
                "hr_name": row["users"]["full_name"]
                if row.get("users")
                else "Unknown HR",
                "note_text": row["note_text"],
                "created_at": row["created_at"],
            }
        )

    return notes