from fastapi import APIRouter, Form
from fastapi.responses import RedirectResponse
from fastapi import APIRouter, Form, Request


from app.services.auth_service import (
    register_user,
    login_user
)

router = APIRouter()

@router.post("/register")
def register(
    full_name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...)
):
    register_user(
        full_name,

        email,
        password
    )

    return RedirectResponse(
        "/login",
        status_code=303
    )

@router.post("/login")
def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...)
):

    success = login_user(
        email,
        password
    )

    if success:

        request.session["user_email"] = email

        if request.session.get("job_token"):

            return RedirectResponse(
            "/chat",
            status_code=303
        )

        return RedirectResponse(
        "/",
        status_code=303
    )


