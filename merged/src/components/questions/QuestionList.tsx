import { useState } from "react";
import { AnimatePresence } from "framer-motion";
import { Target, Plus } from "lucide-react";
import { useAppContext } from "@/context/AppContext";
import { QuestionCard } from "./QuestionCard";
import { AddQuestionDialog } from "./AddQuestionDialog";
import { EmptyState } from "@/components/common/EmptyState";
import { QuestionsSkeleton } from "@/components/common/LoadingSpinner";
import { Button } from "@/components/ui/button";

export function QuestionList() {
  const { state } = useAppContext();
  const [dialogOpen, setDialogOpen] = useState(false);

  return (
    <div>
      <div className="mb-4 flex items-center justify-between">
        <h2 className="flex items-center gap-2 font-display text-lg font-semibold text-ink">
          <Target className="h-5 w-5 text-brand-500" />
          AI Generated Screening Questions
        </h2>
        <Button variant="secondary" size="sm" onClick={() => setDialogOpen(true)}>
          <Plus className="h-3.5 w-3.5" />
          Add Question
        </Button>
      </div>

      {state.questionsLoading ? (
        <QuestionsSkeleton />
      ) : state.questions.length === 0 ? (
        <EmptyState
          icon={Target}
          title="No screening questions available."
          description="Use Add Question or the AI Copilot below to create some."
        />
      ) : (
        <div className="space-y-3">
          <AnimatePresence initial={false}>
            {state.questions.map((q, idx) => (
              <QuestionCard key={q.id} question={q} index={idx} total={state.questions.length} />
            ))}
          </AnimatePresence>
        </div>
      )}

      <AddQuestionDialog open={dialogOpen} onClose={() => setDialogOpen(false)} />
    </div>
  );
}
