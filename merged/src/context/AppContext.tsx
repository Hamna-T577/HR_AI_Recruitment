import React, { createContext, useContext, useReducer, ReactNode } from "react";
import type { ChatMessage, ChatSummary, Question, AIHistoryEntry } from "@/types";

export interface AppState {
  // chat / conversation
  chatId: string | null;
  chatTitle: string;
  messages: ChatMessage[];
  chatsList: ChatSummary[];
  chatSending: boolean;
  initializing: boolean;

  // job description workflow
  jdGenerated: boolean;
  jobSaved: boolean;
  jobId: string | null;
  submitLoading: boolean;

  // screening questions
  questions: Question[];
  editingQuestionId: string | null;
  questionsLoading: boolean;

  // AI HR Copilot
  assistantPrompt: string;
  assistantLoading: boolean;
  aiHistory: AIHistoryEntry[];
  selectedSuggestion: string;

  // publish workflow
  published: boolean;
  applyLink: string;
}

const WELCOME_MESSAGE = `Hi 👋

I'm your HR Recruitment Assistant.

Tell me about the role you want to hire for.

**Example:**

Need AI Developer in Bangalore.`;

export const initialState: AppState = {
  chatId: null,
  chatTitle: "New Job",
  messages: [],
  chatsList: [],
  chatSending: false,
  initializing: true,

  jdGenerated: false,
  jobSaved: false,
  jobId: null,
  submitLoading: false,

  questions: [],
  editingQuestionId: null,
  questionsLoading: false,

  assistantPrompt: "",
  assistantLoading: false,
  aiHistory: [],
  selectedSuggestion: "",

  published: false,
  applyLink: "",
};

export { WELCOME_MESSAGE };

type Action =
  | { type: "PATCH"; payload: Partial<AppState> }
  | { type: "ADD_MESSAGE"; payload: ChatMessage }
  | { type: "ADD_AI_HISTORY_PAIR"; payload: [AIHistoryEntry, AIHistoryEntry] }
  | { type: "RESET_FOR_NEW_CHAT"; payload: { chatId: string } }
  | { type: "APPLY_CHAT_DATA"; payload: Partial<AppState> };

function reducer(state: AppState, action: Action): AppState {
  switch (action.type) {
    case "PATCH":
      return { ...state, ...action.payload };
    case "ADD_MESSAGE":
      return { ...state, messages: [...state.messages, action.payload] };
    case "ADD_AI_HISTORY_PAIR":
      return { ...state, aiHistory: [...state.aiHistory, ...action.payload] };
    case "RESET_FOR_NEW_CHAT":
      return {
        ...initialState,
        chatsList: state.chatsList,
        initializing: false,
        chatId: action.payload.chatId,
        messages: [{ role: "assistant", content: WELCOME_MESSAGE }],
      };
    case "APPLY_CHAT_DATA":
      return { ...state, ...action.payload, initializing: false };
    default:
      return state;
  }
}

interface AppContextValue {
  state: AppState;
  dispatch: React.Dispatch<Action>;
}

const AppContext = createContext<AppContextValue | undefined>(undefined);

export function AppProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(reducer, initialState);
  return <AppContext.Provider value={{ state, dispatch }}>{children}</AppContext.Provider>;
}

export function useAppContext() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error("useAppContext must be used within AppProvider");
  return ctx;
}
