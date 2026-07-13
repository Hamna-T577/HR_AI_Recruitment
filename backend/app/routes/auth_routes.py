from fastapi import APIRouter, Depends

from app.schemas.auth_schema import (
    RegisterRequest,
    LoginRequest
)

from app.services.auth_service import (
    register_hr,
    login_hr
)

from app.dependencies.auth import (
    get_current_user
)

from app.core.logger import logger

router = APIRouter(
    tags=["Authentication"]
)


@router.post("/register")
def register(request: RegisterRequest):

    logger.info("=" * 80)
    logger.info("POST /auth/register")
    logger.info(f"Registering HR: {request.email}")

    return register_hr(request)


@router.post("/login")
def login(request: LoginRequest):

    logger.info("=" * 80)
    logger.info("POST /auth/login")
    logger.info(f"Login attempt: {request.email}")

    return login_hr(request)


@router.get("/me")
def me(
    current_user=Depends(get_current_user)
):

    logger.info("=" * 80)
    logger.info("GET /auth/me")
    logger.info(f"Current User: {current_user['email']}")

    return current_user