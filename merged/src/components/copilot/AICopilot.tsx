import { useEffect, useState } from "react";
import { AnimatePresence } from "framer-motion";
import { Sparkles, Trash2 } from "lucide-react";
import { useAppContext } from "@/context/AppContext";
import { useCopilot } from "@/hooks/useCopilot";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { AIHistoryItem } from "./AIHistoryItem";

const SUGGESTIONS = [
  'Change question 2 to "What is your current CTC?"',
  "Add one behavioural question",
  "Remove duplicate questions",
  "Make questions suitable for freshers",
  "Generate two coding questions",
  "Replace Java with Python",
];

export function AICopilot() {
  const { state } = useAppContext();
  const { ask, useSuggestion, clearHistory } = useCopilot();
  const [prompt, setPrompt] = useState("");

  useEffect(() => {
    if (state.selectedSuggestion) {
      setPrompt(state.selectedSuggestion);
    }
  }, [state.selectedSuggestion]);

  const handleAsk = () => {
    if (!prompt.trim() || state.assistantLoading) return;
    ask(prompt);
    setPrompt("");
  };

  return (
    <div className="mt-8">
      <div className="rounded-2xl bg-gradient-to-br from-copilot-500 to-copilot-600 p-5 text-white shadow-lift">
        <div className="flex items-center gap-2 text-lg font-display font-semibold">
          <Sparkles className="h-5 w-5" />
          AI HR Copilot
        </div>
        <p className="mt-1 text-sm text-white/85">
          Ask the AI to modify screening questions using natural language.
        </p>
      </div>

      <div className="mt-4 space-y-3">
        <Textarea
          placeholder={"Examples:\n\u2022 Change question 2 to \"What is your current CTC?\"\n\u2022 Add one behavioural question\n\u2022 Remove duplicate questions"}
          rows={4}
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          disabled={state.assistantLoading}
        />

        <div className="flex flex-wrap gap-2">
          {SUGGESTIONS.map((s) => (
            <button
              key={s}
              onClick={() => useSuggestion(s)}
              className="rounded-full bg-copilot-50 px-3 py-1.5 text-xs text-copilot-600 transition-colors hover:bg-copilot-100"
            >
              {s}
            </button>
          ))}
        </div>

        <div className="flex justify-center">
          <Button
            variant="copilot"
            className="w-full max-w-xs"
            loading={state.assistantLoading}
            disabled={!prompt.trim()}
            onClick={handleAsk}
          >
            <Sparkles className="h-4 w-4" />
            {state.assistantLoading ? "Processing..." : "Ask AI"}
          </Button>
        </div>
      </div>

      {state.aiHistory.length > 0 && (
        <div className="mt-6">
          <div className="mb-2 flex items-center justify-between">
            <p className="text-sm font-semibold text-ink">📝 Conversation History</p>
            <Button variant="ghost" size="sm" onClick={clearHistory}>
              <Trash2 className="h-3.5 w-3.5" />
              Clear History
            </Button>
          </div>
          <div className="max-h-72 space-y-2 overflow-y-auto scrollbar-thin rounded-xl bg-canvas p-3">
            <AnimatePresence initial={false}>
              {state.aiHistory.map((entry, idx) => (
                <AIHistoryItem key={idx} entry={entry} />
              ))}
            </AnimatePresence>
          </div>
        </div>
      )}
    </div>
  );
}
