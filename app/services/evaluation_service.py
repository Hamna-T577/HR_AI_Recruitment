from groq import Groq
from app.config.settings import GROQ_API_KEY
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

1. Compare the candidate's answers with the job requirements.
2. Consider: Technical skills, Required experience, Confidence, Completeness, Communication.
3. Give a score from 0 to 100.
4. Explain briefly why you gave that score.
5. Return ONLY valid JSON.

Example:
{{"score":82,"reason":"Candidate has strong Python knowledge but lacks Docker experience."}}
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
            THRESHOLD = 20
            result["passed"] = result["score"] >= THRESHOLD
            return result
        except Exception:
            print("Evaluation parse error:", result)
            return {
                "score": 0,
                "passed": False,
                "reason": "Unable to evaluate candidate.",
            }
