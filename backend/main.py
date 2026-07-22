from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from app.routes.interview_routes import router as interview_router
from app.routes.hr_chat import router as hr_router
from app.routes.screening import router as screening_router
from app.routes import hr_routes
from app.routes.auth_routes import router as auth_router
from app.routes import job_routes
from app.api.candidate import router as candidate_router

# Candidate Authentication
from app.api.auth import router as candidate_auth_router

app = FastAPI()
app.add_middleware(
    SessionMiddleware,
    secret_key="my-secret-key",
    same_site="lax",
    https_only=False,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000",
        "http://127.0.0.1:3000",],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(
    candidate_router,
    prefix="/candidate"
)

# ---------------- HR ---------------- #

app.include_router(
    hr_router,
    prefix="/hr"
)

app.include_router(
    screening_router,
    prefix="/hr"
)

app.include_router(
    auth_router,
    prefix="/auth",
    tags=["Authentication"]
)

app.include_router(
    job_routes.router,
    prefix="/hr",
    tags=["Jobs"]
)

app.include_router(
    interview_router,
    prefix="/hr"
)

app.include_router(hr_routes.router)

# ---------------- Candidate ---------------- #

app.include_router(
    candidate_auth_router,
    prefix="/candidate",
    tags=["Candidate Authentication"]
)
