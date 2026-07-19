

from app.database.supabase_client import supabase

# Columns from candidates that the table renders.
_CANDIDATE_COLUMNS = (
    "id, name, email, phone, location, total_experience_years, "
    "current_company, expected_salary, pipeline_status, created_at, job_id, "
    "ats_score, "
    "jobs(title, company_name), "
    "candidate_profiles(skills), "
    "candidate_resumes(file_name, storage_path, uploaded_at)"
)


def _flatten_candidate(row: dict) -> dict:
    """Flatten embedded relationships into a clean, predictable shape."""
    job = row.pop("jobs", None) or {}

    # candidate_profiles has a UNIQUE(candidate_id): may come back as
    # a dict or a single-item list depending on the client version.
    profile = row.pop("candidate_profiles", None)
    if isinstance(profile, list):
        profile = profile[0] if profile else {}
    profile = profile or {}

    # candidate_resumes can be multiple; take the most recent by uploaded_at.
    resumes = row.pop("candidate_resumes", None) or []
    if isinstance(resumes, dict):
        resumes = [resumes]
    latest_resume = (
        sorted(
            resumes,
            key=lambda r: r.get("uploaded_at") or "",
            reverse=True,
        )[0]
        if resumes
        else {}
    )

    return {
        "id": row.get("id"),
        "name": row.get("name"),
        "email": row.get("email"),
        "phone": row.get("phone"),
        "location": row.get("location"),
        "experience_years": row.get("total_experience_years"),
        "current_company": row.get("current_company"),
        "expected_salary": row.get("expected_salary"),
        "status": row.get("pipeline_status"),
        "created_at": row.get("created_at"),
        "job_id": row.get("job_id"),
        "applied_job_title": job.get("title"),
        "applied_company": job.get("company_name"),
        "skills": profile.get("skills") or [],
        "resume_file_name": latest_resume.get("file_name"),
        "resume_storage_path": latest_resume.get("storage_path"),
        # No ats_score column in deployed schema yet.
        "ats_score": row.get("ats_score"),
    }


def list_candidates() -> list[dict]:
    """Return all candidates with joined profile + resume data (read-only)."""
    response = (
        supabase
        .table("candidates")
        .select(_CANDIDATE_COLUMNS)
        .order("created_at", desc=True)
        .execute()
    )
    return [_flatten_candidate(row) for row in response.data or []]




# backend/app/services/candidate_service.py
"""
Candidate Service
-----------------
Candidate list for GET /hr/candidates.

Joins candidates with:
- jobs            (applied job title + company)   via candidates.job_id
- candidate_profiles (skills)                     via candidate_profiles.candidate_id
- candidate_resumes  (resume file + storage path) via candidate_resumes.candidate_id

NOTE: candidate_resumes has NO ats_score column in the deployed schema,
so ats_score is returned as None (frontend renders "N/A"). Populate the
column later and this fills in automatically.
"""