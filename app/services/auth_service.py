from app.config.database import supabase


def register_user(full_name, email, password):
    data = {
        "full_name": full_name,
        "email": email,
        "password_hash": password,
        "role": "candidate",
    }
    result = supabase.table("users").insert(data).execute()
    return result


def login_user(email, password):
    result = (
        supabase.table("users")
        .select("*")
        .eq("email", email)
        .eq("password_hash", password)
        .execute()
    )
    return len(result.data) > 0
