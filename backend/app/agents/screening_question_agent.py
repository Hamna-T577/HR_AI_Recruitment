import time

from app.core.logger import logger
from app.services.llm_service import llm
from app.schemas.question_schema import ScreeningQuestionList

structured_llm = llm.with_structured_output(
    ScreeningQuestionList
)


def generate_screening_questions(job):
    """
    Generate 5-7 screening questions from a Job Description.
    """

    start_time = time.time()

    logger.info("=" * 80)
    logger.info("AI AGENT: Screening Question Generator")
    logger.info("Starting screening question generation...")

    logger.info(
        "Job Title: %s | Company: %s",
        job.get("title"),
        job.get("company_name")
    )

    logger.info(
        "Required Skills: %d",
        len(job.get("required_skills", []))
    )

    try:

        prompt = f"""
You are an expert HR recruiter.

Generate 5 to 7 screening questions for the following job.

JOB TITLE:
{job.get("title")}

COMPANY:
{job.get("company_name")}

SUMMARY:
{job.get("summary")}

RESPONSIBILITIES:
{job.get("responsibilities")}

REQUIREMENTS:
{job.get("requirements")}

REQUIRED SKILLS:
{", ".join(job.get("required_skills", []))}

Rules:

1. Mix technical, experience, behavioural and HR questions.

2. At least

- 2 Technical
- 2 Experience
- 1 Behavioural
- 1 HR

3. Questions should eliminate weak candidates.

4. Keep every question short.

5. Return ONLY structured output.
"""

        # Uncomment only while debugging prompt issues
        # logger.debug(prompt)

        logger.info("Invoking LLM...")

        result = structured_llm.invoke(prompt)

        logger.info(
            "Successfully generated %d screening questions.",
            len(result.questions)
        )

        for index, question in enumerate(result.questions, start=1):
            logger.info(
                "Question %d | Type: %s",
                index,
                question.question_type
            )

        execution_time = round(time.time() - start_time, 2)

        logger.info(
            "Screening Question Generator completed successfully in %.2f sec.",
            execution_time
        )

        logger.info("=" * 80)

        return result.questions

    except Exception:
        logger.exception("Screening Question Generator failed.")
        raise