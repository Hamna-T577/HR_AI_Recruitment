
from collections import Counter

from app.database.supabase_client import supabase


def _job_totals() -> dict:
    """Job counts by status + candidate total. COUNT(*) style."""
    def count(status: str | None = None) -> int:
        q = supabase.table("jobs").select("id", count="exact")
        if status:
            q = q.eq("status", status)
        return q.execute().count or 0

    total_candidates = (
        supabase.table("candidates").select("id", count="exact").execute().count
        or 0
    )

    return {
        "total_jobs": count(),
        "published_jobs": count("published"),
        "draft_jobs": count("draft"),
        "closed_jobs": count("closed"),
        "total_candidates": total_candidates,
    }


def get_analytics() -> dict:
    """
    Build the analytics payload.

    Pulls jobs once (company_name, status, created_at) and derives
    the per-company / per-month / status breakdowns in Python.
    """
    totals = _job_totals()

    jobs = (
        supabase
        .table("jobs")
        .select("company_name, status, created_at")
        .execute()
        .data
        or []
    )

    company_counter: Counter = Counter()
    month_counter: Counter = Counter()

    for job in jobs:
        company = (job.get("company_name") or "Unknown").strip() or "Unknown"
        company_counter[company] += 1

        created = job.get("created_at")
        if created and len(created) >= 7:
            # created_at is an ISO timestamp; YYYY-MM is the first 7 chars.
            month_counter[created[:7]] += 1

    jobs_per_company = [
        {"company": c, "count": n}
        for c, n in sorted(company_counter.items(), key=lambda x: x[1], reverse=True)
    ]

    jobs_per_month = [
        {"month": m, "count": month_counter[m]}
        for m in sorted(month_counter.keys())
    ]

    published_vs_draft = [
        {"status": "published", "count": totals["published_jobs"]},
        {"status": "draft", "count": totals["draft_jobs"]},
        {"status": "closed", "count": totals["closed_jobs"]},
    ]

    return {
        "totals": totals,
        "jobs_per_company": jobs_per_company,
        "jobs_per_month": jobs_per_month,
        "published_vs_draft": published_vs_draft,
    }