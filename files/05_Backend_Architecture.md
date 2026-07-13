# 05 — Backend Architecture

## Purpose
Describe how the FastAPI backend is composed and how a request travels through it.

## FastAPI App Composition (`main.py`)

```python
app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True,
                    allow_methods=["*"], allow_headers=["*"])

app.include_router(hr_router,        prefix="/hr")   # app/routes/hr_chat.py
app.include_router(screening_router, prefix="/hr")   # app/routes/screening.py (already prefixed "/questions")
app.include_router(job_routes.router, prefix="/hr", tags=["Jobs"])
app.include_router(hr_routes.router)                  # already prefixed "/hr" internally
```

**Note (observed as-is, not a design recommendation):** `main.py` contains a redundant second import block (`from app.routes import hr_chat, job_routes, screening`) that re-imports modules already imported above and is unused — dead code, harmless but worth cleaning up.

Resulting effective route prefixes:

| Router | File | Effective prefix |
|---|---|---|
| `hr_router` | `routes/hr_chat.py` | `/hr` |
| `screening_router` | `routes/screening.py` | `/hr/questions` |
| `job_routes.router` | `routes/job_routes.py` | `/hr` |
| `hr_routes.router` | `routes/hr_routes.py` | `/hr` (built into the router itself) |

## Layering

```
Route (app/routes/*.py)
   ↓ calls
Service (app/services/*.py)  — business logic + Supabase access
   ↓ calls
Supabase client (app/database/supabase_client.py)
```

Agents and the LangGraph workflow sit alongside this, called directly from routes (`hr_chat.py` calls `graph.invoke`, `screening.py` calls the agents directly rather than through a service wrapper).

**Deviation from the layering above:** `routes/screening.py` and `routes/hr_chat.py` both import `supabase` directly and issue queries inline (e.g., fetching a single job row before generating questions), instead of going through a service function. This is a real inconsistency in the codebase, not a documentation simplification.

## Execution Flow: a Chat Turn

1. `POST /hr/chat` hits `hr_chat.chat(request)`.
2. `ChatService.get_chat(chat_id)` reads `data/chats.json`; if missing, `ChatService.create_chat(chat_id)` initializes it.
3. The stored `draft` (a flat dict of JD fields) is merged with the incoming message into a LangGraph state dict.
4. `graph.invoke(state)` runs the compiled StateGraph (see [08_LangGraph_Workflow.md](08_LangGraph_Workflow.md)).
5. Only keys that already exist in `draft` are copied back from the graph's result (this means `state.py`'s `JDState` fields must match `chat_service.get_empty_draft()`'s keys, or new fields silently won't persist — see [17_Troubleshooting.md](17_Troubleshooting.md)).
6. Both the user and assistant messages are appended to the chat's message list; the draft is re-saved; the response is returned.

## Configuration

Environment variables (loaded via `python-dotenv`'s `load_dotenv()` in `llm_service.py` and `supabase_client.py`):

| Variable | Used by | Purpose |
|---|---|---|
| `GROQ_API_KEY` | `services/llm_service.py` | Authenticates the Groq LLM client |
| `SUPABASE_URL` | `database/supabase_client.py` | Supabase project URL |
| `SUPABASE_KEY` | `database/supabase_client.py` | Supabase API key |
| `TAVILY_API_KEY` | `agents/research_agent.py` | Authenticates Tavily search |

No `.env.example` or `requirements.txt` is present in the uploaded archive — required packages are inferred from imports (see [14_Deployment.md](14_Deployment.md)).

**Note:** `database/supabase_client.py` prints the URL and key to stdout at import time (`print("URL =", ...)`, `print("KEY =", ...)`) — a debug leftover that should be removed before any shared/production deployment, since it exposes the Supabase key in process logs/console output.

## Utilities

- `app/core/logger.py` — single shared logger instance (`"HR-AI"`), see [16_Logging_Guide.md](16_Logging_Guide.md).
- No dedicated "utils" folder exists in the backend; small helpers (e.g., experience-year parsing, employment-type normalization) are written inline inside `hr_chat.save_job_endpoint`.

## Error Handling Pattern

Routes generally wrap service/agent calls in `try/except`, log via `logger.exception(...)`, and re-raise as `HTTPException(status_code=500, ...)`. Two duplicate `DELETE /{question_id}` handlers exist in `screening.py` (identical code, defined twice) — the second definition simply shadows the first at import time; it has no functional effect but is dead code.

## Dependencies (inferred from imports)

`fastapi`, `pydantic`, `langgraph`, `langchain-groq`, `python-dotenv`, `supabase` (Python client), `tavily-python`.

## Best Practices Followed

- Consistent structured logging with start/end markers and execution-time measurement in most routes.
- Pydantic schemas isolate LLM output shape from route request/response shape.

## Best Practices To Adopt

- Move ad-hoc Supabase queries out of route files and into the corresponding service module.
- Add a `requirements.txt` / `pyproject.toml` pinning dependency versions.
- Remove the debug `print()` calls that log credentials.
