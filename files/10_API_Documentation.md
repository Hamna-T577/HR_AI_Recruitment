# 10 — API Documentation

## Purpose
Document every HTTP endpoint exposed by the HR module's FastAPI backend, as actually defined in the route files.

All endpoints are mounted under the `/hr` prefix (see [05_Backend_Architecture.md](05_Backend_Architecture.md) for how each router arrives at that prefix).

---

## Chat & Job Creation (`app/routes/hr_chat.py`)

### `POST /hr/chat`
**Purpose:** Send one HR message into the active job-creation conversation; runs the LangGraph workflow.
**Request body:**
```json
{ "chat_id": "string", "message": "string" }
```
**Response:**
```json
{ "reply": "string", "draft": { "...JD fields..." }, "jd_generated": true, "chat_id": "string", "title": "string" }
```
**Business logic:** loads or creates the chat, invokes `graph.invoke(state)`, merges results into the persisted draft, appends both messages to history, auto-titles the chat from the first message if it has ≤2 messages so far.
**Services called:** `ChatService` (get/create chat, add message, update draft, auto-generate title), `graph.invoke`.
**Possible errors:** none explicitly raised in this handler — an unhandled exception inside the graph would surface as a framework-level 500.
**Status codes:** `200` on success.

### `POST /hr/save-job`
**Purpose:** Persist the finished JD to Supabase and auto-generate screening questions.
**Request body:** `{ "chat_id": "string" }`
**Response:**
```json
{ "success": true, "message": "Job saved successfully!", "job_id": "uuid", "chat_id": "string", "job_data": {...}, "questions": [...] }
```
**Business logic:** validates `jd_generated` and `title` are present; normalizes `employment_type`; parses `experience_years` to int; inserts into `jobs`; re-fetches the row; generates + saves screening questions; marks the chat's draft as saved.
**Services called:** `ChatService`, `services.job_service.save_job`, `agents.screening_question_agent.generate_screening_questions`, `services.question_service.save_questions`/`get_questions`.
**Possible errors:**
- `404` — chat not found
- `400` — no JD generated yet, or no title
- `500` — any exception during save/question-generation (message includes the underlying error string)

### `POST /hr/new-chat`
**Purpose:** Start a new, empty job-creation conversation.
**Request body:** none
**Response:** `{ "success": true, "chat_id": "uuid", "title": "New Job", "draft": {...empty draft...} }`
**Services called:** `ChatService.create_chat()`

### `GET /hr/chat/{chat_id}`
**Purpose:** Load an existing conversation (messages + draft).
**Response:** `{ "chat_id", "title", "messages": [...], "draft": {...}, "jd_generated": bool }`
**Possible errors:** `404` if the chat doesn't exist.

### `GET /hr/chats`
**Purpose:** List all conversations (sidebar).
**Response:** `{ "chats": [{ "chat_id", "title", "created_at", "updated_at", "jd_generated" }, ...] }`

### `DELETE /hr/chat/{chat_id}`
**Purpose:** Delete a conversation.
**Response:** `{ "success": true, "message": "Chat deleted successfully." }`
**Possible errors:** `404` if not found.

---

## Screening Questions (`app/routes/screening.py`, mounted at `/hr/questions`)

### `POST /hr/questions/generate/{job_id}`
**Purpose:** (Re)generate screening questions for an existing job directly (not via the save-job flow).
**Response:** `{ "message": "Questions generated", "questions": [...] }`
**Services/Agents called:** direct Supabase fetch of the job row, `agents.screening_question_agent.generate_screening_questions`, `services.question_service.save_questions`.
**Possible errors:** `404` if job not found (raised inline, not via a service).

### `GET /hr/questions/{job_id}`
**Purpose:** List all screening questions for a job, ordered by `question_order`.
**Response:** array of question objects (not wrapped in an object).

### `PUT /hr/questions/{question_id}`
**Purpose:** Edit a question's text.
**Request body:** `{ "question": "string" }`
**Response:** `{ "message": "Updated" }`

