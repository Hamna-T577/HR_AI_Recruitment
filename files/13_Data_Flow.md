# 13 — Data Flow

## Purpose
Show the complete data flow through the HR module, from chat message to published job to dashboard visibility.

## End-to-End Flow

```mermaid
flowchart TD
    A[HR opens AI Assistant] --> B[New chat OR resume last chat<br/>via localStorage hr_last_chat_id]
    B --> C[HR sends message]
    C --> D[POST /hr/chat]
    D --> E[Load draft from data/chats.json]
    E --> F[LangGraph: collect_info]
    F --> G[LangGraph: search_job_data<br/>Tavily + Groq]
    G --> H[LangGraph: check_missing_fields]
    H -->|fields missing| I[Reply: ask for more info]
    I --> C
    H -->|all present| J[LangGraph: generate_jd<br/>Groq structured output]
    J --> K[Reply: full JD + modify prompt]
    K --> L{HR wants changes?}
    L -->|yes| M[LangGraph: modify_jd]
    M --> K
    L -->|no, clicks Submit| N[POST /hr/save-job]
    N --> O[Insert into Supabase jobs<br/>status = draft]
    O --> P[Screening Question Agent<br/>Groq structured output]
    P --> Q[Insert into screening_questions]
    Q --> R[HR reviews/edits questions<br/>manually or via AI Copilot]
    R --> S[POST /hr/jobs/id/publish]
    S --> T[Update jobs:<br/>status=published, apply_link_token, published_at]
    T --> U[HR dashboard/jobs/candidates/analytics<br/>read directly from Supabase]
```

## Data Stores Touched, In Order

1. **`data/chats.json`** — every chat turn (read + write).
2. **Groq LLM** — extraction, research summary, JD generation, JD modification, screening question generation, screening question editing (no persistence; stateless API calls).
3. **Tavily** — one search per chat, cached in that chat's `research_data` field only (not shared across chats).
4. **Supabase `jobs`** — one insert (save-job), one update (publish).
5. **Supabase `screening_questions`** — bulk insert (save-job or manual regenerate), then individual updates/deletes/inserts as HR edits.
6. **Supabase `candidates` / `candidate_profiles` / `candidate_resumes`** — read-only, populated by the (out-of-scope) Candidate module, surfaced via `GET /hr/candidates` and dashboard/analytics aggregates.

## What Does NOT Flow Through Supabase

Contrary to the original Week 1 architecture plan, conversation state (`chat_sessions`/`chat_messages` in the plan) never reaches Supabase in this implementation — it lives only in the backend process's local filesystem (`data/chats.json`). This means:
- Chat history is **not** visible to any other backend instance if the app is horizontally scaled.
- Chat history is **not** currently linked to a real database `chat_id` foreign key relationship — `jobs.chat_id` is just a string copied from the JSON file's key, with no referential integrity enforced by Postgres.

## Candidate-Side Data (context only, not documented in depth)

The HR module *reads* candidate data that the Candidate module presumably writes (resume uploads, structured field extraction, screening answers). No code in the uploaded archives performs that writing — it is out of scope per the user's instructions to exclude the Candidate module.

## Dependencies Summary

| Flow stage | External dependency | Failure impact |
|---|---|---|
| Chat turn | Groq | Chat turn fails with 500 |
| Research | Tavily + Groq | `search_job_data` silently skips suggestions on parse failure; a hard Tavily API error propagates as 500 |
| Save job | Supabase | Job not saved; JD is lost from Supabase (still in `chats.json` draft) |
| Generate screening questions | Groq | Job is saved with no questions; no automatic retry |
| Publish | Supabase | Job stays in draft; no apply link generated |
| Dashboard/Jobs/Candidates/Analytics | Supabase | Page fails to load data |

## Future Improvements
- Persist chat state in Supabase so it survives backend restarts/scaling and can be queried relationally.
- Add a retry or backfill job for screening-question generation if it fails after a successful job save.
