# HR Recruitment Module — Developer Documentation

## Scope of this documentation

This documentation covers **only the HR Module** of the AI Recruitment Platform, as implemented in:

- `backend.zip` → FastAPI backend (`app/`), a Streamlit prototype (`streamlit_app.py`), and an early React chat UI (`frontend/`)
- `hr-platform-merged__1_.zip` → the current, complete React dashboard frontend (routes for AI Assistant, Dashboard, Jobs, Job Details, Candidates, Analytics)

The Candidate-side module (candidate-facing apply chatbot, resume parsing, status enquiry) is **not** part of the uploaded source code and is therefore **not documented here**. Where the codebase touches candidate data (e.g., the read-only Candidates page), it is documented strictly as the HR module *consumes* it, not as an implementation of the Candidate module.

## How this documentation was produced

Every statement in these documents is derived directly from the source code in the two zip files. Two earlier planning documents (Week 1 and Week 2 architecture PDFs) were provided as *intent/context* — they describe what the team planned to build — but they are **not used as a source of truth**. Where the actual code differs from those plans (e.g., chat storage, table names, hardcoded URLs), the documentation describes **what the code does**, and calls out the discrepancy explicitly.

Anything not directly verifiable from the source (e.g., exact Postgres column types, since no SQL/migration file was included) is explicitly marked **Inferred** based on how the code reads/writes that data.

## Document Index

| File | Contents |
|---|---|
| [01_Project_Overview.md](01_Project_Overview.md) | Problem statement, goals, users, scope, stack |
| [02_System_Architecture.md](02_System_Architecture.md) | High-level architecture + Mermaid diagrams |
| [03_Project_Workflow.md](03_Project_Workflow.md) | End-to-end HR workflow narrative |
| [04_Folder_Structure.md](04_Folder_Structure.md) | Every folder, its purpose and dependencies |
| [05_Backend_Architecture.md](05_Backend_Architecture.md) | FastAPI app composition, execution flow |
| [06_Frontend_Architecture.md](06_Frontend_Architecture.md) | React dashboard + chat UI architecture |
| [07_Database_Design.md](07_Database_Design.md) | Supabase tables actually used, with ER diagram |
| [08_LangGraph_Workflow.md](08_LangGraph_Workflow.md) | Every LangGraph node, state, transitions |
| [09_AI_Agents.md](09_AI_Agents.md) | Every AI agent, prompts, structured outputs |
| [10_API_Documentation.md](10_API_Documentation.md) | Every REST endpoint |
| [11_Services.md](11_Services.md) | Every service module, methods, responsibilities |
| [12_Routes.md](12_Routes.md) | Route-level request/response/validation flow |
| [13_Data_Flow.md](13_Data_Flow.md) | Full data flow diagrams, HR journey |
| [14_Deployment.md](14_Deployment.md) | Environment variables, run instructions |
| [15_Developer_Guide.md](15_Developer_Guide.md) | How to extend the module |
| [16_Logging_Guide.md](16_Logging_Guide.md) | Logging strategy and conventions |
| [17_Troubleshooting.md](17_Troubleshooting.md) | Common failure modes and fixes |
| [18_Future_Roadmap.md](18_Future_Roadmap.md) | Known gaps and suggested next steps |

## Quick Start

```bash
# Backend
cd backend/backend
pip install fastapi uvicorn langgraph langchain-groq supabase python-dotenv tavily-python
uvicorn main:app --reload

# Frontend (current dashboard)
cd hr-platform-merged/merged
npm install
npm run dev
```

See [14_Deployment.md](14_Deployment.md) for required environment variables.
