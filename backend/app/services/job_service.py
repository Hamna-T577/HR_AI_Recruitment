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