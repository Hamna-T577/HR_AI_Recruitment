# 08 — LangGraph Workflow

## Purpose
Fully document the LangGraph state machine (`app/graph/`) that powers the multi-turn job-creation chat — every node, the state shape, transitions, and decision logic.

## State Shape (`app/graph/state.py`)

```python
class JDState(TypedDict, total=False):
    current_message: str
    title: str
    company_name: str
    location: str
    salary_range: str
    experience_years: str
    employment_type: str
    required_skills: list
    missing_fields: list
    generated_jd: str
    reply: str
    research_data: dict
    research_summary: str
    suggested_skills: list
    suggested_salary: str
    jd_summary: str
    jd_responsibilities: str
    jd_requirements: str
    jd_benefits: str
    jd_generated: bool
```
All keys are optional (`total=False`); nodes use `.get(...)` defensively throughout.

**Important:** `chat_service.get_empty_draft()` (the actual per-chat persisted dict) must contain the same keys as this state for values to round-trip correctly, since `hr_chat.chat()` only copies back keys that already exist in the draft. `job_saved` and `job_id` exist in the draft but **not** in `JDState` — they are added/managed outside the graph, in the route layer.

## Graph Wiring (`app/graph/workflow.py`)

```mermaid
flowchart TD
    Start([Entry]) --> EntryRouter{entry_router:<br/>jd_generated?}
    EntryRouter -->|False| collect_info
    EntryRouter -->|True| modify_jd

    collect_info --> search_job_data
    search_job_data --> check_missing_fields
    check_missing_fields --> Router{router:<br/>missing_fields?}
    Router -->|non-empty| End1([END — ask for more info])
    Router -->|empty| generate_jd
    generate_jd --> End2([END])

    modify_jd --> End3([END])
```

### Entry Router — `entry_router(state)`
```python
if state.get("jd_generated"):
    return "modify_jd"
return "collect_info"
```
**Decision logic:** if a JD has already been generated for this chat, any new message is treated as an edit instruction, not new job info.

### Exit Router — `router(state)`
```python
if state.get("missing_fields"):
    return END
return "generate_jd"
```
**Decision logic:** if required fields are still missing after research, stop and ask the HR user for them instead of generating a JD.

## Node-by-Node Detail

### `collect_info(state)`
**Purpose:** Extract structured job fields from the HR's latest free-text message.
**Input state:** `current_message` (required)
**Output state:** any of `title`, `company_name`, `location`, `salary_range`, `experience_years`, `employment_type`, `required_skills` — only fields the LLM actually extracted are set.
**LLM calls:** one call via `agents.job_extraction.extract_job_info(message)` (structured output, `JobExtraction` schema).
**Business logic:** if a `title` was already set in a prior turn, a newly extracted `title` is *not* overwritten (`if field == "title" and state.get("title"): continue`) — every other field is overwritten whenever a new non-empty value is extracted.
**Logging:** logs the raw user message and every non-empty extracted field.
**Error handling:** none explicit — an exception here propagates up to the route's generic 500 handler.

