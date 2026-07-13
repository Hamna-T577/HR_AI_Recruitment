# 04 — Folder Structure

## Purpose
Explain every folder in the two uploaded archives, why it exists, and how it communicates with the rest of the system.

## Archive: `backend.zip`

```
backend/backend/
├── app/
│   ├── agents/
│   ├── core/
│   ├── database/
│   ├── graph/
│   ├── routes/
│   ├── schemas/
│   └── services/
├── data/
│   └── chats.json
├── frontend/            (superseded — see note below)
├── logs/
│   └── app.log
├── main.py
├── streamlit_app.py
└── test_db.py
```

### `app/agents/`
**Purpose:** Each file wraps exactly one LLM- (or LLM+search-) backed capability behind a plain Python function.
**Files:** `job_extraction.py`, `research_agent.py`, `screening_question_agent.py`, `question_editor_agent.py`
**Dependencies:** `app/services/llm_service.py` (Groq client), `app/schemas/*` (structured output), `app/core/logger.py`
**Outputs:** Pydantic model instances or plain lists of Pydantic models, consumed by `graph/nodes.py` and `routes/*`
**Communicates with:** LangGraph nodes (`job_extraction`, `research_agent`) and route handlers (`screening_question_agent`, `question_editor_agent`) call these directly.

### `app/core/`
**Purpose:** Cross-cutting utilities.
**Files:** `logger.py` — configures a single named logger (`"HR-AI"`) writing to both console and `logs/app.log`.
**Dependencies:** none (stdlib `logging` only)
**Outputs:** the `logger` object imported everywhere else.

### `app/database/`
**Purpose:** Single shared Supabase client construction.
**Files:** `supabase_client.py` — reads `SUPABASE_URL` / `SUPABASE_KEY` from environment (`.env`), builds and exports `supabase`.
**Dependencies:** `supabase-py`, `python-dotenv`
**Outputs:** the `supabase` client object, imported by every service that touches the database and by `routes/hr_chat.py` and `routes/screening.py` directly.

### `app/graph/`
**Purpose:** The LangGraph state machine that drives the multi-turn job-creation chat.
**Files:** `state.py` (the `JDState` TypedDict), `nodes.py` (five node functions), `workflow.py` (graph wiring/compilation)
**Dependencies:** `app/services/llm_service.py`, `app/agents/job_extraction.py`, `app/agents/research_agent.py`, `app/schemas/jd_schema.py`
**Outputs:** the compiled `graph` object, imported by `routes/hr_chat.py`.
Full detail: [08_LangGraph_Workflow.md](08_LangGraph_Workflow.md).

### `app/routes/`
**Purpose:** FastAPI route handlers — the HTTP boundary. Each file is a distinct `APIRouter`.
**Files:** `hr_chat.py`, `hr_routes.py`, `job_routes.py`, `screening.py`
**Dependencies:** `app/services/*`, `app/agents/*`, `app/graph/workflow.py`, `app/database/supabase_client.py`
**Outputs:** JSON HTTP responses. Mounted onto the FastAPI `app` in `main.py`.
Full detail: [12_Routes.md](12_Routes.md).

### `app/schemas/`
**Purpose:** Pydantic models used as **structured LLM output contracts**, not general request/response validation (those are defined inline in route files as local `BaseModel`s).
**Files:** `jd_schema.py` (`JDOutput`), `job_extraction.py` (`JobExtraction`), `question_schema.py` (`ScreeningQuestion`, `ScreeningQuestionList`), `question_edit_schema.py` (`QuestionOperation`, `QuestionEditResponse`)
**Dependencies:** `pydantic`
**Outputs:** typed objects returned by `llm.with_structured_output(Schema).invoke(prompt)`.

### `app/services/`
**Purpose:** Business logic + data access, called by routes. This is the only layer that talks to Supabase directly (aside from two routes that also import `supabase` directly — see [11_Services.md](11_Services.md) notes).
**Files:** `analytics_service.py`, `candidate_service.py`, `chat_service.py`, `company_service.py`, `dashboard_service.py`, `hr_job_service.py`, `job_service.py`, `llm_service.py`, `question_service.py`, `workable_service.py` (empty file — no code)
**Dependencies:** `app/database/supabase_client.py`, `langchain_groq`
Full detail: [11_Services.md](11_Services.md).

### `data/`
**Purpose:** Local persistence for chat/session state (`chats.json`), read/written by `ChatService`. This is a JSON file used as a lightweight database substitute — **not** Supabase.
**Notes:** Not safe for concurrent multi-process writes (no locking); acceptable at Phase 1 single-recruiter scale only.

