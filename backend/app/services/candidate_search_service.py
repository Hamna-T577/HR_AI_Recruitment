# backend/app/services/candidate_search_service.py
"""
Candidate Search Service
------------------------
Talent Pool keyword search for GET /hr/candidates/search.

Phase 1: plain SQL keyword matching via the PostgreSQL RPC
`search_candidates`. No AI, embeddings, or vector search.

Architecture: routes -> services -> supabase (no repository layer).
The heavy lifting (TEXT[] + JSONB scanning, scoring, sorting, paging)
happens inside the RPC in a single round-trip. This service only:
  - normalises inputs,
  - splits the keyword string into terms,
  - calls supabase.rpc(...),
  - flattens rows into the API response shape.
"""

import time

from app.core.logger import logger
from app.database.supabase_client import supabase

_RPC_NAME = "search_candidates"


def _split_terms(query: str | None) -> list[str]:
    """Split a raw keyword string into de-duplicated, non-empty terms."""
    if not query:
        return []
    seen: list[str] = []
    for token in query.strip().split():
        token = token.strip()
        if token and token.lower() not in {t.lower() for t in seen}:
            seen.append(token)
    return seen


def _flatten_row(row: dict) -> dict:
    """Flatten one RPC row into the clean shape the frontend renders."""
    return {
        "id": row.get("id"),
        "name": row.get("name"),
        "email": row.get("email"),
        "phone": row.get("phone"),
        "location": row.get("location"),
        "experience_years": row.get("experience_years"),
        "current_company": row.get("current_company"),
        "notice_period_days": row.get("notice_period_days"),
        "expected_salary": row.get("expected_salary"),
        "ats_score": row.get("ats_score"),
        "pipeline_status": row.get("pipeline_status"),
        "skills": row.get("skills") or [],
        "projects": row.get("projects_json") or [],
        "education": row.get("education_json") or [],
        "experience": row.get("experience_json") or [],
        "resume_summary": row.get("resume_summary"),
        "parse_status": row.get("parse_status"),
        "resume_file_name": row.get("resume_file_name"),
        "resume_storage_path": row.get("resume_storage_path"),
        "matched_terms": row.get("matched_terms") or [],
        "match_score": row.get("match_score"),
    }


def search_candidates(
    *,
    query: str | None = None,
    experience: float | None = None,
    location: str | None = None,
    company: str | None = None,
    pipeline_status: str | None = None,
    page: int = 1,
    page_size: int = 20,
) -> dict:
    """
    Run a Talent Pool search and return a paginated result set.

    Returns:
        {
            "results": [ {...candidate...}, ... ],
            "total": int,
            "page": int,
            "page_size": int,
        }
    """
    start_time = time.time()

    terms = _split_terms(query)
    offset = (page - 1) * page_size

    logger.info(
        "Talent Pool search -> "
        f"terms={terms}, experience>={experience}, "
        f"location={location!r}, company={company!r}, "
        f"pipeline_status={pipeline_status!r}, "
        f"page={page}, page_size={page_size}"
    )

    params = {
        "p_terms": terms,
        "p_experience": experience,
        "p_location": location or None,
        "p_company": company or None,
        "p_pipeline_status": pipeline_status or None,
        "p_limit": page_size,
        "p_offset": offset,
    }

    try:
        response = supabase.rpc(_RPC_NAME, params).execute()
        rows = response.data or []

        total = int(rows[0]["total_count"]) if rows else 0
        results = [_flatten_row(row) for row in rows]

        execution_time = round(time.time() - start_time, 2)
        logger.info(
            f"Talent Pool search matched {total} candidate(s), "
            f"returning {len(results)} on page {page}. "
            f"Execution Time: {execution_time} sec"
        )

        return {
            "results": results,
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    except Exception:
        logger.exception("Talent Pool search failed.")
        raise


