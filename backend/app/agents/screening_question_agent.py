from app.services.llm_service import llm
from app.schemas.question_schema import ScreeningQuestionList


structured_llm = llm.with_structured_output(
    ScreeningQuestionList
)


def generate_screening_questions(job):
    """
    Generate 5-7 screening questions from a Job Description.
    """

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

    result = structured_llm.invoke(prompt)

    return result.questions