### `logs/`
**Purpose:** Destination for `app.log`, created by `core/logger.py`. Rotates never (plain `FileHandler`, append-only).

### `frontend/` (inside `backend.zip`)
**Purpose:** An earlier, partial React app implementing only the AI chat/copilot experience (no dashboard routes). Its component files are **byte-for-byte identical** to the corresponding files inside `hr-platform-merged/merged/src/components/...`, meaning this was the source that got merged into the current dashboard app. It also contains three orphaned Python files (`nodes.py`, `state.py`, `recruitment_graph.py`) referencing classes (`RecruitmentState`, `JDAgent`, `ResumeAgent`, `ATSAgent`) that do **not** exist anywhere else in the codebase — these are leftover/unused prototype files, not part of the running system.
**Recommendation:** Treat `backend/backend/frontend/` as superseded by `hr-platform-merged/merged/`; do not develop against it.

### Root-level files
- `main.py` — FastAPI app instance + router registration (see [05_Backend_Architecture.md](05_Backend_Architecture.md))
- `streamlit_app.py` — a fully separate, self-contained frontend (1099 lines) that talks to the same `/hr` API. Functions as an alternate/legacy UI.
- `test_db.py` — a manual smoke-test script (`SELECT * FROM users`), not part of the app runtime, not a test suite (no pytest/unittest usage).

## Archive: `hr-platform-merged__1_.zip`

```
merged/
├── index.html
├── package.json
└── src/
    ├── App.jsx                  — Router + layout (current entry point)
    ├── api.js                   — plain-axios API calls used by the dashboard pages
    ├── api/                     — typed API layer used by the chat/AI-assistant experience
    ├── components/              — dashboard widgets + chat/copilot/publish components
    ├── context/AppContext.tsx   — chat-page global state (reducer)
    ├── hooks/                   — chat-page business logic (useConversations, useQuestions, usePublish, useCopilot)
    ├── pages/                   — one file per route
    ├── styles.css / styles/globals.css
    ├── types/index.ts           — TypeScript contracts mirroring backend payloads
    └── utils/                   — aiOperations.ts (copilot response formatting), cn.ts (classnames helper)
```

### `src/pages/`
**Purpose:** One component per route, each owning its own data fetching via `src/api.js`.
**Files:** `Login.jsx`, `Dashboard.jsx`, `Jobs.jsx`, `JobDetails.jsx`, `Candidates.jsx`, `Analytics.jsx`, `AIAssistant.jsx`
**Notes:** `Login.jsx` and `components/PrivateRoute.jsx` exist but are **not wired into `App.jsx`'s routes** — there is no `/login` route and no route is wrapped in `PrivateRoute`. Authentication is effectively inert in the current app; see [17_Troubleshooting.md](17_Troubleshooting.md).

### `src/components/`
Split into two families:
- **Dashboard widgets** (flat files: `Sidebar.jsx`, `TopNavbar.jsx`, `StatCard.jsx`, `FilterBar.jsx`, `Pagination.jsx`, `JobRow.jsx`, `CandidateRow.jsx`, `LoadingSkeleton.jsx`, `PrivateRoute.jsx`) — used by the dashboard pages.
- **Chat/AI-assistant components** (subfolders `chat/`, `common/`, `copilot/`, `publish/`, `questions/`, `sidebar/`, `ui/`) — used only by `AIAssistant.jsx`, and driven by `AppContext` + the `hooks/` layer rather than local `useState`.

### `src/hooks/`
**Purpose:** All chat-page business logic (API calls + state dispatch), keeping components declarative.
**Files:** `useConversations.ts`, `useQuestions.ts`, `usePublish.ts`, `useCopilot.ts`, `useAutoScroll.ts`

### `src/api/` vs `src/api.js`
Two independent API layers exist side by side:
- `src/api.js` (plain JS, axios) — used by `Dashboard.jsx`, `Jobs.jsx`, `JobDetails.jsx`, `Candidates.jsx`, `Analytics.jsx`.
- `src/api/client.ts` + `src/api/hr.ts` (typed) — used by the chat/AI-assistant hooks.
Both point at the same base URL (`http://127.0.0.1:8000/hr`) and the same endpoints; they are not connected to each other and were not unified during the merge.

## Best Practices Observed / Recommended
- Keep route handlers thin; business logic belongs in `services/`. (Mostly followed, with the exceptions noted in [11_Services.md](11_Services.md).)
- One agent = one responsibility, one prompt (followed consistently).
- Consolidate the two frontend API layers (`api.js` and `api/hr.ts`) into one before adding new endpoints, to avoid drift.
