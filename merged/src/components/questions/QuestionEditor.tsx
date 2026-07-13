import { useState } from "react";
import { Check, X } from "lucide-react";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { useQuestions } from "@/hooks/useQuestions";

export function QuestionEditor({
  questionId,
  initialText,
}: {
  questionId: string;
  initialText: string;
}) {
  const [text, setText] = useState(initialText);
  const { saveEdit, startEditing } = useQuestions();

  return (
    <div className="space-y-3">
      <Textarea value={text} onChange={(e) => setText(e.target.value)} rows={3} autoFocus />
      <div className="flex gap-2">
        <Button variant="brand" size="sm" onClick={() => saveEdit(questionId, text)}>
          <Check className="h-3.5 w-3.5" />
          Save
        </Button>
        <Button variant="secondary" size="sm" onClick={() => startEditing(null)}>
          <X className="h-3.5 w-3.5" />
          Cancel
        </Button>
      </div>
    </div>
  );
}
