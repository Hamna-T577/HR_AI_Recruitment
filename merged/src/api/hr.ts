import { apiClient } from "./client";
import type {
  ChatsListResponse,
  NewChatResponse,
  ChatDetailResponse,
  SendChatMessageResponse,
  SaveJobResponse,
  PublishJobResponse,
  Question,
  AssistantResponse,
} from "@/types";

// -----------------------------------------------------------------------
// Every method below corresponds 1:1 to a request made in the original
// Streamlit app. Endpoints, payload shapes, and response shapes are
// intentionally left untouched.
// -----------------------------------------------------------------------

export async function fetchChatsList(): Promise<ChatsListResponse> {
  const res = await apiClient.get<ChatsListResponse>("/chats");
  return res.data;
}

export async function createNewChat(): Promise<NewChatResponse> {
  const res = await apiClient.post<NewChatResponse>("/new-chat");
  return res.data;
}

export async function fetchChat(chatId: string): Promise<ChatDetailResponse> {
  const res = await apiClient.get<ChatDetailResponse>(`/chat/${chatId}`);
  return res.data;
}

export async function deleteChatApi(chatId: string): Promise<{ success: boolean }> {
  const res = await apiClient.delete(`/chat/${chatId}`);
  return res.data;
}

export async function sendChatMessage(
  chatId: string,
  message: string
): Promise<SendChatMessageResponse> {
  const res = await apiClient.post<SendChatMessageResponse>("/chat", {
    chat_id: chatId,
    message,
  });
  return res.data;
}

export async function saveJob(chatId: string): Promise<SaveJobResponse> {
  const res = await apiClient.post<SaveJobResponse>(
    "/save-job",
    { chat_id: chatId },
    { timeout: 60000 }
  );
  return res.data;
}

export async function publishJob(jobId: string): Promise<PublishJobResponse> {
  const res = await apiClient.post<PublishJobResponse>(
    `/jobs/${jobId}/publish`,
    undefined,
    { timeout: 30000 }
  );
  return res.data;
}

export async function fetchQuestions(jobId: string): Promise<Question[]> {
  const res = await apiClient.get(`/questions/${jobId}`, { timeout: 30000 });
  const data = res.data;
  return Array.isArray(data) ? data : data.questions ?? [];
}

export async function updateQuestionApi(
  questionId: string,
  question: string
): Promise<{ message: string }> {
  const res = await apiClient.put(
    `/questions/${questionId}`,
    { question },
    { timeout: 30000 }
  );
  return res.data;
}

export async function deleteQuestionApi(questionId: string): Promise<{ message: string }> {
  const res = await apiClient.delete(`/questions/${questionId}`, { timeout: 30000 });
  return res.data;
}

export async function addQuestionApi(
  jobId: string,
  question: string,
  questionType: string
): Promise<Question> {
  const res = await apiClient.post(
    "/questions",
    { job_id: jobId, question, question_type: questionType },
    { timeout: 30000 }
  );
  return res.data;
}

export async function reorderQuestionsApi(
  jobId: string,
  questionIds: string[]
): Promise<{ message: string }> {
  const res = await apiClient.patch(
    "/questions/reorder",
    { job_id: jobId, question_ids: questionIds },
    { timeout: 30000 }
  );
  return res.data;
}

export async function callAiAssistant(
  jobId: string,
  prompt: string
): Promise<AssistantResponse> {
  const res = await apiClient.post<AssistantResponse>(
    "/questions/assistant",
    { job_id: jobId, prompt },
    { timeout: 60000 }
  );
  return res.data;
}
