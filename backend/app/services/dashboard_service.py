
from app.database.supabase_client import supabase


# How many recent records to surface on the dashboard home.
RECENT_JOBS_LIMIT = 5
RECENT_CANDIDATES_LIMIT = 5


def _count_jobs(status: str | None = None) -> int:
    """
    Return the number of jobs, optionally filtered by a single status.

    Uses Supabase's exact count so we don't pull full rows just to count them.
    """
    query = (
        supabase
        .table("jobs")
        .select("id", count="exact")
    )

    if status is not None:
        query = query.eq("status", status)

    response = query.execute()

    # `count` is populated because we requested count="exact".
    return response.count or 0


def _count_candidates() -> int:
    """Return the total number of candidates."""
    response = (
        supabase
        .table("candidates")
        .select("id", count="exact")
        .execute()
    )
    return response.count or 0


def _get_recent_jobs(limit: int = RECENT_JOBS_LIMIT) -> list[dict]:
    """
    Return the most recently created jobs.

    Only the fields the dashboard card needs, kept lightweight.
    """
    response = (
        supabase
        .table("jobs")
        .select(
            "id, title, company_name, location, status, "
            "employment_type, experience_years, published_at, created_at"
        )
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )
    return response.data or []


def _get_recent_candidates(limit: int = RECENT_CANDIDATES_LIMIT) -> list[dict]:
    """
    Return the most recently created candidates, joined with their applied job.

    The embedded `jobs` relationship works because candidates.job_id has a
    foreign key to jobs.id (candidates_job_id_fkey).
    """
    response = (
        supabase
        .table("candidates")
        .select(
            "id, name, email, phone, pipeline_status, created_at, "
            "job_id, jobs(title, company_name)"
        )
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )

    candidates = response.data or []

    # Flatten the embedded job so the frontend gets a clean, predictable shape.
    for candidate in candidates:
        job = candidate.pop("jobs", None) or {}
        candidate["applied_job_title"] = job.get("title")
        candidate["applied_company"] = job.get("company_name")

    return candidates


def get_dashboard_data() -> dict:
    """
    Build the full dashboard payload consumed by GET /hr/dashboard.

    Returns:
        {
            "total_jobs": int,
            "published_jobs": int,
            "draft_jobs": int,
            "closed_jobs": int,
            "total_candidates": int,
            "recent_jobs": list[dict],
            "recent_candidates": list[dict],
        }
    """
    return {
        "total_jobs": _count_jobs(),
        "published_jobs": _count_jobs("published"),
        "draft_jobs": _count_jobs("draft"),
        "closed_jobs": _count_jobs("closed"),
        "total_candidates": _count_candidates(),
        "recent_jobs": _get_recent_jobs(),
        "recent_candidates": _get_recent_candidates(),
    }




"""
Dashboard Service
-----------------
Business logic for the HR Dashboard home page (GET /hr/dashboard).

Responsibilities:
- Aggregate job counts by status (total / published / draft / closed)
- Count total candidates
- Fetch recent jobs and recent candidates

NOTE:
- Reuses the existing Supabase client. No DB redesign.
- No repository layer (per project convention: routes -> services -> supabase).
"""
