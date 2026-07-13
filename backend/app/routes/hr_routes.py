import time

from fastapi import APIRouter, HTTPException, Query

from app.core.logger import logger

from app.services.dashboard_service import get_dashboard_data
from app.services.hr_job_service import list_jobs
from app.services.company_service import get_companies
from app.services.candidate_service import list_candidates
from app.services.analytics_service import get_analytics

router = APIRouter(prefix="/hr", tags=["HR Dashboard"])

from app.schemas.note_schema import CreateNoteRequest

from app.services.candidate_notes_service import (
    create_note,
    get_notes,
)

from app.dependencies.auth import get_current_user
from fastapi import Depends
from app.dependencies.auth import get_current_user

@router.get("/dashboard")
def dashboard(
    current_user=Depends(get_current_user)
):
    """
    Dashboard home stats + recent jobs/candidates.
    """
    start_time = time.time()

    logger.info("=" * 80)
    logger.info("GET /hr/dashboard")
    logger.info("Fetching HR dashboard data...")

    try:
        result = get_dashboard_data()

        execution_time = round(time.time() - start_time, 2)

        logger.info("Dashboard data fetched successfully.")
        logger.info(f"Execution Time: {execution_time} sec")
        logger.info("=" * 80)

        return result

    except Exception:
        logger.exception("Failed to fetch dashboard data.")
        raise HTTPException(
            status_code=500,
            detail="Dashboard error."
        )


@router.get("/jobs")
def jobs(
    current_user=Depends(get_current_user),
    company: str | None = Query(default=None),
    status: str |None = Query(default=None),
    search: str |None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
):
    """
    All jobs with filters + pagination.
    """
    start_time = time.time()

    logger.info("=" * 80)
    logger.info("GET /hr/jobs")
    logger.info(
        f"Filters -> company={company}, "
        f"status={status}, "
        f"search={search}, "
        f"page={page}, "
        f"page_size={page_size}"
    )

    try:
        result = list_jobs(
            company=company,
            status=status,
            search=search,
            page=page,
            page_size=page_size,
        )

        execution_time = round(time.time() - start_time, 2)

        logger.info("Jobs fetched successfully.")
        logger.info(f"Execution Time: {execution_time} sec")
        logger.info("=" * 80)

        return result

    except Exception:
        logger.exception("Failed to fetch jobs.")
        raise HTTPException(
            status_code=500,
            detail="Jobs error."
        )


@router.get("/companies")
def companies():
    """
    Get unique company names.
    """
    start_time = time.time()

    logger.info("=" * 80)
    logger.info("GET /hr/companies")
    logger.info("Fetching company list...")

    try:
        companies = get_companies()

        execution_time = round(time.time() - start_time, 2)

        logger.info(f"Companies fetched: {len(companies)}")
        logger.info(f"Execution Time: {execution_time} sec")
        logger.info("=" * 80)

        return {
            "companies": companies
        }

    except Exception:
        logger.exception("Failed to fetch companies.")
        raise HTTPException(
            status_code=500,
            detail="Companies error."
        )


@router.get("/candidates")
def candidates():
    """
    Get all candidates.
    """
    start_time = time.time()

    logger.info("=" * 80)
    logger.info("GET /hr/candidates")
    logger.info("Fetching candidates...")

    try:
        candidate_list = list_candidates()

        execution_time = round(time.time() - start_time, 2)

        logger.info(f"Candidates fetched: {len(candidate_list)}")
        logger.info(f"Execution Time: {execution_time} sec")
        logger.info("=" * 80)

        return {
            "candidates": candidate_list
        }

    except Exception:
        logger.exception("Failed to fetch candidates.")
        raise HTTPException(
            status_code=500,
            detail="Candidates error."
        )


@router.get("/analytics")
def analytics():
    """
    Get analytics for HR dashboard.
    """
    start_time = time.time()

    logger.info("=" * 80)
    logger.info("GET /hr/analytics")
    logger.info("Fetching analytics...")

    try:
        result = get_analytics()

        execution_time = round(time.time() - start_time, 2)

        logger.info("Analytics generated successfully.")
        logger.info(f"Execution Time: {execution_time} sec")
        logger.info("=" * 80)

        return result

    except Exception:
        logger.exception("Failed to generate analytics.")
        raise HTTPException(
            status_code=500,
            detail="Analytics error."
        )
    


# --- add to the existing service imports block near the top ---
from app.services.candidate_search_service import search_candidates


# --- add this endpoint (e.g. right after the existing @router.get("/candidates")) ---
@router.get("/candidates/search")
def candidates_search(
    query: str | None = Query(default=None),
    experience: float | None = Query(default=None, ge=0),
    location: str | None = Query(default=None),
    company: str | None = Query(default=None),
    pipeline_status: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
):
    """
    Talent Pool keyword search across candidate profiles.

    Phase 1: plain SQL keyword matching (no AI). Keyword is matched against
    name, email, location, current company, skills, resume text, projects,
    education and experience. Optional filters: minimum experience, location,
    company, pipeline status. Results are ranked by match_score, then
    ats_score, experience and recency.
    """
    start_time = time.time()
    logger.info("=" * 80)
    logger.info("GET /hr/candidates/search")
    logger.info(
        f"Params -> query={query!r}, experience={experience}, "
        f"location={location!r}, company={company!r}, "
        f"pipeline_status={pipeline_status!r}, "
        f"page={page}, page_size={page_size}"
    )
    try:
        result = search_candidates(
            query=query,
            experience=experience,
            location=location,
            company=company,
            pipeline_status=pipeline_status,
            page=page,
            page_size=page_size,
        )
        execution_time = round(time.time() - start_time, 2)
        logger.info(
            f"Talent Pool search returned {result['total']} match(es)."
        )
        logger.info(f"Execution Time: {execution_time} sec")
        logger.info("=" * 80)
        return result
    except Exception:
        logger.exception("Failed to run Talent Pool search.")
        raise HTTPException(
            status_code=500,
            detail="Candidate search error.",
        )





@router.get("/candidates/{candidate_id}/notes")
def get_candidate_notes(
    candidate_id: str,
    current_user=Depends(get_current_user),
):

    logger.info("=" * 80)
    logger.info(
        f"GET /hr/candidates/{candidate_id}/notes"
    )

    notes = get_notes(candidate_id)

    logger.info(
        f"Returned {len(notes)} recruiter note(s)"
    )

    return {
        "notes": notes
    }


@router.post("/candidates/{candidate_id}/notes")
def add_candidate_note(
    candidate_id: str,
    request: CreateNoteRequest,
    current_user=Depends(get_current_user),
):

    logger.info("=" * 80)
    logger.info(
        f"POST /hr/candidates/{candidate_id}/notes"
    )

    note = create_note(
        candidate_id=candidate_id,
        hr_user_id=current_user["id"],
        note_text=request.note_text,
    )

    logger.info("Recruiter note created.")

    return {
        "message": "Recruiter note added successfully.",
        "note": note,
    }