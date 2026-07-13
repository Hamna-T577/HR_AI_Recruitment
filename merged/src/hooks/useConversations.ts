import { useCallback, useEffect } from "react";
import { toast } from "sonner";
import { useAppContext, WELCOME_MESSAGE } from "@/context/AppContext";
import {
  fetchChatsList,
  createNewChat,
  fetchChat,
  deleteChatApi,
  sendChatMessage,
  saveJob,
} from "@/api/hr";
import { fetchQuestions } from "@/api/hr";
import { extractErrorMessage } from "@/api/client";

// Remembers which chat was open across page refreshes / SPA remounts, so we
// resume the existing conversation instead of silently creating a new
// (empty) chat every time the AI Assistant page mounts.
const LAST_CHAT_KEY = "hr_last_chat_id";

export function useConversations() {
  const { state, dispatch } = useAppContext();

  const refreshChatsList = useCallback(async () => {
    try {
      const data = await fetchChatsList();
      dispatch({ type: "PATCH", payload: { chatsList: data.chats } });
    } catch (e) {
      console.error("Error fetching chats:", e);
    }
  }, [dispatch]);

  const startNewChat = useCallback(async () => {
    try {
      const data = await createNewChat();
      localStorage.setItem(LAST_CHAT_KEY, data.chat_id);
      dispatch({ type: "RESET_FOR_NEW_CHAT", payload: { chatId: data.chat_id } });
      await refreshChatsList();
      return true;
    } catch (e) {
      console.error("Error creating chat:", e);
      toast.error("Could not start a new chat.");
      return false;
    }
  }, [dispatch, refreshChatsList]);

  const openChat = useCallback(
    async (chatId: string, options?: { silent?: boolean }) => {
      try {
        const data = await fetchChat(chatId);
        const draft = data.draft ?? {};
        const jobId = (draft.job_id as string) ?? null;

        let questions: import("@/types").Question[] = [];
        if (jobId) {
          questions = await fetchQuestions(jobId).catch(() => []);
        }

        const messages =
          data.messages && data.messages.length > 0
            ? data.messages
            : [{ role: "assistant" as const, content: WELCOME_MESSAGE }];

        dispatch({
          type: "APPLY_CHAT_DATA",
          payload: {
            chatId,
            chatTitle: data.title ?? "New Job",
            jdGenerated: data.jd_generated ?? false,
            jobSaved: Boolean(draft.job_saved),
            jobId,
            questions,
            messages,
            editingQuestionId: null,
            assistantPrompt: "",
            assistantLoading: false,
            aiHistory: [],
            selectedSuggestion: "",
            published: false,
            applyLink: "",
          },
        });
        localStorage.setItem(LAST_CHAT_KEY, chatId);
        return true;
      } catch (e) {
        console.error("Error loading chat:", e);
        // Stale/deleted chat id — don't keep retrying it on future mounts.
        localStorage.removeItem(LAST_CHAT_KEY);
        if (!options?.silent) {
          toast.error("Could not load that conversation.");
        }
        return false;
      }
    },
    [dispatch]
  );

  const removeChat = useCallback(
    async (chatId: string) => {
      try {
        await deleteChatApi(chatId);
        await refreshChatsList();
        if (state.chatId === chatId) {
          await startNewChat();
        }
        toast.success("Conversation deleted.");
      } catch (e) {
        console.error("Error deleting chat:", e);
        toast.error("Could not delete that conversation.");
      }
    },
    [refreshChatsList, startNewChat, state.chatId]
  );

  const sendMessage = useCallback(
    async (message: string) => {
      if (!state.chatId) return;

      dispatch({ type: "ADD_MESSAGE", payload: { role: "user", content: message } });
      dispatch({ type: "PATCH", payload: { chatSending: true } });

      try {
        const data = await sendChatMessage(state.chatId, message);
        dispatch({
          type: "PATCH",
          payload: {
            jdGenerated: data.jd_generated,
            chatTitle: data.title,
          },
        });
        dispatch({ type: "ADD_MESSAGE", payload: { role: "assistant", content: data.reply } });
      } catch (e) {
        dispatch({
          type: "ADD_MESSAGE",
          payload: { role: "assistant", content: `❌ Error: ${extractErrorMessage(e)}` },
        });
      } finally {
        dispatch({ type: "PATCH", payload: { chatSending: false } });
        refreshChatsList();
      }
    },
    [state.chatId, dispatch, refreshChatsList]
  );

  const submitJob = useCallback(async () => {
    if (!state.chatId) return;
    dispatch({ type: "PATCH", payload: { submitLoading: true } });
    try {
      const data = await saveJob(state.chatId);
      dispatch({
        type: "PATCH",
        payload: {
          jobSaved: true,
          jobId: data.job_id,
          questions: data.questions ?? [],
        },
      });
      dispatch({
        type: "ADD_MESSAGE",
        payload: {
          role: "assistant",
          content: "✅ Job submitted successfully.\n\nAI generated screening questions below.",
        },
      });
      toast.success("Job submitted successfully.");
    } catch (e) {
      const msg = extractErrorMessage(e);
      dispatch({ type: "ADD_MESSAGE", payload: { role: "assistant", content: `❌ Error: ${msg}` } });
      toast.error(msg);
    } finally {
      dispatch({ type: "PATCH", payload: { submitLoading: false } });
      refreshChatsList();
    }
  }, [state.chatId, dispatch, refreshChatsList]);

  useEffect(() => {
    refreshChatsList();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (!state.chatId && state.initializing) {
      const savedChatId = localStorage.getItem(LAST_CHAT_KEY);
      if (savedChatId) {
        openChat(savedChatId, { silent: true }).then((ok) => {
          if (!ok) startNewChat();
        });
      } else {
        startNewChat();
      }
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [state.chatId, state.initializing]);

  return { refreshChatsList, startNewChat, openChat, removeChat, sendMessage, submitJob };
}
