import { useCallback } from "react";
import { toast } from "sonner";
import { useAppContext } from "@/context/AppContext";
import { callAiAssistant } from "@/api/hr";
import { extractErrorMessage } from "@/api/client";
import { generateAiResponseMessage } from "@/utils/aiOperations";

export function useCopilot() {
  const { state, dispatch } = useAppContext();

  const ask = useCallback(
    async (prompt: string) => {
      if (!state.jobId || !prompt.trim()) return;
      const trimmed = prompt.trim();

      dispatch({ type: "PATCH", payload: { assistantLoading: true, assistantPrompt: trimmed } });

      try {
        const data = await callAiAssistant(state.jobId, trimmed);

        if (data.success) {
          const aiResponse = generateAiResponseMessage(data.operations);
          dispatch({
            type: "PATCH",
            payload: { questions: data.questions ?? state.questions },
          });
          dispatch({
            type: "ADD_AI_HISTORY_PAIR",
            payload: [
              { role: "hr", content: trimmed },
              { role: "ai", content: aiResponse },
            ],
          });
          toast.success(aiResponse);
        } else {
          const errorMessage = data.message ?? "Failed to update questions.";
          dispatch({
            type: "ADD_AI_HISTORY_PAIR",
            payload: [
              { role: "hr", content: trimmed },
              { role: "ai", content: `Error: ${errorMessage}` },
            ],
          });
          toast.error(errorMessage);
        }
      } catch (e) {
        const errorMessage = extractErrorMessage(e);
        dispatch({
          type: "ADD_AI_HISTORY_PAIR",
          payload: [
            { role: "hr", content: trimmed },
            { role: "ai", content: `Error: ${errorMessage}` },
          ],
        });
        toast.error(errorMessage);
      } finally {
        dispatch({ type: "PATCH", payload: { assistantLoading: false, assistantPrompt: "" } });
      }
    },
    [state.jobId, state.questions, dispatch]
  );

  const useSuggestion = useCallback(
    (text: string) => dispatch({ type: "PATCH", payload: { selectedSuggestion: text } }),
    [dispatch]
  );

  const clearHistory = useCallback(
    () => dispatch({ type: "PATCH", payload: { aiHistory: [] } }),
    [dispatch]
  );

  return { ask, useSuggestion, clearHistory };
}
