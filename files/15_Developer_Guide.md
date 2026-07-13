# 15 — Developer Guide

## Purpose
Practical instructions for extending the HR module, based on the conventions the existing code already follows (imperfectly in places — noted below).

## How to Add a New AI Agent

1. Create a new file in `app/agents/`.
2. Define a Pydantic schema for its structured output in `app/schemas/` if the output needs to be machine-parsed (follow `question_schema.py` as a template).
3. Build the prompt as an f-string, following the existing pattern of embedding all relevant context directly in the prompt body.
4. Get the structured LLM via `llm.with_structured_output(YourSchema)` from `app.services.llm_service`.
5. Wrap the call in the same logging pattern used elsewhere (`logger.info("="*80)` markers, start/end timing) — see [16_Logging_Guide.md](16_Logging_Guide.md).
6. Call the new agent either from a LangGraph node (if it's part of the job-creation conversation) or directly from a route (if it's a standalone action, like screening question generation).

## How to Add a New Route

1. Add the endpoint function to the relevant existing router file (`hr_chat.py`, `screening.py`, `job_routes.py`, `hr_routes.py`) or create a new router file if it's a new feature area.
2. If it's a new file, register it in `main.py` with `app.include_router(...)`, choosing a `prefix` consistent with the `/hr` convention.
3. Put business logic in a service function, not inline in the route (existing violations of this in `hr_chat.py`/`screening.py` are documented in [05_Backend_Architecture.md](05_Backend_Architecture.md) — don't add more).
4. Wrap the handler body in `try/except`, log with `logger.exception(...)`, and raise `HTTPException(status_code=..., detail=...)`.
5. **Reminder:** the frontend already expects `POST /hr/questions` (add a custom question) to exist and it currently doesn't — this is a good first route to add, backed by the already-existing `question_service.add_question()`.

## How to Add a New Service

1. Create a file in `app/services/`.
2. Import the shared `supabase` client from `app.database.supabase_client`.
3. Keep functions small and single-purpose, mirroring `hr_job_service.py`'s pattern of a public function plus small private (`_`-prefixed) helpers.
4. If the new service returns aggregate counts, prefer Supabase's `count="exact"` option over fetching full rows, as done throughout `dashboard_service.py`.

## How to Add a New LangGraph Node

1. Add the node function to `app/graph/nodes.py`, taking and returning the `state` dict.
2. If it needs new state fields, add them to `JDState` in `app/graph/state.py` **and** to `get_empty_draft()` in `app/services/chat_service.py` — both must stay in sync, since `hr_chat.chat()` only writes back state keys that already exist in the persisted draft.
3. Wire it into `app/graph/workflow.py` with `builder.add_node(...)` and the appropriate `add_edge`/`add_conditional_edges`.
4. If the node needs a routing decision, write a small router function (see `router`/`entry_router` for the pattern) and pass it to `add_conditional_edges`.

## How to Add a New Dashboard API

1. Add a service function in the relevant `app/services/*.py` file (or a new one for a new domain).
2. Add a route in `app/routes/hr_routes.py` following the existing logging + try/except pattern.
3. Add a corresponding function to **both** frontend API layers if the dashboard pages need it (`src/api.js` for page components, `src/api/hr.ts` if it's needed by the chat/assistant experience) — see [06_Frontend_Architecture.md](06_Frontend_Architecture.md) for why there are two.

## How to Add a New Database Table

No migration tooling exists in this codebase. In practice:
1. Create the table directly in the Supabase dashboard/SQL editor.
2. Add a service module (or function) that queries it via the shared `supabase` client — follow `company_service.py` for the simplest possible example.
3. Document the new table's columns and relationships in [07_Database_Design.md](07_Database_Design.md).

## Coding Standards Observed

- Route handlers: verbose, structured logging with `"=" * 80` separators around each request.
- Services: plain functions (mostly), or a class of `@staticmethod`s when there's meaningful shared internal state to reason about (`ChatService`).
- Agents: module-level `structured_llm = llm.with_structured_output(Schema)` built once at import time, reused across calls.
- Error handling: `logger.exception(...)` then re-raise, either as the original exception or as a wrapped `HTTPException`.

## Folder Rules

- New AI capability → `app/agents/`
- New LLM-output contract → `app/schemas/`
- New business logic / DB access → `app/services/`
- New HTTP surface → `app/routes/`
- Anything touching the multi-turn JD conversation specifically → `app/graph/`

## Naming Conventions

- Route files: `<domain>_routes.py` or `<domain>.py` (inconsistent in the current code — `hr_routes.py` vs `job_routes.py` vs `screening.py`; pick one style going forward, e.g. always `<domain>_routes.py`).
- Service files: `<domain>_service.py`.
- Agent files: `<capability>_agent.py`.

## Known Traps for New Contributors

- Editing `JDState` without updating `get_empty_draft()` (or vice versa) will silently break state persistence for the new field — no error will be raised.
- The two frontend API layers (`api.js`, `api/hr.ts`) are not in sync by design intent, only by coincidence — check both when changing a shared endpoint's contract.
- `backend/backend/frontend/` is a superseded, do-not-edit directory — make changes in `hr-platform-merged/merged/` instead.
