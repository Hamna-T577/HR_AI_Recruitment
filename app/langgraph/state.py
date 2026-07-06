from typing import TypedDict
from fastapi import UploadFile

class ChatState(TypedDict, total=False):
    message: str
    history: list
    sql_query: str
    sql_result: list
    answer: str
    show_upload: bool
    resume_uploaded: bool
    job: dict

    # Add these
    file: UploadFile
    chat_session_id: str
    resume_path: str

   