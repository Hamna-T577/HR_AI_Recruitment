# 03 — Project Workflow

## Purpose

Walk through the full HR journey exactly as the code implements it, end to end.

## Step-by-step Workflow

### 1. HR opens the AI Assistant page
`AIAssistant.jsx` mounts `AppProvider` + `AssistantBody`. `useConversations()` checks `localStorage["hr_last_chat_id"]`:
- If present, it calls `GET /hr/chat/{chat_id}` to resume that conversation.
- If absent (or the resume fails), it calls `POST /hr/new-chat` to create a fresh chat with an empty draft.

### 2. HR sends a message
`ChatInput` → `useConversations.sendMessage(message)` → `POST /hr/chat` with `{chat_id, message}`.

Backend (`hr_chat.chat`):
- Loads (or creates) the chat's draft from `data/chats.json` via `ChatService`.
- Builds a LangGraph state: `{...draft, current_message: message, reply: "", missing_fields: []}`.
- Calls `graph.invoke(state)`.

### 3. LangGraph decides the path
`entry_router` checks `state["jd_generated"]`:
- **False** (first time / still collecting info) → `collect_info` → `search_job_data` → `check_missing_fields` → conditionally `generate_jd` or end (asking for more info).
- **True** (JD already generated, HR is now asking for a change) → `modify_jd` directly.

Full node-by-node behavior is in [08_LangGraph_Workflow.md](08_LangGraph_Workflow.md).

### 4. Reply returned to HR
The router merges the graph's resulting fields back into the draft (only for keys already present in the draft schema), appends the user + assistant messages to the chat history, saves the draft, and returns `{reply, draft, jd_generated, chat_id, title}`.

The frontend shows `SubmitJobBar` once `jd_generated` is true.

### 5. HR edits the JD conversationally (optional)
Any further message while `jd_generated` is true routes to `modify_jd`, which asks the LLM to apply only the requested change and returns both an updated field summary and the full revised JD text.

### 6. HR clicks "Submit Job"
`POST /hr/save-job` with `{chat_id}`. Backend (`hr_chat.save_job_endpoint`):
- Validates `draft.jd_generated` and `draft.title` are present.
- Normalizes `employment_type` (e.g., "full time" → `full_time`) and parses `experience_years` into an integer (`"fresher"` → 0; otherwise digits are extracted from the string).
- Inserts a row into Supabase `jobs` with `status: "draft"`.
- Immediately fetches that row back, calls the Screening Question Agent with it, and saves the returned questions into `screening_questions`.
- Marks the chat's draft as `job_saved = True`, stores `job_id`.
- Returns `{success, job_id, chat_id, job_data, questions}`.

The frontend renders `QuestionList`, `AICopilot`, and a `PublishCard` once this response comes back.

### 7. HR reviews/edits screening questions
Directly (`PUT /hr/questions/{id}`, `DELETE /hr/questions/{id}`, `POST /hr/questions` to add) or via natural language through the AI copilot (`POST /hr/questions/assistant`), which asks the LLM for a list of add/update/delete operations and applies them transactionally in `apply_operations`, then renumbers question order.

### 8. HR publishes the job
`POST /hr/jobs/{job_id}/publish` (no body). Backend generates a UUID token, sets `status = "published"`, `apply_link_token = token`, `published_at = now()`, and returns a hardcoded apply link (`https://country-flavorful-hesitant.ngrok-free.dev/apply/{token}`).

**Note:** `JobDetails.jsx`'s "Copy Apply Link" button independently builds its own link from `job.apply_link_token` using `http://127.0.0.1:8501/apply/{token}` instead of using the link the publish API returned — these two URLs will not match. This is a real inconsistency in the current code, not an inferred detail.

### 9. HR monitors via the dashboard
- **Dashboard** (`GET /hr/dashboard`): stat totals + 5 most recent jobs/candidates.
- **Jobs** (`GET /hr/jobs`): filterable/paginated list with a `candidate_count` per job.
- **Job Details** (`/jobs/:id`): the frontend has no single-job endpoint to call, so it fetches up to 100 jobs and finds the matching one client-side (see [17_Troubleshooting.md](17_Troubleshooting.md)).
- **Candidates** (`GET /hr/candidates`): read-only list joined with job title, skills, and latest resume — `ats_score` is always `null`.
- **Analytics** (`GET /hr/analytics`): totals, jobs-per-company, jobs-per-month, published/draft/closed breakdown.

## Mermaid Sequence Diagram

```mermaid
sequenceDiagram
    participant HR as HR (Browser)
    participant FE as React Frontend
    participant API as FastAPI Backend
    participant LG as LangGraph
    participant AG as AI Agents
    participant DB as Supabase

    HR->>FE: Type job description
    FE->>API: POST /hr/chat {chat_id, message}
    API->>LG: graph.invoke(state)
    LG->>AG: extract_job_info / research_job
    AG-->>LG: extracted fields / market data
    LG-->>API: updated state + reply
    API-->>FE: {reply, draft, jd_generated}
    FE-->>HR: Show JD / follow-up questions

    HR->>FE: Click Submit Job
    FE->>API: POST /hr/save-job {chat_id}
    API->>DB: insert into jobs (status=draft)
    API->>AG: generate_screening_questions(job)
    AG-->>API: 5-7 questions
    API->>DB: insert into screening_questions
    API-->>FE: {job_id, questions}

    HR->>FE: Click Publish
    FE->>API: POST /hr/jobs/{id}/publish
    API->>DB: update jobs (status=published, apply_link_token)
    API-->>FE: {apply_link}
```

## Dependencies

Chat step depends on Groq + Tavily availability; save-job depends on Supabase availability; publish depends on Supabase only.

## Important Notes

- There is no rollback: if screening question generation fails after the job insert succeeds, the job row remains saved as a dangling draft with no questions (the route re-raises as HTTP 500, but the insert is not undone).

## Future Improvements

- Wrap job-save + question-generation in a single transactional unit or add a retry/backfill mechanism.
- Fix the apply-link inconsistency between `job_service.publish_job` and `JobDetails.jsx`.
