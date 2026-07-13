import { useCallback } from "react";
import { toast } from "sonner";
import { useAppContext } from "@/context/AppContext";
import {
  fetchQuestions,
  updateQuestionApi,
  deleteQuestionApi,
  addQuestionApi,
  reorderQuestionsApi,
} from "@/api/hr";
import { extractErrorMessage } from "@/api/client";
import type { Question } from "@/types";

export function useQuestions() {
  const { state, dispatch } = useAppContext();

  const reload = useCallback(async () => {
    if (!state.jobId) return;
    dispatch({ type: "PATCH", payload: { questionsLoading: true } });
    try {
      const questions = await fetchQuestions(state.jobId);
      dispatch({ type: "PATCH", payload: { questions } });
    } catch (e) {
      toast.error(`Failed to fetch questions: ${extractErrorMessage(e)}`);
    } finally {
      dispatch({ type: "PATCH", payload: { questionsLoading: false } });
    }
  }, [state.jobId, dispatch]);

  const startEditing = useCallback(
    (id: string | null) => dispatch({ type: "PATCH", payload: { editingQuestionId: id } }),
    [dispatch]
  );

  const saveEdit = useCallback(
    async (questionId: string, newText: string) => {
      if (!newText.trim()) {
        toast.warning("Question text cannot be empty.");
        return;
      }
      try {
        await updateQuestionApi(questionId, newText.trim());
        const updated = state.questions.map((q) =>
          q.id === questionId ? { ...q, question: newText.trim() } : q
        );
        dispatch({ type: "PATCH", payload: { questions: updated, editingQuestionId: null } });
        toast.success("Question updated.");
      } catch (e) {
        toast.error(extractErrorMessage(e, "Failed to update question."));
      }
    },
    [state.questions, dispatch]
  );

  const remove = useCallback(
    async (questionId: string) => {
      try {
        await deleteQuestionApi(questionId);
        dispatch({
          type: "PATCH",
          payload: { questions: state.questions.filter((q) => q.id !== questionId) },
        });
        toast.success("Question deleted.");
      } catch (e) {
        toast.error(extractErrorMessage(e, "Failed to delete question."));
      }
    },
    [state.questions, dispatch]
  );

  const add = useCallback(
    async (text: string, questionType: string) => {
      if (!state.jobId) return false;
      if (!text.trim()) {
        toast.warning("Please enter a question.");
        return false;
      }
      try {
        await addQuestionApi(state.jobId, text.trim(), questionType);
        await reload();
        toast.success("Question added successfully!");
        return true;
      } catch (e) {
        toast.error(extractErrorMessage(e, "Failed to add question."));
        return false;
      }
    },
    [state.jobId, reload]
  );

  const move = useCallback(
    async (index: number, direction: "up" | "down") => {
      if (!state.jobId) return;
      const questions: Question[] = [...state.questions];
      if (direction === "up" && index > 0) {
        [questions[index], questions[index - 1]] = [questions[index - 1], questions[index]];
      } else if (direction === "down" && index < questions.length - 1) {
        [questions[index], questions[index + 1]] = [questions[index + 1], questions[index]];
      } else {
        return;
      }

      try {
        await reorderQuestionsApi(
          state.jobId,
          questions.map((q) => q.id)
        );
        dispatch({ type: "PATCH", payload: { questions } });
      } catch (e) {
        toast.error(extractErrorMessage(e, "Failed to reorder questions."));
        await reload();
      }
    },
    [state.jobId, state.questions, dispatch, reload]
  );

  return { reload, startEditing, saveEdit, remove, add, move };
}
