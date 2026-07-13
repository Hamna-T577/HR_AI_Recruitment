from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.hr_chat import router as hr_router
from app.routes.screening import router as screening_router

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



# backend/app/main.py
# ... your existing imports ...
from app.routes import hr_chat, job_routes, screening   # existing

# +++ ADD THIS IMPORT +++
from app.routes import hr_routes

# ... your existing FastAPI app + existing include_router calls ...
# app.include_router(hr_chat.router)
# app.include_router(job_routes.router)
# app.include_router(screening.router)

# +++ ADD THIS LINE (registers /hr/* endpoints) +++
app.include_router(hr_routes.router)