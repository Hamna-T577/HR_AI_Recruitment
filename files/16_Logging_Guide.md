# 16 — Logging Guide

## Purpose
Document the logging strategy actually implemented in `app/core/logger.py` and used throughout the routes, services, and agents.

## Logger Configuration (`app/core/logger.py`)

```python
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler(f"{LOG_DIR}/app.log"),
        logging.StreamHandler()
    ]
)

logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

logger = logging.getLogger("HR-AI")
```

- Single named logger (`"HR-AI"`), imported everywhere as `from app.core.logger import logger`.
- Writes to both a file (`logs/app.log`, path relative to the process's working directory) and the console.
- `httpx`/`httpcore` (used internally by the Groq/Supabase/Tavily HTTP clients) are explicitly quieted to `WARNING` to avoid flooding the log with HTTP request noise.
- No log rotation — `FileHandler` appends indefinitely; `app.log` will grow without bound.
- No `DEBUG` level used in production paths — several `logger.debug(...)` calls exist but are commented out in the agent files (e.g., `# logger.debug(prompt)`), left in place as manual debugging toggles.

## Route Logs

Every route in `hr_routes.py`, and most in `screening.py`/`job_routes.py`, follows this shape:
```python
start_time = time.time()
logger.info("=" * 80)
logger.info("METHOD /path")
logger.info("Fetching ...")
try:
    result = some_service_call(...)
    execution_time = round(time.time() - start_time, 2)
    logger.info("... fetched successfully.")
    logger.info(f"Execution Time: {execution_time} sec")
    logger.info("=" * 80)
    return result
except Exception:
    logger.exception("Failed to ...")
    raise HTTPException(status_code=500, detail="... error.")
```
`hr_chat.py` follows a looser variant — logs are present but not wrapped in a single top-level try/except for every handler (see [12_Routes.md](12_Routes.md)).

## Service Logs
Services generally do **not** log directly — logging happens at the route and agent layers. `chat_service.py` and `question_service.py` have no logging calls at all.

## Agent Logs
Every agent (`research_agent.py`, `screening_question_agent.py`, `question_editor_agent.py`) follows a consistent pattern: an opening `"="*80` separator, an `"AI AGENT: <name>"` line, input parameters logged, a log line before invoking the LLM/search, a log line with the result count/summary, and a final execution-time line. `job_extraction.py` (called every single chat turn) does **not** follow this pattern — it has no logging at all; logging for extraction happens instead in the calling LangGraph node (`collect_info`).

## LangGraph Logs
`graph/nodes.py` logs inside `collect_info` (extracted fields) and `search_job_data` (research trigger/completion) using the same `logger`, but also has leftover `print(...)` statements (`print("STATE AFTER EXTRACTION:")`, `print(state)`, `print("MISSING FIELDS:", missing)`) — these bypass the logger entirely and only appear in stdout/console, not in `app.log`. `generate_jd` and `modify_jd` have no logging or print statements at all.

## Error Logs
`logger.exception(...)` is used consistently at the point of failure across routes and agents — this automatically includes the traceback in the log output (Python's `logging.exception` behavior), which is why plain `logger.error(...)` is not used anywhere in this codebase.

## Best Practices Followed
- Consistent execution-time measurement for performance visibility.
- `logger.exception` (not `logger.error`) at failure points, preserving stack traces.
- Third-party HTTP noise suppressed globally.

## Best Practices To Adopt
- Replace the stray `print(...)` calls in `graph/nodes.py` with `logger.debug(...)` calls, so they respect the configured log level and land in `app.log`.
- Add log rotation (e.g., `RotatingFileHandler`) to bound `app.log`'s size.
- Add logging to `chat_service.py` and `question_service.py` for write operations (currently invisible in the logs even though they touch persistent state).
- Make `job_extraction.py` follow the same agent logging convention as the other three agents.
