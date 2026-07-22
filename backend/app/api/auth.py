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



@router.post("/api/logout")
def react_logout():

    return {
        "message":"Logged out successfully"
    }
# @router.get("/logout")
# def logout(request: Request):
#     print("Before:", dict(request.session))
#     request.session.clear()
#     print("After:", dict(request.session))
#     return RedirectResponse("/login", status_code=303)







from pydantic import BaseModel
from fastapi.responses import JSONResponse


# ============================================================
# React API Schemas
# ============================================================

class RegisterBody(BaseModel):
    full_name: str
    email: str
    password: str
    


class LoginBody(BaseModel):
    email: str
    password: str
    job_token: str | None = None


# ============================================================
# React Register API
# POST /api/register
# ============================================================

@router.post("/api/register")
def react_register(body: RegisterBody):

    try:
        register_user(
            body.full_name,
            body.email,
            body.password
        )

        return {
            "success": True,
            "message": "Registration successful."
        }

    except Exception as e:

        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": str(e)
            }
        )


# ============================================================
# React Login API
# POST /api/login
# ============================================================
from app.core.security import create_access_token
from app.core.security import create_access_token

@router.post("/api/login")
def react_login(
    request: Request,
    body: LoginBody
):

    success = login_user(
        body.email,
        body.password
    )

    if not success:

        return JSONResponse(
            status_code=401,
            content={
                "detail": "Invalid email or password."
            }
        )

    # Save session'# Save both values in the SAME request
    if body.job_token:
        request.session["job_token"] = body.job_token
    request.session["user_email"] = body.email

    print("SESSION AFTER LOGIN")
    print(dict(request.session))

    token = create_access_token(
        {
            "email": body.email,
            "role": "candidate"
        }
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "email": body.email
        }
    }
# React Logout API
# POST /api/logout
# ============================================================

@router.post("/api/logout")
def react_logout(request: Request):

    request.session.pop("user_email", None)
    request.session.pop("chat_session_id", None)
    request.session.pop("job_token", None)

    return {
        "success": True,
        "message": "Logged out successfully."
    }