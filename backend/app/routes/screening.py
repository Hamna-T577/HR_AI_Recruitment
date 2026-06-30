from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.question_service import (
    save_questions,
    get_questions,
    update_question,
    delete_question,
    add_question,
    reorder_questions
)

from app.services.job_service import supabase
from app.agents.screening_question_agent import generate_screening_questions
from app.database.supabase_client import supabase

from app.agents.question_editor_agent import (
    edit_questions
)

from app.services.question_service import (
    apply_operations,
    get_questions
)


router = APIRouter(prefix="/questions", tags=["Screening Questions"])


class UpdateQuestion(BaseModel):
    question: str


class AddQuestion(BaseModel):
    job_id: str
    question: str
    question_type: str = "technical"


class ReorderRequest(BaseModel):
    job_id: str
    question_ids: list[str]

class AssistantRequest(BaseModel):
    job_id: str
    prompt: str


@router.post("/generate/{job_id}")
def generate(job_id: str):

    job = (
        supabase
        .table("jobs")
        .select("*")
        .eq("id", job_id)
        .single()
        .execute()
    )

    if not job.data:
        raise HTTPException(404, "Job not found")

    questions = generate_screening_questions(job.data)

    save_questions(job_id, questions)

    return {
        "message": "Questions generated",
        "questions": questions
    }


@router.get("/{job_id}")
def get(job_id: str):

    return get_questions(job_id)


@router.put("/{question_id}")
def update(question_id: str, body: UpdateQuestion):

    update_question(question_id, body.question)

    return {
        "message": "Updated"
    }


@router.delete("/{question_id}")
def delete(question_id: str):

    delete_question(question_id)

    return {
        "message": "Deleted"
    }


@router.post("/")
def add(body: AddQuestion):

    add_question(
        body.job_id,
        body.question,
        body.question_type
    )

    return {
        "message": "Added"
    }


@router.patch("/reorder")
def reorder(body: ReorderRequest):

    reorder_questions(
        body.job_id,
        body.question_ids
    )

    return {
        "message": "Reordered"
    }


@router.post("/assistant")
def assistant(body: AssistantRequest):

    # -----------------------------
    # Load Job
    # -----------------------------
    job = (
        supabase
        .table("jobs")
        .select("*")
        .eq("id", body.job_id)
        .single()
        .execute()
    )

    if not job.data:
        raise HTTPException(
            status_code=404,
            detail="Job not found."
        )

    # -----------------------------
    # Load Existing Questions
    # -----------------------------
    questions = get_questions(body.job_id)

    # -----------------------------
    # Ask AI what to modify
    # -----------------------------
    operations = edit_questions(
        job=job.data,
        questions=questions,
        hr_prompt=body.prompt
    )

    # -----------------------------
    # Apply changes
    # -----------------------------
    updated_questions = apply_operations(
        body.job_id,
        operations
    )

    # -----------------------------
    # Return latest questions
    # -----------------------------
    return {
        "success": True,
        "operations": [
            op.model_dump()
            for op in operations
        ],
        "questions": updated_questions
    }