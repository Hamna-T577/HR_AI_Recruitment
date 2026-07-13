// These types mirror the FastAPI backend's request/response payloads exactly.
// Do not rename fields here without a matching backend change.

export type ChatRole = "user" | "assistant";

export interface ChatMessage {
  role: ChatRole;
  content: string;
}

export interface ChatSummary {
  chat_id: string;
  title: string;
}

export interface Draft {
  job_saved?: boolean;
  job_id?: string;
  jd_generated?: boolean;
  [key: string]: unknown;
}

export interface ChatDetailResponse {
  chat_id: string;
  title: string;
  messages: ChatMessage[];
  draft: Draft;
  jd_generated: boolean;
}

export interface ChatsListResponse {
  chats: ChatSummary[];
}

export interface NewChatResponse {
  success: boolean;
  chat_id: string;
  title: string;
  draft: Draft;
}

export interface SendChatMessageResponse {
  reply: string;
  draft: Draft;
  jd_generated: boolean;
  chat_id: string;
  title: string;
}

export interface SaveJobResponse {
  success: boolean;
  message: string;
  job_id: string;
  chat_id: string;
  job_data: Record<string, unknown>;
  questions: Question[];
}

export interface PublishJobResponse {
  apply_link: string;
  [key: string]: unknown;
}

export interface Question {
  id: string;
  question: string;
  question_type: string;
  required?: boolean;
  [key: string]: unknown;
}

export type QuestionType = "technical" | "experience" | "behavioral" | "hr";

export interface AIOperation {
  type: string;
  [key: string]: unknown;
}

export interface AssistantResponse {
  success: boolean;
  operations?: AIOperation[];
  questions?: Question[];
  message?: string;
}

export interface AIHistoryEntry {
  role: "hr" | "ai";
  content: string;
}
