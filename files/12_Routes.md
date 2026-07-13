# 12 — Routes

## Purpose
Complement [10_API_Documentation.md](10_API_Documentation.md) (contract-level) with the request-handling flow inside each route file: validation, service calls, logging, and error paths.

## `app/routes/hr_chat.py`

Defines two local Pydantic request models: `ChatRequest {chat_id, message}`, `SaveJobRequest {chat_id}`. No response models are declared — FastAPI infers the response schema from the returned dict (no `response_model=` used anywhere in this file).

**Request flow — `POST /hr/chat`:**
1. Log request start, chat id, message.
2. `ChatService.get_chat` → create if missing.
3. Build LangGraph state from `draft` + `current_message`.
4. `graph.invoke(state)`.
5. Merge result keys back into `draft` (only pre-existing keys).
6. Append both messages, update draft, maybe auto-title.
7. Log execution time, return payload.
**Validation:** none beyond Pydantic's basic type-checking on the request body (both fields are required strings).
**Errors:** unhandled — no try/except wraps this handler.

**Request flow — `POST /hr/save-job`:**
1. Fetch chat; `404` if missing.
2. `400` if `draft.jd_generated` is falsy.
3. `400` if `draft.title` is falsy.
4. Normalize `employment_type`, parse `experience_years`.
5. Build `job_data` dict (includes the **hardcoded** `created_by` UUID).
6. `save_job(job_data)` → extract `job_id` from the response.
7. Re-fetch the job row (`.single()`).
8. `generate_screening_questions(job.data)` → `save_questions(job_id, questions)` → `get_questions(job_id)`.
9. `ChatService.mark_job_saved`.
10. Return success payload.
**Errors:** the entire body from step 4 onward is wrapped in one `try/except`, re-raised as `500` with the original exception message included in `detail`.

**`POST /hr/new-chat`, `GET /hr/chat/{chat_id}`, `GET /hr/chats`, `DELETE /hr/chat/{chat_id}`:** thin pass-throughs to `ChatService`, each with a `404` if the target chat_id isn't found (except list/new-chat, which can't 404).

## `app/routes/screening.py`

Local Pydantic models: `UpdateQuestion {question}`, `AddQuestion {job_id, question, question_type="technical"}` (declared but **not attached to any route** — see notes below), `ReorderRequest {job_id, question_ids}`, `AssistantRequest {job_id, prompt}`.

**Request flow — `POST /questions/generate/{job_id}`:**
1. Fetch job directly via `supabase` (not through a service) — `404` if not found.
2. `generate_screening_questions(job.data)`.
3. `save_questions(job_id, questions)`.
4. Return `{message, questions}`.
**Errors:** wrapped in `try/except`, logged, re-raised as-is (not converted to an `HTTPException` on the generic `except` branch — only the explicit `404` is an `HTTPException`; other exceptions propagate as raw 500s from FastAPI's default handler).

**Request flow — `GET /questions/{job_id}`, `PUT /questions/{question_id}`, `DELETE /questions/{question_id}`, `PATCH /questions/reorder`:** each is a thin pass-through to the corresponding `question_service` function, wrapped in `try/except` that logs and re-raises.

**Request flow — `POST /questions/assistant`:**
1. Fetch job directly via `supabase` — `404` if not found.
2. `get_questions(job_id)` for context.
3. `edit_questions(job.data, questions, prompt)` → list of operations.
4. `apply_operations(job_id, operations)` → updated question list.
5. Return `{success, operations, questions}` (operations serialized via `.model_dump()`).

**Notable gap:** `AddQuestion` is defined as a request model but no route uses it — there is no `POST /questions` endpoint in this file, even though `question_service.add_question()` exists and the frontend calls it. See [17_Troubleshooting.md](17_Troubleshooting.md).

## `app/routes/job_routes.py`

**Request flow — `POST /jobs/{job_id}/publish`:**
1. Call `publish_job(job_id)`.
2. Log the apply link if present.
3. Return the result.
**Validation:** none — no check that the job exists or is in `draft` status before publishing.
**Errors:** `HTTPException`s are re-raised as-is; any other exception becomes a `500` with a generic "Failed to publish job." message.

## `app/routes/hr_routes.py`

Query-parameter validation is handled by FastAPI's `Query(...)` declarations directly in the `jobs()` signature: `page: int = Query(default=1, ge=1)`, `page_size: int = Query(default=10, ge=1, le=100)` — these enforce bounds at the framework level before the handler body runs (in addition to the belt-and-suspenders guard already present in `hr_job_service.list_jobs`).

Each of `dashboard()`, `jobs()`, `companies()`, `candidates()`, `analytics()` follows the same pattern: log start → call the matching service function → log execution time → return the result → on any exception, log and re-raise as a generic `500` with a route-specific message (`"Dashboard error."`, `"Jobs error."`, etc. — none of these expose the underlying exception text to the client, unlike `save-job`'s 500).

## Logging Consistency

Every route in `hr_routes.py` and most of `screening.py`/`job_routes.py` follows the same structured pattern:
```python
start_time = time.time()
logger.info("=" * 80)
logger.info("METHOD /path")
...
execution_time = round(time.time() - start_time, 2)
logger.info(f"Execution Time: {execution_time} sec")
logger.info("=" * 80)
```
`hr_chat.py`'s handlers follow a looser variant of the same pattern. See [16_Logging_Guide.md](16_Logging_Guide.md).

## Future Improvements
- Add the missing `POST /questions` (add-question) route so the frontend's existing call succeeds.
- Standardize error responses (some routes expose the exception string, others don't) — pick one convention.
- Add `response_model=` to route decorators for automatic response validation/OpenAPI accuracy.
