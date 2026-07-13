# 11 — Services

## Purpose
Document every module in `app/services/`, its responsibilities, methods, and how it handles errors.

## `llm_service.py`
**Responsibilities:** Construct the single shared Groq LLM client.
**Methods:** none — module-level `llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=os.getenv("GROQ_API_KEY"))`.
**Dependencies:** `langchain_groq`, `python-dotenv`.
**Error handling:** none — a missing `GROQ_API_KEY` will fail at first LLM call, not at import time.

## `chat_service.py`
**Responsibilities:** All persistence for chat/session/draft state, backed by `data/chats.json` (not Supabase).
**Methods (all `@staticmethod` on `ChatService`):**
- `create_chat(chat_id=None)` — creates a chat with `get_empty_draft()` as its initial draft.
- `get_chat(chat_id)` — returns the chat dict or `None`.
- `update_chat(chat_id, messages=None, draft=None, title=None)` — partial update.
- `add_message(chat_id, role, content)` — appends a timestamped message.
- `update_draft(chat_id, draft)` — thin wrapper over `update_chat`.
- `update_title(chat_id, title)` — thin wrapper over `update_chat`.
- `list_chats()` — summaries sorted by `updated_at` descending.
- `delete_chat(chat_id)` — returns `bool`.
- `get_draft(chat_id)` — returns the chat's draft or `None`.
- `auto_generate_title(chat_id, first_message)` — uses the draft's `title` if present, otherwise the first 5 words of the HR's first message (truncated to 30 chars with `...`).
- `mark_job_saved(chat_id, job_id)` — sets `draft.job_saved = True` and `draft.job_id`.
**Module function:** `get_empty_draft()` — the canonical shape of a fresh draft (must stay in sync with `JDState`'s keys, plus `job_saved`/`job_id`).
**Data returned:** plain dicts, JSON-serializable.
**Error handling:** file read failures (`json.JSONDecodeError`, `IOError`) are caught in `_load_chats()` and treated as "no chats yet" (returns `{}`) rather than raised — meaning a corrupted `chats.json` silently wipes all chat history from the app's perspective without erroring.
**Concurrency note:** no file locking — concurrent writes from multiple requests can race and overwrite each other's changes.

## `job_service.py`
**Responsibilities:** Job persistence and publishing.
**Methods:**
- `save_job(job_data)` — inserts a row into `jobs`; returns the raw Supabase response.
- `publish_job(job_id)` — generates a UUID token, updates `status`/`apply_link_token`/`published_at`; returns a dict including a **hardcoded** apply-link base URL (`https://country-flavorful-hesitant.ngrok-free.dev`).
**Dependencies:** `app.database.supabase_client.supabase`.
**Error handling:** none inside the service — errors propagate to the calling route's `try/except`.

## `question_service.py`
**Responsibilities:** All screening-question CRUD and AI-operation application.
**Methods:**
- `save_questions(job_id, questions)` — bulk insert, assigning `question_order` 1..N and a client-generated `uuid.uuid4()` per row.
- `get_questions(job_id)` — ordered by `question_order`.
- `update_question(question_id, question)` — updates text only (not type).
- `delete_question(question_id)`
- `add_question(job_id, question, question_type="technical")` — computes the next `question_order` by reading the current max.
- `reorder_questions(job_id, question_ids)` — updates `question_order` sequentially for each id in the given order (one Supabase call per question — not batched).
- `apply_operations(job_id, operations)` — applies a list of `add`/`update`/`delete` `QuestionOperation`s by looking each target up via `(job_id, question_order)`, then calls `normalize_question_order`.
- `normalize_question_order(job_id)` — re-fetches all questions in order and rewrites `question_order` 1..N (again, one Supabase call per row).
**Data returned:** raw Supabase response objects (`save_questions`, CRUD ops) or plain lists (`get_questions`, `apply_operations`).
**Error handling:** none internal — no try/except in this module; failures propagate to the caller.
**Performance note:** `reorder_questions` and `normalize_question_order` both do O(n) sequential network calls rather than a single batched update — fine at Phase 1 volumes (a handful of questions per job), worth revisiting if question counts grow.

## `hr_job_service.py`
**Responsibilities:** Jobs-list business logic for the dashboard (filtering, search, pagination, candidate counts).
**Methods:**
- `list_jobs(company, status, search, page, page_size)` — builds a Supabase query with `.eq()` filters and an `.or_()` `ilike` search across `title`/`company_name`/`location`; paginates via `.range()`; attaches `candidate_count` per job via a single batched `_get_candidate_counts` call (avoids N+1 queries).
- `_get_candidate_counts(job_ids)` — internal helper, one query for all requested job ids.
**Guards:** `page < 1` and `page_size < 1` are corrected to defaults rather than erroring.
**Error handling:** none internal.

## `dashboard_service.py`
**Responsibilities:** Aggregate the dashboard home payload.
**Methods:**
- `get_dashboard_data()` — combines `_count_jobs()` (×4, total + per status), `_count_candidates()`, `_get_recent_jobs(limit=5)`, `_get_recent_candidates(limit=5)`.
- `_count_jobs(status=None)`, `_count_candidates()`, `_get_recent_jobs(limit)`, `_get_recent_candidates(limit)` — internal helpers, each a single Supabase query using `count="exact"` where only a count is needed.
**Notes:** `_get_recent_candidates` flattens the embedded `jobs` relationship the same way `candidate_service.py` does, but duplicates that flattening logic rather than reusing it — a small DRY violation between the two services.

## `candidate_service.py`
**Responsibilities:** Read-only candidate list for the HR dashboard, joined across three tables.
**Methods:**
- `list_candidates()` — single Supabase query with embedded relations (`jobs(title, company_name)`, `candidate_profiles(skills)`, `candidate_resumes(file_name, storage_path, uploaded_at)`), then flattens via `_flatten_candidate`.
- `_flatten_candidate(row)` — handles Supabase's dict-vs-list ambiguity for the one-to-one `candidate_profiles` relation, and selects the most recently uploaded resume when multiple exist.
**Data returned:** a flat dict per candidate, always including `ats_score: None` (explicitly commented as not yet in the schema).
**Error handling:** none internal.

## `company_service.py`
**Responsibilities:** Distinct company names for the company filter.
**Methods:** `get_companies()` — fetches all `company_name` values and dedupes/sorts in Python (no `DISTINCT` support noted in the Supabase client used).
**Notes:** code comment flags this as fine "at Phase 1 scale" and suggests an RPC/view if it grows.

## `analytics_service.py`
**Responsibilities:** Build the analytics payload.
**Methods:**
- `get_analytics()` — combines `_job_totals()` with company/month breakdowns computed in Python from a single `jobs` query (`company_name, status, created_at`).
- `_job_totals()` — counts per status + total candidates.
**Business logic:** month grouping uses the first 7 characters of the ISO `created_at` string (`YYYY-MM`) rather than parsing a date object — works only if `created_at` is a well-formed ISO timestamp.

## `workable_service.py`
**Status:** empty file, no code. Present as a placeholder only (likely intended for a future integration with the Workable ATS, inferred purely from the filename — nothing in the code confirms this).

## Cross-Cutting Notes
- Two routes (`hr_chat.py`, `screening.py`) bypass the service layer and query `supabase` directly for single-job lookups instead of adding a `get_job(job_id)` method to a service — see [05_Backend_Architecture.md](05_Backend_Architecture.md).
- No service in this module writes to `candidates`, `candidate_profiles`, or `candidate_resumes` — all three are read-only from the HR module's side, consistent with those being owned by the (undocumented, out-of-scope) Candidate module.

## Future Improvements
- Add a `job_service.get_job(job_id)` method and use it everywhere a single job is fetched by id, instead of duplicating the same inline Supabase call in three places.
- Batch `reorder_questions`/`normalize_question_order` into a single upsert call if Supabase/postgREST batch semantics allow it.
