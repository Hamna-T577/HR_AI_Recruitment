# 02 — System Architecture

## Purpose

Describe how the HR module's pieces — frontend, FastAPI backend, LangGraph workflow, AI agents, Groq, Tavily, and Supabase — fit together, and how data moves between them.

## Components

### Frontend
Two working UIs hit the same backend:
1. **`hr-platform-merged`** (current, complete) — React + Vite dashboard with routes for AI Assistant (chat), Dashboard, Jobs, Job Details, Candidates, Analytics.
2. **`streamlit_app.py`** — a self-contained Streamlit app implementing the chat + screening-question UI directly against `http://127.0.0.1:8000/hr`.

There is also an older, partial React app (`backend/backend/frontend/`) containing only the chat/copilot experience (`HomePage.tsx`) without the dashboard pages — its components were carried into `hr-platform-merged` verbatim (identical file contents), which is how the merged app assembled its final chat UI. It is not a separately running system.

### Backend (FastAPI)
Single FastAPI app (`main.py`) exposing four routers, all mounted under `/hr`:
- `hr_chat.router` — chat + job-save endpoints
- `screening.router` — screening question CRUD + AI editing (mounted at `/hr/questions/...`)
- `job_routes.router` — job publishing
- `hr_routes.router` — dashboard, jobs list, companies, candidates, analytics

### LangGraph Workflow
A compiled `StateGraph` (`app/graph/workflow.py`) drives the multi-turn job-creation conversation. See [08_LangGraph_Workflow.md](08_LangGraph_Workflow.md).

### AI Agents
Stateless functions wrapping LLM calls for a single purpose each: job-field extraction, market research, JD generation (inline in the graph node), screening question generation, screening question editing. See [09_AI_Agents.md](09_AI_Agents.md).

### Groq
`ChatGroq(model="llama-3.3-70b-versatile")` is the single LLM client (`app/services/llm_service.py`), reused by every agent and graph node that needs an LLM call.

### Tavily
`TavilyClient` (`app/agents/research_agent.py`) performs a live web search for market data on a job title (skills, responsibilities, salary in India).

### Supabase
PostgreSQL-backed data store accessed via the `supabase-py` client (`app/database/supabase_client.py`). Used for `jobs`, `candidates`, `candidate_profiles`, `candidate_resumes`, and `screening_questions`. **Not** used for chat/session state — that is a local JSON file.

### REST APIs
All backend communication is plain JSON over HTTP; no websockets. See [10_API_Documentation.md](10_API_Documentation.md).

## Architecture Diagram

```mermaid
flowchart TB
    subgraph Frontend
        A[React Dashboard<br/>hr-platform-merged] 
        B[Streamlit App<br/>streamlit_app.py]
    end

    subgraph Backend["FastAPI Backend (main.py)"]
        R1[hr_chat router<br/>/hr/chat, /hr/save-job, /hr/new-chat, /hr/chats]
        R2[screening router<br/>/hr/questions/...]
        R3[job_routes router<br/>/hr/jobs/id/publish]
        R4[hr_routes router<br/>/hr/dashboard, /hr/jobs, /hr/companies, /hr/candidates, /hr/analytics]
    end

    subgraph AI["AI Layer"]
        G[LangGraph Workflow<br/>collect_info → search_job_data → check_missing_fields → generate_jd / modify_jd]
        AG1[Job Extraction Agent]
        AG2[Research Agent - Tavily]
        AG3[Screening Question Agent]
        AG4[Question Editor Agent]
        LLM[Groq LLM<br/>llama-3.3-70b-versatile]
    end

    subgraph Data["Data Layer"]
        JSON[(data/chats.json<br/>chat/session state)]
        SB[(Supabase PostgreSQL<br/>jobs, candidates,<br/>candidate_profiles,<br/>candidate_resumes,<br/>screening_questions)]
    end

    A -->|axios / REST| R1
    A --> R2
    A --> R3
    A --> R4
    B -->|requests / REST| R1
    B --> R2
    B --> R3

    R1 --> G
    R1 --> JSON
    R1 --> SB
    R2 --> AG3
    R2 --> AG4
    R2 --> SB
    R3 --> SB
    R4 --> SB

    G --> AG1
    G --> AG2
    G --> LLM
    AG1 --> LLM
    AG3 --> LLM
    AG4 --> LLM
    AG2 -->|Tavily search| Tavily[(Tavily Search API)]
```

## Data Flow (summary)

1. Frontend sends a chat message → `hr_chat` router loads the chat's draft state from `data/chats.json` → invokes the LangGraph `graph.invoke(state)`.
2. LangGraph nodes call the Job Extraction Agent and Research Agent (Tavily + Groq), mutate the shared state dict, and produce a `reply`.
3. The router merges the returned state back into the draft, appends both messages, and re-writes `data/chats.json`.
4. On "Submit Job," the router writes the finished JD into Supabase's `jobs` table, then immediately calls the Screening Question Agent and writes rows into `screening_questions`.
5. Dashboard/Jobs/Candidates/Analytics routes read directly from Supabase — they do not touch LangGraph or `chats.json`.

## Notes

- CORS is fully open (`allow_origins=["*"]`) — acceptable for local development, not for production.
- There is no auth/session validation on the backend; the frontend's `hr_token` (see [06_Frontend_Architecture.md](06_Frontend_Architecture.md)) is a mock value only, not verified server-side.

## Future Improvements

- Move chat/session persistence into Supabase to match the original architecture plan and support multi-device HR session continuity.
- Add real authentication (JWT) enforced on the backend, not just stored client-side.
