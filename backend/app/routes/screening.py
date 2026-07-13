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
import time

from app.core.logger import logger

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

    start_time = time.time()

    logger.info("=" * 80)
    logger.info(f"POST /questions/generate/{job_id}")
    logger.info("Generating screening questions...")

    try:

        job = (
            supabase
            .table("jobs")
            .select("*")
            .eq("id", job_id)
            .single()
            .execute()
        )

        if not job.data:
            logger.warning(f"Job not found. Job ID: {job_id}")
            raise HTTPException(404, "Job not found")

        logger.info("Job found.")
        logger.info("Invoking AI Screening Question Agent...")

        questions = generate_screening_questions(job.data)

        logger.info(f"{len(questions)} questions generated.")

        save_questions(job_id, questions)

        logger.info("Questions saved successfully.")

        execution_time = round(time.time() - start_time, 2)

        logger.info(f"Execution Time: {execution_time} sec")
        logger.info("=" * 80)

        return {
            "message": "Questions generated",
            "questions": questions
        }

    except Exception:
        logger.exception("Failed to generate screening questions.")
        raise


@router.get("/{job_id}")
def get(job_id: str):

    start_time = time.time()

    logger.info("=" * 80)
    logger.info(f"GET /questions/{job_id}")
    logger.info("Fetching screening questions...")

    try:

        questions = get_questions(job_id)

        logger.info(f"Questions fetched: {len(questions)}")

        execution_time = round(time.time() - start_time, 2)

        logger.info(f"Execution Time: {execution_time} sec")
        logger.info("=" * 80)

        return questions

    except Exception:
        logger.exception("Failed to fetch questions.")
        raise

@router.put("/{question_id}")
def update(question_id: str, body: UpdateQuestion):

    start_time = time.time()

    logger.info("=" * 80)
    logger.info(f"PUT /questions/{question_id}")
    logger.info(f"Updating Question ID: {question_id}")

    try:

        update_question(question_id, body.question)

        execution_time = round(time.time() - start_time, 2)

        logger.info("Question updated successfully.")
        logger.info(f"Execution Time: {execution_time} sec")
        logger.info("=" * 80)

        return {
            "message": "Updated"
        }

    except Exception:
        logger.exception("Failed to update question.")
        raise

@router.delete("/{question_id}")
def delete(question_id: str):

    start_time = time.time()

    logger.info("=" * 80)
    logger.info(f"DELETE /questions/{question_id}")

    try:

        delete_question(question_id)

        execution_time = round(time.time() - start_time, 2)

        logger.info("Question deleted successfully.")
        logger.info(f"Execution Time: {execution_time} sec")
        logger.info("=" * 80)

        return {
            "message": "Deleted"
        }

    except Exception:
        logger.exception("Failed to delete question.")
        raise


@router.delete("/{question_id}")
def delete(question_id: str):

    start_time = time.time()

    logger.info("=" * 80)
    logger.info(f"DELETE /questions/{question_id}")

    try:

        delete_question(question_id)

        execution_time = round(time.time() - start_time, 2)

        logger.info("Question deleted successfully.")
        logger.info(f"Execution Time: {execution_time} sec")
        logger.info("=" * 80)

        return {
            "message": "Deleted"
        }

    except Exception:
        logger.exception("Failed to delete question.")
        raise


@router.patch("/reorder")
def reorder(body: ReorderRequest):

    start_time = time.time()

    logger.info("=" * 80)
    logger.info("PATCH /questions/reorder")
    logger.info(f"Job ID: {body.job_id}")

    try:

        reorder_questions(
            body.job_id,
            body.question_ids
        )

        execution_time = round(time.time() - start_time, 2)

        logger.info("Questions reordered successfully.")
        logger.info(f"Execution Time: {execution_time} sec")
        logger.info("=" * 80)

        return {
            "message": "Reordered"
        }

    except Exception:
        logger.exception("Failed to reorder questions.")
        raise

@router.post("/assistant")
def assistant(body: AssistantRequest):

    start_time = time.time()

    logger.info("=" * 80)
    logger.info("POST /questions/assistant")
    logger.info(f"Job ID: {body.job_id}")
    logger.info(f"HR Prompt: {body.prompt}")

    try:

        logger.info("Loading job...")

        job = (
            supabase
            .table("jobs")
            .select("*")
            .eq("id", body.job_id)
            .single()
            .execute()
        )

        if not job.data:
            logger.warning("Job not found.")
            raise HTTPException(
                status_code=404,
                detail="Job not found."
            )

        logger.info("Loading existing questions...")

        questions = get_questions(body.job_id)

        logger.info(f"Existing Questions: {len(questions)}")

        logger.info("Invoking AI Question Editor Agent...")

        operations = edit_questions(
            job=job.data,
            questions=questions,
            hr_prompt=body.prompt
        )

        logger.info(f"AI generated {len(operations)} operations.")

        logger.info("Applying operations...")

        updated_questions = apply_operations(
            body.job_id,
            operations
        )

        logger.info(f"Updated Questions: {len(updated_questions)}")

        execution_time = round(time.time() - start_time, 2)

        logger.info("AI Question Editing completed successfully.")
        logger.info(f"Execution Time: {execution_time} sec")
        logger.info("=" * 80)

        return {
            "success": True,
            "operations": [
                op.model_dump()
                for op in operations
            ],
            "questions": updated_questions
        }

    except Exception:
        logger.exception("AI Question Assistant failed.")
        raise