# 18 — Future Roadmap

## Purpose
Consolidate every gap and "not yet implemented" item surfaced across this documentation into one prioritized view. Items are grouped by what they'd take to fix, not by guesswork about business priority (which this documentation cannot infer from code alone).

## Correctness Fixes (small, high-value)
- Add the missing `POST /hr/questions` (add custom question) endpoint — the frontend already calls it.
- Add a `GET /hr/jobs/{job_id}` endpoint and remove the `JobDetails.jsx` client-side workaround.
- Reconcile the two different hardcoded apply-link base URLs (`job_service.publish_job` vs `JobDetails.jsx`'s copy-link handler).
- Remove the duplicate `DELETE /{question_id}` handler in `screening.py` (dead code).
- Remove the debug `print()` calls in `supabase_client.py` that log credentials.
- Remove or replace the stray `print()` calls in `graph/nodes.py` with proper logging.

## Authentication & Multi-User Support
- Decide whether real auth is in scope for the next phase; if so, wire `Login.jsx`/`PrivateRoute.jsx` into `App.jsx` and add server-side JWT validation.
- Replace the hardcoded `created_by` UUID with the real authenticated user's id.

## Data Layer
- Migrate chat/session/draft storage from `data/chats.json` to Supabase (`chat_sessions`/`chat_messages`, as originally planned in the Week 1 architecture doc), enabling multi-instance deployment and relational querying of chat history.
- Add real SQL migrations for the `jobs`, `candidates`, `candidate_profiles`, `candidate_resumes`, `screening_questions` tables so schema is version-controlled instead of inferred from usage.
- Add the `ats_score` column to `candidate_resumes`/`candidate_profiles` once scoring is implemented elsewhere (the code already has a `None` placeholder ready for it).

## Job Lifecycle
- Implement the `published → closed` transition (planned in Week 2 docs, not present in this code — no "close job" endpoint exists anywhere in `job_routes.py` or `hr_routes.py`).
- Add the pre-publish validation (title + summary + ≥1 screening question) the Week 2 plan called for; `publish_job()` currently publishes unconditionally.

## AI Quality
- Validate the Screening Question Agent's output against its own stated rules (5–7 questions, minimum type mix) instead of trusting the prompt alone.
- Replace `search_job_data`'s manual `SKILLS:`/`SALARY:` string-splitting with a structured-output schema, removing a silent-failure parsing path.
- Wrap `question_service.apply_operations` in a transaction (or equivalent all-or-nothing batching) so a failure partway through an AI-copilot edit can't leave questions in an inconsistent state.

## Frontend Consolidation
- Merge `src/api.js` and `src/api/hr.ts` into a single typed API layer.
- Move the hardcoded backend base URL into a Vite environment variable.
- Decide the fate of `backend/backend/frontend/` (superseded chat-only app) and the orphaned `nodes.py`/`state.py`/`recruitment_graph.py` prototype files inside it — delete or clearly archive them so they don't get mistaken for live code.

## Operational Hardening
- Restrict CORS before any non-local deployment.
- Add log rotation for `app.log`.
- Add a `requirements.txt`/`pyproject.toml`, `.env.example`, and ideally a Dockerfile, since none currently exist in the archive.

## Explicitly Out of Scope of This Documentation
The Candidate module (candidate-facing chatbot, resume parsing, screening-answer collection, status enquiry, duplicate-application guard) was excluded per instructions and is not present in the uploaded source code. Any future roadmap item that depends on that module's implementation (e.g., wiring `ats_score`) can only be scoped once that code is available for review.
