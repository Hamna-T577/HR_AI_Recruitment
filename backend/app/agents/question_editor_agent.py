from app.services.llm_service import llm

from app.schemas.question_edit_schema import (
    QuestionEditResponse
)


structured_llm = llm.with_structured_output(
    QuestionEditResponse
)


def edit_questions(
        job,
        questions,
        hr_prompt
):
    """
    AI Agent responsible for editing
    screening questions.
    """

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

    result = structured_llm.invoke(prompt)

    return result.operations