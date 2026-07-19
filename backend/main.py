from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.interview_routes import router as interview_router
from app.routes.hr_chat import router as hr_router
from app.routes.screening import router as screening_router
from app.routes import hr_routes

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    hr_router,
    prefix="/hr"
)

app.include_router(
    screening_router,
    prefix="/hr"
)
from app.routes.auth_routes import router as auth_router

app.include_router(
    auth_router,
    prefix="/auth",
    tags=["Authentication"]
)
from app.routes import job_routes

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