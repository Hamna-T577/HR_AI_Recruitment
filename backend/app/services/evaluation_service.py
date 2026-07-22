from groq import Groq
from app.database.supabase_client import GROQ_API_KEY

import json


class EvaluationService:

    def __init__(self):
        self.client = Groq(api_key=GROQ_API_KEY)

    def evaluate_candidate(self, job_details, questions, answers):

        qa_text = ""
        for i in range(len(questions)):
            q = questions[i]["question"] if isinstance(questions[i], dict) else questions[i]
            a = answers[i] if i < len(answers) else "No answer provided"
            qa_text += (
                f"Question {i+1}:\n{q}\n\n"
                f"Answer:\n{a}\n\n"
            )

        prompt = f"""
You are an experienced HR Technical Recruiter.

Evaluate the candidate ONLY against the job description below.

==========================
JOB DETAILS
==========================

Title:
{job_details.get("title", "")}

Summary:
{job_details.get("summary", "")}

Responsibilities:
{job_details.get("responsibilities", "")}

Requirements:
{job_details.get("requirements", "")}

Required Skills:
{job_details.get("required_skills", "")}

Minimum Experience:
{job_details.get("experience_years", "")}

==========================
SCREENING QUESTIONS AND ANSWERS
==========================

{qa_text}
==========================
INSTRUCTIONS
==========================

Evaluate each answer strictly.

Scoring Guidelines:

90-100:
Excellent. Complete, technically correct, demonstrates strong experience.

70-89:
Good. Mostly correct, minor gaps.

40-69:
Partial understanding. Missing important details.

10-39:
Poor answers. Mostly incorrect, vague, or unrelated.

0-9:
Completely meaningless answers such as:
"abc"
"xyz"
"11"
"w"
"..."
"asdf"
single words
random keyboard typing
empty answers
"I don't know"
"No idea"

If most answers are meaningless, the final score MUST be between 0 and 5.

Do NOT give average scores to nonsense answers.

Return ONLY valid JSON.

Example:

{{
    "score": 3,
    "reason": "Most answers were meaningless and did not demonstrate any relevant technical knowledge."
}}
"""

        response = self.client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
        )

        result = (
            response.choices[0]
            .message.content.replace("```json", "")
            .replace("```", "")
            .strip()
        )

        try:
            result = json.loads(result)
            THRESHOLD = 70
            result["passed"] = result["score"] >= THRESHOLD
            return result
        except Exception:
            print("Evaluation parse error:", result)
            return {
                "score": 0,
                "passed": False,
                "reason": "Unable to evaluate candidate.",
            }
