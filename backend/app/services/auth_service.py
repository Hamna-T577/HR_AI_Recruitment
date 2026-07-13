from fastapi import HTTPException

from app.database.supabase_client import supabase
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)

from app.schemas.auth_schema import (
    RegisterRequest,
    LoginRequest
)


# ---------------------------------------------------
# Register HR
# ---------------------------------------------------

def register_hr(request: RegisterRequest):

    existing = (
        supabase
        .table("users")
        .select("id")
        .eq("email", request.email)
        .execute()
    )

    if existing.data:

        raise HTTPException(
            status_code=400,
            detail="Email already exists."
        )

    password_hash = hash_password(
        request.password
    )

    response = (
        supabase
        .table("users")
        .insert({
            "full_name": request.full_name,
            "email": request.email,
            "password_hash": password_hash,
            "role": "hr"
        })
        .execute()
    )

    return {
        "message": "HR registered successfully."
    }


# ---------------------------------------------------
# Login HR
# ---------------------------------------------------

def login_hr(request: LoginRequest):

    response = (
        supabase
        .table("users")
        .select("*")
        .eq("email", request.email)
        .single()
        .execute()
    )

    user = response.data

    if not user or not user.get("is_active", True):

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )
    if not verify_password(
        request.password,
        user["password_hash"]
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    token = create_access_token({

        "user_id": user["id"],

        "email": user["email"],

        "role": user["role"]

    })

    return {

        "access_token": token,

        "token_type": "bearer",

        "user": {

            "id": user["id"],

            "full_name": user["full_name"],

            "email": user["email"],

            "role": user["role"]

        }

    }