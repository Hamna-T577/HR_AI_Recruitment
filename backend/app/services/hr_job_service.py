

from app.database.supabase_client import supabase


# Sensible defaults for pagination. Kept here so the route stays thin.
DEFAULT_PAGE = 1
DEFAULT_PAGE_SIZE = 10

# Only the columns the Jobs table actually renders. Keeps payloads light.
_JOB_COLUMNS = (
    "id, title, company_name, location, employment_type, "
    "experience_years, status, apply_link_token, "
    "published_at, closed_at, created_at"
)


def _get_candidate_counts(job_ids: list[str]) -> dict[str, int]:
    """
    Return a mapping of {job_id: candidate_count} for the given job ids.

    Done in a single query (candidates filtered by job_id IN job_ids) and
    counted in Python to avoid an N+1 query per job. If there are no job ids,
    we short-circuit and skip the DB call entirely.
    """
    if not job_ids:
        return {}

    response = (
        supabase
        .table("candidates")
        .select("job_id")
        .in_("job_id", job_ids)
        .execute()
    )

    counts: dict[str, int] = {}
    for row in response.data or []:
        job_id = row.get("job_id")
        if job_id is None:
            continue
        counts[job_id] = counts.get(job_id, 0) + 1

    return counts


def list_jobs(
    company: str | None = None,
    status: str | None = None,
    search: str | None = None,
    page: int = DEFAULT_PAGE,
    page_size: int = DEFAULT_PAGE_SIZE,
) -> dict:
    """
    List jobs for the dashboard with filters, search, pagination and
    per-job candidate counts.

    Args:
        company:   Filter to a single company (exact company_name match).
        status:    Filter to a single job status (draft | published | closed).
        search:    Free-text search across title / company_name / location.
        page:      1-based page number.
        page_size: Rows per page.

    Returns:
        {
            "jobs": list[dict],   # each job + "candidate_count"
            "total": int,         # total rows matching the filters
            "page": int,
            "page_size": int,
            "total_pages": int,
        }
    """
    # Guard against bad pagination input coming from the query string.
    if page < 1:
        page = DEFAULT_PAGE
    if page_size < 1:
        page_size = DEFAULT_PAGE_SIZE

    # Base query. count="exact" gives us the total for pagination in the
    # same round trip as the page of data.
    query = (
        supabase
        .table("jobs")
        .select(_JOB_COLUMNS, count="exact")
    )

    # --- Server-side filters -------------------------------------------------
    if company:
        query = query.eq("company_name", company)

    if status:
        query = query.eq("status", status)

    if search:
        # Case-insensitive partial match across the three searchable columns.
        term = f"%{search}%"
        query = query.or_(
            f"title.ilike.{term},"
            f"company_name.ilike.{term},"
            f"location.ilike.{term}"
        )

    # --- Sorting + pagination ------------------------------------------------
    # Newest first. `range` is inclusive on both ends and 0-indexed.
    start = (page - 1) * page_size
    end = start + page_size - 1

    query = query.order("created_at", desc=True).range(start, end)

    response = query.execute()

    jobs = response.data or []
    total = response.count or 0

    # --- Attach candidate counts for just this page of jobs ------------------
    job_ids = [job["id"] for job in jobs]
    candidate_counts = _get_candidate_counts(job_ids)

    for job in jobs:
        job["candidate_count"] = candidate_counts.get(job["id"], 0)

    # Ceiling division for total pages, safe when total is 0.
    total_pages = (total + page_size - 1) // page_size if total else 0

    return {
        "jobs": jobs,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }




# backend/app/services/hr_job_service.py
"""
HR Job Service
--------------
Business logic for the HR Dashboard Jobs page (GET /hr/jobs).

Responsibilities:
- List jobs with server-side filtering:
    * company     (exact match on jobs.company_name)
    * status      (exact match on jobs.status: draft | published | closed)
    * search      (case-insensitive across title / company_name / location)
- Pagination (page + page_size)
- Attach candidate_count per job (candidates.job_id -> jobs.id)

NOTE:
- Reuses the existing Supabase client. No DB redesign, no repository layer.
- Column names come from the deployed schema (jobs, candidates).
- Status values are NOT hardcoded here; callers pass whatever the DB uses.
"""