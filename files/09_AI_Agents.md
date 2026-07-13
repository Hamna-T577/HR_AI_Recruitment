# 09 — AI Agents

## Purpose
Document every standalone AI agent function in `app/agents/` — distinct from the LangGraph nodes in [08_LangGraph_Workflow.md](08_LangGraph_Workflow.md), though two of these agents (`job_extraction`, `research_agent`) are called *from* graph nodes, while the other two (`screening_question_agent`, `question_editor_agent`) are called directly from route handlers, not from the graph.

## 1. Job Extraction Agent (`agents/job_extraction.py`)

**Purpose:** Convert one free-text HR message into structured job fields.
**Called from:** `graph/nodes.collect_info`
**Prompt strategy:** A single fixed instruction — *"Extract Job information from the HR message... Return only extracted fields."* — with the raw message interpolated in. No few-shot examples, no chain-of-thought instruction.
**Input:** `message: str`
**Output:** `JobExtraction` (structured): `title`, `company_name`, `location`, `salary_range`, `experience_years`, `employment_type` (all `Optional[str]`), `required_skills` (`List[str]`, default `[]`).
**LLM used:** Groq `llama-3.3-70b-versatile`, via `llm.with_structured_output(JobExtraction)`.
**Business rules:** None beyond the schema — any field the LLM can't confidently extract is left `None`/empty.
**Example input:** `"Create a job for AI Engineer at our Bangalore office"`
**Example output (representative, not guaranteed):** `{title: "AI Engineer", location: "Bangalore", company_name: None, ...}`
**Failure cases:** malformed/ambiguous messages likely just yield mostly-empty fields rather than an exception, since every field is optional.

## 2. Research Agent (`agents/research_agent.py`)

**Purpose:** Pull live market data for a job title.
**Called from:** `graph/nodes.search_job_data`
**Strategy:** Not an LLM prompt — a Tavily search query: `"{title} job description, required skills, responsibilities, requirements, salary range in India"`, `search_depth="advanced"`, `max_results=5`.
**Input:** `title: str`
**Output:** raw Tavily response dict (`{"results": [...]}`), each result including `title`, `content`, etc.
**Dependencies:** `tavily-python`'s `TavilyClient`, `TAVILY_API_KEY` env var.
**Business rules:** always searches (no caching across different chats; caching within one chat is handled by the calling node, not this agent).
**Failure cases:** any Tavily API error is logged (`logger.exception`) and re-raised — the caller (`search_job_data`) does not catch it, so a Tavily outage will surface as an HTTP 500 to the HR user mid-conversation.

## 3. Screening Question Agent (`agents/screening_question_agent.py`)

**Purpose:** Generate 5–7 screening questions from a completed job description.
**Called from:** `routes/hr_chat.save_job_endpoint` (immediately after job save) and `routes/screening.generate` (manual regeneration endpoint).
**Prompt strategy:** Includes the job title, company, summary, responsibilities, requirements, and skills; explicitly requires a mix — at least 2 technical, 2 experience, 1 behavioral, 1 HR question — and instructs the LLM to write questions that "eliminate weak candidates" and keep them short.
**Input:** `job: dict` (a Supabase job row — must contain `title`, `company_name`, `summary`, `responsibilities`, `requirements`, `required_skills`)
**Output:** `list[ScreeningQuestion]`, each with `question: str`, `question_type: Literal["technical","experience","behavioral","hr"]`, `required: bool` (defaults `True`).
**Structured output:** `ScreeningQuestionList` via `llm.with_structured_output(...)`.
**LLM used:** Groq `llama-3.3-70b-versatile`.
**Business rules:** 5–7 questions total, with the type-mix minimums above; enforced only by prompt instruction, not validated in code after the fact (the code does not check that the returned list actually satisfies the mix or count).
**Failure cases:** any exception is logged with `logger.exception` and re-raised.

## 4. Question Editor Agent (`agents/question_editor_agent.py`)

**Purpose:** Turn a natural-language HR instruction ("remove the Docker question", "add one about leadership") into a list of discrete add/update/delete operations against the existing screening questions.
**Called from:** `routes/screening.assistant` (the "AI HR Copilot" feature)
**Prompt strategy:** Explicitly told *"Your task is NOT to rewrite everything... Only perform the requested modification"* and *"Never modify unrelated questions"* — designed to produce minimal, targeted diffs rather than regenerating the whole list.
**Input:** `job: dict`, `questions: list[dict]` (existing questions with `question_order`, `question`, `question_type`), `hr_prompt: str`
**Output:** `list[QuestionOperation]`, each with `action: Literal["add","update","delete"]`, plus `question_order` (for update/delete), `question` and `question_type` (for add/update).
**Structured output:** `QuestionEditResponse` (wraps `operations: List[QuestionOperation]`).
**Business rules:** operations are applied downstream by `services/question_service.apply_operations`, which looks up the target row by `(job_id, question_order)` for update/delete, and re-normalizes ordering afterward.
**Failure cases:** any exception is logged and re-raised; a partially-applied operation list is possible if `apply_operations` fails partway through its loop (no transaction wrapping across the Supabase calls).

## Agent Comparison Table

| Agent | Trigger | LLM Call? | Structured Output Schema |
|---|---|---|---|
| Job Extraction | Every chat turn (pre-JD) | Yes | `JobExtraction` |
| Research | Once per chat, when title known | Yes (research summary) + Tavily search | none (string-parsed) |
| Screening Question Generator | On job save, or manual regenerate | Yes | `ScreeningQuestionList` |
| Question Editor | HR copilot request | Yes | `QuestionEditResponse` |

## Dependencies (all agents)
`app/services/llm_service.py` (shared Groq client), `app/core/logger.py`.

## Future Improvements
- Validate the screening-question agent's output against the "5–7 questions, minimum type mix" rule in code, not just via prompt instruction.
- Wrap `apply_operations` in a single Supabase transaction (or an all-or-nothing batch) to avoid partial edits on failure.
