# 06 — Frontend Architecture

## Purpose
Document the current React frontend (`hr-platform-merged`), the alternate Streamlit UI, and how each talks to the backend.

## Current Frontend: `hr-platform-merged`

### Routing (`src/App.jsx`)
React Router v6, all routes wrapped in a shared `MainLayout` (Sidebar + TopNavbar):

| Path | Component | Notes |
|---|---|---|
| `/` and `/assistant` | `AIAssistant` | Chat + JD workflow (no top/side padding — `noPadding`) |
| `/dashboard` | `Dashboard` | Summary stats + recent jobs/candidates |
| `/jobs` | `Jobs` | Filterable, paginated job table |
| `/jobs/:id` | `JobDetails` | Single job + screening questions + publish |
| `/candidates` | `Candidates` | Read-only candidate table |
| `/analytics` | `Analytics` | Aggregate charts (as styled divs, no chart library) |

**No `/login` route is registered**, even though `pages/Login.jsx` and `components/PrivateRoute.jsx` exist in the codebase. Nothing in `App.jsx` uses `PrivateRoute`. Effectively, the dashboard has no route guarding at runtime; `hr_token` is written to `localStorage` only if the (unreachable) login page is manually navigated to, and nothing reads or validates it against the backend.

### State Management

Two separate patterns coexist:

1. **Dashboard pages** (`Dashboard`, `Jobs`, `JobDetails`, `Candidates`, `Analytics`) use local `useState` + `useEffect` per page, calling `src/api.js` directly. Simple, page-scoped, no shared state.
2. **AI Assistant page** uses a single `AppContext` (`useReducer`) shared across all chat/copilot/publish sub-components, with business logic extracted into hooks:
   - `useConversations` — chat list, open/create/delete chat, send message, submit job
   - `useQuestions` — CRUD + reorder for screening questions
   - `usePublish` — publish job, track `applyLink`
   - `useCopilot` — AI-driven natural-language question editing

### API Calls

Two independent axios instances exist, both pointed at `http://127.0.0.1:8000/hr` (hardcoded, not read from an env variable):
- `src/api.js` — used by all dashboard pages.
- `src/api/client.ts` + `src/api/hr.ts` — used only by the chat/assistant hooks; includes a request interceptor that attaches `Authorization: Bearer <hr_token>` from `localStorage`, but since nothing sets a real token and the backend never checks it, this header currently has no effect.

### Navigation
`Sidebar.jsx` renders nav links (`AI HR Assistant`, `Dashboard`, `Jobs`, `Candidates`, `Analytics`) plus a "New Chat" action and a "Logout" action that clears `hr_token` and navigates to `/login` (a route that, again, does not exist in `App.jsx`).

### Chatbot UI
`components/chat/` (`ChatWindow`, `ChatInput`, `MessageBubble`, `TypingLoader`) renders the conversation; `components/sidebar/Sidebar.tsx` + `ConversationItem.tsx` render the per-chat conversation history rail (distinct from the dashboard's `Sidebar.jsx`).

### Question Editor
`components/questions/` (`QuestionList`, `QuestionCard`, `QuestionEditor`, `AddQuestionDialog`) renders the screening-question panel shown after a job is saved; `components/copilot/AICopilot.tsx` + `AIHistoryItem.tsx` render the natural-language editing panel.

### Publishing Flow
`components/publish/PublishCard.tsx` (pre-publish CTA) and `PublishSuccess.tsx` (post-publish, shows the apply link with copy/open actions) are conditionally rendered by `JobWorkflowPanel.tsx` based on `state.published`.

### Design System Primitives
`components/ui/` (`button`, `card`, `dialog`, `input`, `select`, `textarea`, `badge`) — small Tailwind-styled wrappers used across the chat/assistant experience (shadcn/ui-style, not the shadcn package itself imported).

## Alternate Frontend: `streamlit_app.py`

A single 1099-line Streamlit script implementing sidebar chat history, the chat window, screening question review/edit UI, and an "AI HR Copilot" panel — all against the same `/hr` API (`API_URL = "http://127.0.0.1:8000/hr"`). It does not share any code with the React app; it is a fully independent client. Useful as a lightweight/no-build alternative for testing the backend.

## Superseded Frontend: `backend/backend/frontend/`

An earlier React app (`hr-assistant-react`) containing only `HomePage.tsx` and the same chat/copilot component tree, without dashboard routes. File-for-file, its components are identical to those now living in `hr-platform-merged/merged/src/components/...`, confirming this is where the merged app's chat experience originated. Not part of the running system today.

## Dependencies

React 18, React Router 6, Axios, Tailwind CSS, `framer-motion` (animation), `sonner` (toasts), `lucide-react` (icons), `react-markdown` + `remark-gfm` (rendering LLM markdown replies), `clsx` / `tailwind-merge` / `class-variance-authority` (styling utilities), `marked` + `highlight.js` (present in `package.json` but not observed being imported in the files reviewed — likely leftover from an earlier markdown-rendering approach).

## Important Notes

- Two parallel API layers (`api.js` vs `api/hr.ts`) must both be updated if a backend contract changes — see [15_Developer_Guide.md](15_Developer_Guide.md).
- No environment-based API base URL — switching environments requires editing source in two places.

## Future Improvements

- Wire up `Login.jsx` + `PrivateRoute.jsx` into `App.jsx`, or remove them if authentication is out of scope for this phase.
- Consolidate `api.js` and `api/hr.ts` into a single typed API module.
- Move the hardcoded API base URL into a Vite env variable (`import.meta.env.VITE_API_URL`).
