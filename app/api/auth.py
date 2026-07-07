from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse

from app.services.auth_service import register_user, login_user

router = APIRouter()


@router.post("/register")
def register(
    full_name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...)
):
    register_user(full_name, email, password)
    return RedirectResponse("/login", status_code=303)

@router.post("/login")
def login(request: Request,
          email: str = Form(...),
          password: str = Form(...)):

    print("Before login session:", dict(request.session))

    success = login_user(email, password)

    if success:
        request.session["user_email"] = email

        print("After login session:", dict(request.session))

        if request.session.get("job_token"):
            print("Redirecting to chat")
            return RedirectResponse("/chat", status_code=303)

        print("Redirecting to home")
        return RedirectResponse("/", status_code=303)

    return RedirectResponse("/login", status_code=303)




@router.get("/logout")
def logout(request: Request):
    print("Before:", dict(request.session))

    # Remove only login-related data
    request.session.pop("user_email", None)
    request.session.pop("chat_session_id", None)

    print("After:", dict(request.session))

    return RedirectResponse("/login", status_code=303)
# @router.get("/logout")
# def logout(request: Request):
#     print("Before:", dict(request.session))
#     request.session.clear()
#     print("After:", dict(request.session))
#     return RedirectResponse("/login", status_code=303)