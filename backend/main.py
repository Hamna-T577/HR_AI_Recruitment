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