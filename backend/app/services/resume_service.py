import os
from app.database.supabase_client import supabase

UPLOAD_FOLDER = "app/uploads"

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)


async def upload_resume_to_storage(file, chat_session_id):

    content = await file.read()

    file_path = os.path.join(
        UPLOAD_FOLDER,
        file.filename
    )

    with open(file_path, "wb") as f:
        f.write(content)

    supabase.table(
        "candidate_resumes"
    ).insert(
        {
            "chat_session_id": chat_session_id,
            "file_name": file.filename,
            "file_size_bytes": len(content),
            "mime_type": file.content_type,
            "storage_path": file_path
        }
    ).execute()

    return {
        "message": "Resume uploaded successfully",
        "path": file_path
    }