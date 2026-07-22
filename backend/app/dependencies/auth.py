from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.security import decode_token
from app.database.supabase_client import supabase

# HTTP Bearer Security
security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    # Extract JWT token
    token = credentials.credentials

    # Decode JWT
    payload = decode_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token."
        )

    user_id = payload.get("user_id")

    # Fetch user from Supabase
    response = (
        supabase
        .table("users")
        .select("*")
        .eq("id", user_id)
        .single()
        .execute()
    )

    if not response.data:
        raise HTTPException(
            status_code=401,
            detail="User not found."
        )

    return response.data



from app.core.security import decode_token


def get_current_candidate(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    token = credentials.credentials

    payload = decode_token(token)

    if payload is None:

        raise HTTPException(
            status_code=401,
            detail="Invalid token."
        )

    if payload.get("role") != "candidate":

        raise HTTPException(
            status_code=401,
            detail="Candidate token required."
        )

    return payload