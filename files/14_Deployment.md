# 14 — Deployment

## Purpose
Document how to run the HR module locally, based strictly on what the code expects. **No Dockerfile, CI config, `requirements.txt`, or `.env.example` exists in the uploaded archives** — everything below is reconstructed from imports and hardcoded values in the source.

## Environment Variables

| Variable | Required by | Notes |
|---|---|---|
| `GROQ_API_KEY` | `app/services/llm_service.py` | Groq API key for `ChatGroq` |
| `SUPABASE_URL` | `app/database/supabase_client.py` | Supabase project URL |
| `SUPABASE_KEY` | `app/database/supabase_client.py` | Supabase API key (service or anon — not specified in code) |
| `TAVILY_API_KEY` | `app/agents/research_agent.py` | Tavily search API key |

These must be placed in a `.env` file in `backend/backend/` (loaded via `python-dotenv`'s `load_dotenv()`), or exported in the shell environment before starting the server.

## Backend Setup

```bash
cd backend/backend
python -m venv venv
source venv/bin/activate    # or venv\Scripts\activate on Windows

# No requirements.txt is provided — install inferred from imports:
pip install fastapi uvicorn "python-dotenv" langgraph langchain-groq supabase tavily-python streamlit requests

# Create backend/backend/.env with the four variables above

uvicorn main:app --reload --port 8000
```

The backend listens on `http://127.0.0.1:8000` by default (`uvicorn` default), and both frontends assume exactly this address (`http://127.0.0.1:8000/hr`) hardcoded in their API layers.

## Frontend Setup (current dashboard)

```bash
cd hr-platform-merged/merged
npm install
npm run dev     # Vite dev server
```

No `.env` is read by this frontend — the API base URL is a hardcoded string in `src/api.js` and `src/api/client.ts`. To point at a different backend, both files must be edited manually (see [06_Frontend_Architecture.md](06_Frontend_Architecture.md)).

## Alternate Frontend (Streamlit)

```bash
cd backend/backend
streamlit run streamlit_app.py
```
Also hardcodes `API_URL = "http://127.0.0.1:8000/hr"`.

## Superseded Frontend (do not deploy)

`backend/backend/frontend/` (`hr-assistant-react`) is superseded by `hr-platform-merged`; do not run both — they would compete for the same backend and offer a subset of functionality.

## Third-Party Services

| Service | Purpose | Where configured |
|---|---|---|
| Groq | LLM inference | `GROQ_API_KEY` |
| Tavily | Web search for market research | `TAVILY_API_KEY` |
| Supabase | PostgreSQL database | `SUPABASE_URL` / `SUPABASE_KEY` |
| ngrok | Public apply-link tunneling (implied) | Hardcoded ngrok URL in `job_service.publish_job()` — this is a static string from a specific past ngrok session, **not** generated dynamically; it will not work once that tunnel is no longer running (see [17_Troubleshooting.md](17_Troubleshooting.md)) |

## Logs

The backend writes to `backend/backend/logs/app.log` (relative to the working directory `uvicorn` is started from — `LOG_DIR = "logs"` is a relative path in `core/logger.py`, so starting the server from a different working directory will create `logs/` there instead).

## Production Considerations (gaps observed, not yet addressed in code)
- CORS is wide open (`allow_origins=["*"]`) — must be restricted before any public deployment.
- No authentication is enforced server-side.
- The hardcoded ngrok apply-link URL must be replaced with a real domain or dynamically configured base URL.
- `data/chats.json` is not suitable for multi-instance or production-scale deployment (no locking, no backup strategy, unbounded file growth).
- Supabase credentials are printed to stdout at import time — remove before deploying anywhere logs might be retained or shared.

## Future Improvements
- Add a `requirements.txt`/`pyproject.toml` and a `.env.example`.
- Add a Dockerfile for the backend and a build step for the frontend.
- Externalize the frontend's API base URL via Vite env variables.
