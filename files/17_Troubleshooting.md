# 17 — Troubleshooting

## Purpose
Document real, code-verifiable issues and gaps in the current implementation — not hypothetical ones — so a new developer isn't surprised by them.

## "Add custom question" fails from the UI

**Symptom:** Clicking "Add" on the screening-questions panel (`JobDetails.jsx`, and the chat-side `QuestionList`/`AddQuestionDialog`) fails or 404s.
**Cause:** `services/question_service.add_question()` exists, and both frontend API layers (`src/api.js`'s `addQuestion`, `src/api/hr.ts`'s `addQuestionApi`) call `POST /questions` (i.e., `POST /hr/questions`) expecting it to exist — but `app/routes/screening.py` never defines a `POST /` handler on its router. Only `POST /generate/{job_id}` and `POST /assistant` exist as `POST` routes.
**Fix:** Add a route in `screening.py`:
```python
@router.post("/")
def create(body: AddQuestion):
    add_question(body.job_id, body.question, body.question_type)
    return {"message": "Added", "questions": get_questions(body.job_id)}
```
(`AddQuestion` is already defined in the file, just unused.)

## Job Details page can't fetch a single job directly

**Symptom:** `JobDetails.jsx` fetches up to 100 jobs (`getJobs({ page_size: 100 })`) and filters client-side for the matching id, with a comment in the code acknowledging this is a workaround ("Assume GET /jobs with id filter, but no specific endpoint...").
**Cause:** No `GET /hr/jobs/{id}` endpoint exists in `hr_routes.py`.
**Impact:** Once there are more than 100 jobs, `JobDetails` can silently fail to find a job created after the 100th.
**Fix:** Add `GET /hr/jobs/{job_id}` backed by a new `hr_job_service.get_job(job_id)`, and switch `JobDetails.jsx` to call it directly.

## Apply link shown to HR may not match the link actually generated

**Symptom:** The publish flow (`PublishSuccess.tsx`) shows the apply link returned by `POST /hr/jobs/{id}/publish` — a hardcoded ngrok domain baked into `job_service.publish_job()` (`https://country-flavorful-hesitant.ngrok-free.dev/apply/{token}`). But `JobDetails.jsx`'s separate "Copy Apply Link" button builds its own URL from `job.apply_link_token` using a **different** hardcoded host (`http://127.0.0.1:8501/apply/{token}`).
**Cause:** Two independent hardcoded base URLs, never reconciled.
**Impact:** Depending on which UI element HR uses to copy the link, they may share a broken or wrong URL with candidates.
**Fix:** Make the apply-link base URL a single configuration value (env var), and have every UI element read it from the publish API response instead of reconstructing it locally.

## Login / auth appears to do nothing

**Symptom:** Logging in via `Login.jsx` seems to have no effect; navigating to `/login` shows nothing.
**Cause:** `/login` is not a registered route in `App.jsx`, and no route is wrapped in `PrivateRoute`. `Login.jsx` accepts any non-empty username/password and stores a mock token (`localStorage.setItem('hr_token', 'mock_token')`), but nothing reads or validates that token against the backend — the backend has no auth middleware at all.
**Impact:** There is currently no real authentication anywhere in the HR module. Anyone who can reach the API can call every endpoint.
**Fix:** Either wire up real auth end-to-end (register `/login`, wrap protected routes in `PrivateRoute`, validate a real JWT server-side), or remove the unused login scaffolding to avoid confusing future contributors.

## `created_by` on every job is a hardcoded placeholder UUID

**Symptom:** Every job's `created_by` field is the same value regardless of who is "logged in": `"11111111-1111-1111-1111-111111111111"` (hardcoded in `hr_chat.save_job_endpoint`).
**Cause:** No real user/session identity flows from the frontend to the backend.
**Impact:** Multi-HR-user attribution is not possible today.
**Fix:** Requires the auth fix above, then threading the real user id through the save-job request.

## Chat history disappears after a corrupted `chats.json`

**Symptom:** All chat/job-creation history vanishes.
**Cause:** `chat_service._load_chats()` catches `json.JSONDecodeError`/`IOError` and returns `{}` silently — a corrupted or partially-written `data/chats.json` (e.g., from a crash mid-write, since there's no atomic write or locking) is treated as "no data" rather than surfaced as an error.
**Fix:** Log a warning/error when this fallback triggers, and consider atomic writes (write to a temp file, then rename) plus a backup-on-corruption strategy.

## Supabase credentials printed to console

**Symptom:** Every process start prints `URL = ...` and `KEY = ...` to stdout.
**Cause:** Debug `print()` statements left in `app/database/supabase_client.py`.
**Impact:** Sensitive credentials land in terminal history/log aggregators.
**Fix:** Remove both `print()` calls.

## CORS errors from a different origin/port

**Symptom:** None expected in local dev — `main.py` sets `allow_origins=["*"]`, so this should not occur unless someone tightens it. If a future contributor restricts CORS, note that both frontends currently expect to run against `http://127.0.0.1:8000` with no origin restriction.

## Supabase / Groq / Tavily connection errors

**Symptom:** `500` responses from most endpoints, or a chat turn that never gets a reply.
**Cause:** Any of the four required env vars (`GROQ_API_KEY`, `SUPABASE_URL`, `SUPABASE_KEY`, `TAVILY_API_KEY`) missing or invalid.
**Fix:** Confirm `.env` is present in `backend/backend/` and `uvicorn` was started from that directory (the logger's relative `logs/` path and `python-dotenv`'s default `.env` lookup both depend on the working directory).

## LangGraph state fields not persisting

**Symptom:** A new field added to `JDState` never seems to survive across chat turns.
**Cause:** `hr_chat.chat()` only copies back keys from the graph's result that already exist in the persisted `draft` — and the draft's shape comes from `chat_service.get_empty_draft()`, not from `JDState` directly. If a field is added to `JDState` but not to `get_empty_draft()`, it will be computed correctly within a single turn but discarded before the next turn.
**Fix:** Always update both files together (see [15_Developer_Guide.md](15_Developer_Guide.md)).
