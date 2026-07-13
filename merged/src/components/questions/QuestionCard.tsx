import { motion } from "framer-motion";
import { Pencil, Trash2, ChevronUp, ChevronDown } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { QuestionEditor } from "./QuestionEditor";
import { useQuestions } from "@/hooks/useQuestions";
import { useAppContext } from "@/context/AppContext";
import type { Question } from "@/types";

export function QuestionCard({ question, index, total }: { question: Question; index: number; total: number }) {
  const { state } = useAppContext();
  const { startEditing, remove, move } = useQuestions();
  const isEditing = state.editingQuestionId === question.id;

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.18 }}
    >
      <Card className="p-4 hover:shadow-lift transition-shadow">
        <div className="mb-2 flex items-center justify-between">
          <span className="text-xs font-semibold uppercase tracking-wide text-ink-faint">
            Question {index + 1}
          </span>
          <div className="flex gap-1.5">
            <Badge variant="brand">{question.question_type?.charAt(0).toUpperCase() + question.question_type?.slice(1)}</Badge>
            {question.required && <Badge variant="warn">Required</Badge>}
          </div>
        </div>

        {isEditing ? (
          <QuestionEditor questionId={question.id} initialText={question.question} />
        ) : (
          <>
            <p className="text-sm font-medium text-ink">{question.question}</p>
            <div className="mt-3 flex flex-wrap items-center gap-1.5">
              <Button variant="ghost" size="sm" onClick={() => startEditing(question.id)}>
                <Pencil className="h-3.5 w-3.5" />
                Edit
              </Button>
              <Button variant="ghost" size="sm" onClick={() => remove(question.id)} className="text-danger hover:bg-danger/5">
                <Trash2 className="h-3.5 w-3.5" />
                Delete
              </Button>
              <Button
                variant="ghost"
                size="icon"
                disabled={index === 0}
                onClick={() => move(index, "up")}
                aria-label="Move up"
              >
                <ChevronUp className="h-4 w-4" />
              </Button>
              <Button
                variant="ghost"
                size="icon"
                disabled={index === total - 1}
                onClick={() => move(index, "down")}
                aria-label="Move down"
              >
                <ChevronDown className="h-4 w-4" />
              </Button>
            </div>
          </>
        )}
      </Card>
    </motion.div>
  );
}
