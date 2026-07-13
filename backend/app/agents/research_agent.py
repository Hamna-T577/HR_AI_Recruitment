import os
import time

from tavily import TavilyClient

from app.core.logger import logger

client = TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
)


def research_job(title: str):
    """
    Research a job role using Tavily.
    Returns market information including
    skills, responsibilities, salary and trends.
    """

    start_time = time.time()

    logger.info("=" * 80)
    logger.info("AI AGENT: Research Agent")
    logger.info("Starting market research...")
    logger.info("Job Title: %s", title)

    query = f"""
{title} job description,
required skills,
responsibilities,
requirements,
salary range in India
"""

    logger.info("Preparing Tavily search query...")

    # Uncomment only while debugging search quality
    # logger.debug("Search Query: %s", query)

    try:

        logger.info("Calling Tavily Search API...")

        result = client.search(
            query=query,
            search_depth="advanced",
            max_results=5
        )

        results = result.get("results", [])

        logger.info(
            "Research completed successfully. Results found: %d",
            len(results)
        )

        if results:
            logger.info(
                "Top Result: %s",
                results[0].get("title", "N/A")
            )

        execution_time = round(time.time() - start_time, 2)

        logger.info(
            "Research Agent completed successfully in %.2f sec.",
            execution_time
        )

        logger.info("=" * 80)

        return result

    except Exception:
        logger.exception("Research Agent failed.")
        raise