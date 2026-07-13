from app.database.supabase_client import supabase

import uuid
from datetime import datetime

from app.database.supabase_client import supabase


def save_job(job_data):

    response = (
        supabase
        .table("jobs")
        .insert(job_data)
        .execute()
    )

    print("SUPABASE RESPONSE:")
    print(response)

    return response



def publish_job(job_id: str):

    token = str(uuid.uuid4())

    supabase.table("jobs").update({

        "status": "published",

        "apply_link_token": token,

        "published_at": datetime.utcnow().isoformat()

    }).eq("id", job_id).execute()

    return {
        "success": True,
        "token": token,
        "apply_link": f"https://country-flavorful-hesitant.ngrok-free.dev/apply/{token}"
    }