### `search_job_data(state)`
**Purpose:** Enrich the state with market research (skills, salary) for the job title, once.
**Input state:** `title`, and (guard) `research_data` — if `research_data` is already set, the node is a no-op and returns immediately (research only runs once per chat).
**Output state:** `research_data` (raw Tavily payload), `research_summary` (LLM's formatted text), and, if parsing succeeds, `suggested_skills` (list) and `suggested_salary` (string).
**LLM calls:** one call to Groq, with a prompt asking for skills/salary/responsibilities/requirements in a fixed `SKILLS:` / `SALARY:` / `RESPONSIBILITIES:` / `REQUIREMENTS:` text block, parsed with string splitting (not structured output).
**Business logic:** if `title` is not yet known, the node is also a no-op (nothing to research).
**Error handling:** the string-splitting parse step is wrapped in `try/except`, printing the error and leaving `suggested_skills`/`suggested_salary` unset on failure — the node does not raise.

### `check_missing_fields(state)`
**Purpose:** Decide whether enough information exists to generate a JD, and if not, craft a reply asking for the rest.
**Input state:** `salary_range`, `required_skills`, `suggested_salary`, `suggested_skills`, and the three `REQUIRED_FIELDS` (`company_name`, `experience_years`, `employment_type`).
**Output state:** `missing_fields` (list); `salary_range`/`required_skills` backfilled from suggestions if still empty; `reply` set to a formatted "I still need..." message **only if fields are missing**.
**Business logic:** `REQUIRED_FIELDS = ["company_name", "experience_years", "employment_type"]` — note that `title` and `location` are **not** hard requirements to proceed to JD generation, even though they appear in the "still need" message list if missing.
**Decision making:** empty string, `None`, or empty list all count as "missing" for a field.

### `generate_jd(state)`
**Purpose:** Produce the four JD sections and mark the JD as generated.
**Input state:** `title`, `company_name`, `location`, `experience_years`, `employment_type`, `required_skills`, `research_summary`.
**Output state:** `jd_summary`, `jd_responsibilities`, `jd_requirements`, `jd_benefits`, `generated_jd` (the assembled markdown), `reply` (the JD + a "would you like to modify?" prompt with examples), `jd_generated = True`.
**LLM calls:** one structured-output call (`llm.with_structured_output(JDOutput)`), returning a `JDOutput` Pydantic object (`summary`, `responsibilities`, `requirements`, `benefits`).
**Error handling:** none explicit; a malformed structured-output response would raise and propagate to the route's 500 handler.

### `modify_jd(state)`
**Purpose:** Apply a conversational edit to an already-generated JD, only reached when `jd_generated` is already `True`.
**Input state:** `generated_jd`, all current field values, `current_message` (the HR's edit instruction).
**Output state:** any of the field values (only if the LLM marked them changed, i.e., not `"UNCHANGED"`), `generated_jd` (rewritten), `reply`.
**LLM calls:** one call, asking the LLM to (a) identify the requested change, (b) return an `UPDATED_FIELDS:` block per field (value or literal `UNCHANGED`), then (c) a `JOB_DESCRIPTION:` block with the full revised JD.
**Business logic:** `required_skills`, if changed, is parsed from a comma-separated string back into a list; other changed fields are written directly if the key already exists in `state`.
**Error handling:** the parsing step is wrapped in `try/except`; on failure, the entire raw LLM response is used as `generated_jd` (a lossy fallback, not a raised error).

## Execution Flow Example

1. Turn 1 — HR: *"Create a job for AI Engineer at Bangalore"* → `entry_router` → `collect_info` (extracts `title`, `location`) → `search_job_data` (title known → researches) → `check_missing_fields` (missing `company_name`, `experience_years`, `employment_type`) → `router` → `END` with a "still need" reply.
2. Turn 2 — HR: *"Acme Corp, 3 years, full time"* → `collect_info` merges these in → `search_job_data` no-ops (research already cached) → `check_missing_fields` finds nothing missing → `router` → `generate_jd` → full JD returned, `jd_generated = True`.
3. Turn 3 — HR: *"Add AWS as a required skill"* → `entry_router` sees `jd_generated = True` → routes straight to `modify_jd` → returns the updated JD.

## Dependencies
`langgraph.graph.StateGraph`, `langgraph.graph.END`, `app.services.llm_service.llm`, `app.agents.job_extraction`, `app.agents.research_agent`, `app.schemas.jd_schema.JDOutput`.

## Important Notes
- The graph has **no persistence/checkpointing of its own** (no `MemorySaver` or checkpointer configured) — every invocation is stateless; continuity across turns comes entirely from the caller (`hr_chat.py`) reconstructing the state from `data/chats.json` before each `graph.invoke()`.
- There is no cycle/loop in the graph — every path terminates at `END` within a single invocation; multi-turn behavior is simulated by re-invoking the graph per HTTP request with accumulated state.

## Future Improvements
- Adopt LangGraph's built-in checkpointing instead of the app manually re-hydrating state each turn.
- Use structured output for `search_job_data`'s research summary instead of manual string splitting, to remove the silent-failure parsing path.
