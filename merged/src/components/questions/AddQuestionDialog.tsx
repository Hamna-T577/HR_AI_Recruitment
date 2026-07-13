import { useState } from "react";
import { Dialog } from "@/components/ui/dialog";
import { Textarea } from "@/components/ui/textarea";
import { Select } from "@/components/ui/select";
import { Button } from "@/components/ui/button";
import { useQuestions } from "@/hooks/useQuestions";
import type { QuestionType } from "@/types";

const QUESTION_TYPES: QuestionType[] = ["technical", "experience", "behavioral", "hr"];

export function AddQuestionDialog({ open, onClose }: { open: boolean; onClose: () => void }) {
  const [text, setText] = useState("");
  const [type, setType] = useState<QuestionType>("technical");
  const [submitting, setSubmitting] = useState(false);
  const { add } = useQuestions();

  const handleSubmit = async () => {
    setSubmitting(true);
    const ok = await add(text, type);
    setSubmitting(false);
    if (ok) {
      setText("");
      setType("technical");
      onClose();
    }
  };

  return (
    <Dialog open={open} onClose={onClose} title="Add a question manually">
      <div className="space-y-4">
        <Textarea
          placeholder="Enter your screening question here..."
          rows={3}
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
        <div>
          <label className="mb-1.5 block text-xs font-medium text-ink-light">Question type</label>
          <Select value={type} onChange={(e) => setType(e.target.value as QuestionType)}>
            {QUESTION_TYPES.map((t) => (
              <option key={t} value={t}>
                {t.charAt(0).toUpperCase() + t.slice(1)}
              </option>
            ))}
          </Select>
        </div>
        <div className="flex justify-end gap-2 pt-1">
          <Button variant="secondary" onClick={onClose}>
            Cancel
          </Button>
          <Button variant="brand" loading={submitting} onClick={handleSubmit}>
            Add Question
          </Button>
        </div>
      </div>
    </Dialog>
  );
}
