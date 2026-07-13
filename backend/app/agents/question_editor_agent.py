import time

from app.core.logger import logger
from app.services.llm_service import llm

from app.schemas.question_edit_schema import (
    QuestionEditResponse
)

structured_llm = llm.with_structured_output(
    QuestionEditResponse
)


def edit_questions(job, questions, hr_prompt):
    """
    AI Agent responsible for editing screening questions.
    """

    start_time = time.time()

    logger.info("=" * 80)
    logger.info("AI AGENT: Question Editor")
    logger.info("Starting question editing workflow...")

    logger.info(
        "Job: %s | Existing Questions: %d",
        job.get("title"),
        len(questions)
    )

    logger.info("HR Prompt: %s", hr_prompt)

    try:

        formatted_questions = ""

        for q in questions:
            formatted_questions += f"""
Question {q['question_order']}

Question:
{q['question']}

Type:
{q['question_type']}

-----------------------
"""

        logger.info("Prompt prepared successfully.")

        prompt = f"""
You are an expert HR Recruitment Assistant.

Your task is NOT to rewrite everything.

Only perform the requested modification.

Job Details

Title:
{job["title"]}

Summary:
{job["summary"]}

Requirements:
{job["requirements"]}

Current Screening Questions

{formatted_questions}

HR Request

{hr_prompt}

Rules

1. Return ONLY operations.

2. Supported actions

- add

- update

- delete

3. If updating

Return

action

question_order

new question

question_type

4. If deleting

Return

action

question_order

5. If adding

Return

action

question

question_type

6. Never modify unrelated questions.

Return structured output only.
"""

        # Optional (development only)
        # logger.debug(prompt)

        logger.info("Invoking LLM...")

        result = structured_llm.invoke(prompt)

        logger.info(
            "LLM returned %d operation(s).",
            len(result.operations)
        )

        for operation in result.operations:
            logger.info(
                "Action=%s | Question Order=%s",
                operation.action,
                getattr(operation, "question_order", None)
            )

        execution_time = round(time.time() - start_time, 2)

        logger.info(
            "Question Editor completed successfully in %.2f sec.",
            execution_time
        )
        logger.info("=" * 80)

        return result.operations

    except Exception:
        logger.exception("Question Editor Agent failed.")
        raise