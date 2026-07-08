from app.config.database import supabase
import re

class CandidateService:

    # -----------------------------------
    # Save candidate_profile
    # -----------------------------------
    def save_candidate_profile(self, candidate_id, data, raw_text=""):

        return (
        supabase
        .table("candidate_profiles")
        .insert(
            {
                "candidate_id": candidate_id,
                "skills": data.get("skills", []),
                "experience_json": data.get("experience", []),
                "education_json": data.get("education", []),
                "projects_json": data.get("projects", []),
                "certifications": data.get("certifications", []),
                "raw_text": raw_text,
                "parse_status": "success"
            }
        )
        .execute()
    )
    # -----------------------------------
    # Find Missing Candidate Details
    # -----------------------------------
    def get_missing_fields(self, candidate):

        required_fields = [
            "name",
            "email",
            "phone",
            "location",
            "total_experience_years",
            "current_company",
            "notice_period_days",
            "expected_salary"
        ]

        missing = []

        for field in required_fields:

            value = candidate.get(field)

            if value is None:
                missing.append(field)

            elif isinstance(value, str) and value.strip() == "":
                missing.append(field)

        return missing

    # -----------------------------------
    # Get Job ID from Job Title
    # -----------------------------------
    def get_job_id(self, job_title):
        print("Searching Job:", job_title)

        response = (
            supabase
            .table("jobs")
            .select("id")
            .ilike("title", f"%{job_title}%")
            .limit(1)
            .execute()
        )
        print("Response:", response.data)

        if response.data:
            return response.data[0]["id"]

        return None

    # -----------------------------------
    # Get Job Details
    # -----------------------------------
    def get_job_details(self, job_id):
        response = (
            supabase
            .table("jobs")
        .       select("""
            title,
            company_name,
            summary,
            responsibilities,
            requirements,
            required_skills,
            experience_years,
            education_requirement,
            location,
            salary_range,
            employment_type,
            benefits
        """)
        .eq("id", job_id)
        .single()
        .execute()
    )
        return response.data

    # -----------------------------------
    # Save Final Candidate
    # -----------------------------------
    def save_candidate(self, candidate):

        data = {
        "job_id": candidate.get("job_id"),
        "chat_session_id": candidate.get("chat_session_id"),
        "name": candidate.get("name", ""),
        "email": candidate.get("email", ""),
        "phone": candidate.get("phone", ""),
        "location": candidate.get("location", ""),
        "total_experience_years": safe_float(candidate.get("total_experience_years")),
        "current_company": candidate.get("current_company", ""),
        "notice_period_days": safe_int(candidate.get("notice_period_days")),
        "expected_salary": candidate.get("expected_salary", ""),
    }

        response = (
        supabase
        .table("candidates")
        .insert(data)
        .execute()
    )

        return response.data[0]
    # -----------------------------------
    # Get Screening Questions
    # -----------------------------------
    def get_screening_questions(self, job_id):

        response = (
            supabase
            .table("screening_questions")
            .select("*")
            .eq("job_id", job_id)
            .order("question_order")
            .execute()
        )

        return response.data

    # -----------------------------------
    # Save Screening Answer
    # -----------------------------------
    def save_screening_answer(self, chat_session_id, question_id, answer):

        return (
            supabase
            .table("screening_answers")
            .insert(
                {
                    "chat_session_id": chat_session_id,
                    "question_id": question_id,
                    "answer": answer
                }
            )
            .execute()
        )
    def update_resume_candidate(self, chat_session_id: str, candidate_id: str):
        return (
            supabase
            .table("candidate_resumes")  
            .update({"candidate_id": candidate_id})
            .eq("chat_session_id", chat_session_id)
            .execute()
        )
    # -----------------------------------
    # Get Job by Token
    # -----------------------------------
    def get_job_by_token(self, token):

        response = (
            supabase
            .table("jobs")
            .select("*")
            .eq("apply_link_token", token)
            .single()
            .execute()
        )

        if response.data:
            return response.data

        return None




    # -----------------------------------
# Save ATS Score Breakdown
# -----------------------------------
    def save_candidate_score(self, candidate_id, ats):

        return (
            supabase
            .table("candidate_scores")
            .insert(
                {
                    "candidate_id": candidate_id,
                    "skills_score": ats["skills_score"],
                    "experience_score": ats["experience_score"],
                    "education_score": ats["education_score"],
                    "screening_score": ats["screening_score"],
                    "total_score": ats["total_score"],
                    "score_breakdown": ats["breakdown"]
                }
            )
            .execute()
        )


# -----------------------------------
# Update ATS Score in candidates table
# -----------------------------------
    def update_candidate_ats_score(self, candidate_id, score):

        print("=" * 50)
        print("Updating ATS Score")
        print("Candidate ID:", candidate_id)
        print("Score:", score)

        response = (
            supabase
            .table("candidates")
            .update(
                {
                    "ats_score": score
                }
            )
            .eq("id", candidate_id)
            .execute()
        )



        return response
    # -----------------------------------
    # Check Duplicate Application (NEW)
    # -----------------------------------
    def check_duplicate_application(self, email, job_id):
        """
        Check if a candidate with this email already applied for this job.
        Returns the existing candidate row if found, else None.
        """
        response = (
            supabase
            .table("candidates")
            .select("*")
            .eq("email", email)
            .eq("job_id", job_id)
            .limit(1)
            .execute()
        )

        if response.data:
            return response.data[0]

        return None
    


    import re


def safe_float(value):

    if value is None:
        return 0.0

    if isinstance(value, (int, float)):
        return float(value)

    value = str(value).strip()

    # extract first decimal/number

    match = re.search(r"\d+(\.\d+)?", value)

    if match:
        return float(match.group())

    return 0.0


def safe_int(value):

    if value is None:
        return 0

    if isinstance(value, int):
        return value

    value = str(value).strip()

    match = re.search(r"\d+", value)

    if match:
        return int(match.group())

    return 0



def update_resume_candidate(self, chat_session_id, candidate_id):

    return (
        supabase
        .table("candidate_resumes")
        .update(
            {
                "candidate_id": candidate_id
            }
        )
        .eq("chat_session_id", chat_session_id)
        .execute()
    )