### `DELETE /hr/questions/{question_id}`
**Purpose:** Delete a question.
**Response:** `{ "message": "Deleted" }`
**Note:** this handler is defined twice, identically, in `screening.py` — the second definition has no functional effect (dead code), documented here as observed.

### `PATCH /hr/questions/reorder`
**Purpose:** Persist a new question order.
**Request body:** `{ "job_id": "string", "question_ids": ["id1", "id2", ...] }`
**Response:** `{ "message": "Reordered" }`

### `POST /hr/questions/assistant`
**Purpose:** Natural-language editing of screening questions ("AI HR Copilot").
**Request body:** `{ "job_id": "string", "prompt": "string" }`
**Response:** `{ "success": true, "operations": [...], "questions": [...] }`
**Business logic:** fetches the job + existing questions, calls `agents.question_editor_agent.edit_questions`, applies the returned operations via `services.question_service.apply_operations`.
**Possible errors:** `404` if job not found.

**Note:** There is no `POST /hr/questions` (add-a-question) route defined in `screening.py`, even though `services/question_service.add_question()` exists and the frontend's `api.js`/`api/hr.ts` both call `POST /questions` expecting to add a custom question. This means **the "add custom question" feature in the UI will fail against this backend** — see [17_Troubleshooting.md](17_Troubleshooting.md).

---

## Job Publishing (`app/routes/job_routes.py`)

### `POST /hr/jobs/{job_id}/publish`
**Purpose:** Publish a job and generate its apply-link token.
**Request body:** none
**Response:** `{ "success": true, "token": "uuid", "apply_link": "https://country-flavorful-hesitant.ngrok-free.dev/apply/{token}" }`
**Business logic:** unconditionally sets `status = "published"`, generates a new token, sets `published_at` — **no validation** that the job has a title/summary/at least one screening question before publishing (the Week 2 plan specified these checks; the code does not implement them).
**Possible errors:** `500` on any unexpected error (wrapped); HTTPExceptions are re-raised as-is.

---

## HR Dashboard (`app/routes/hr_routes.py`)

### `GET /hr/dashboard`
**Purpose:** Dashboard home stats + recent activity.
**Response:**
```json
{
  "total_jobs": 0, "published_jobs": 0, "draft_jobs": 0, "closed_jobs": 0,
  "total_candidates": 0,
  "recent_jobs": [...up to 5...],
  "recent_candidates": [...up to 5...]
}
```

### `GET /hr/jobs`
**Purpose:** Filterable, paginated job list.
**Query params:** `company`, `status`, `search`, `page` (default 1), `page_size` (default 10, max 100)
**Response:** `{ "jobs": [...each with candidate_count...], "total", "page", "page_size", "total_pages" }`
**Note:** there is no `GET /hr/jobs/{id}` single-job endpoint — the frontend works around this (see [17_Troubleshooting.md](17_Troubleshooting.md)).

### `GET /hr/companies`
**Purpose:** Distinct company names for the filter dropdown.
**Response:** `{ "companies": ["...", ...] }`

### `GET /hr/candidates`
**Purpose:** All candidates, joined with applied job, skills, and latest resume.
**Response:** `{ "candidates": [...] }` (each includes `ats_score: null`)

### `GET /hr/analytics`
**Purpose:** Aggregate analytics for charts.
**Response:** `{ "totals": {...}, "jobs_per_company": [...], "jobs_per_month": [...], "published_vs_draft": [...] }`

---

## Status Code Summary

| Code | Meaning in this API |
|---|---|
| 200 | Success |
| 400 | Validation failure (e.g., save-job called before JD generated) |
| 404 | Chat or job not found |
| 500 | Unhandled service/agent/database error |

## Dependencies
All endpoints ultimately depend on Supabase availability (except pure chat turns, which depend on Groq/Tavily and the local `data/chats.json` file).
