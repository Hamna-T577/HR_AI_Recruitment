import time

from fastapi import APIRouter, HTTPException

from app.core.logger import logger
from app.services.job_service import publish_job

router = APIRouter()


@router.post("/jobs/{job_id}/publish")
def publish(job_id: str):
    """
    Publish a job and generate the apply link.
    """
    start_time = time.time()

    logger.info("=" * 80)
    logger.info("POST /hr/jobs/%s/publish", job_id)
    logger.info("Publishing job...")

    try:
        result = publish_job(job_id)

        execution_time = round(time.time() - start_time, 2)

        logger.info("Job published successfully.")
        logger.info("Job ID: %s", job_id)

        # Optional: Log the apply link if it exists
        if isinstance(result, dict):
            apply_link = result.get("apply_link")
            if apply_link:
                logger.info("Apply Link: %s", apply_link)

        logger.info("Execution Time: %s sec", execution_time)
        logger.info("=" * 80)

        return result

    except HTTPException:
        logger.exception("HTTP error while publishing job. Job ID: %s", job_id)
        raise

    except Exception:
        logger.exception("Unexpected error while publishing job. Job ID: %s", job_id)
        raise HTTPException(
            status_code=500,
            detail="Failed to publish job."
        )