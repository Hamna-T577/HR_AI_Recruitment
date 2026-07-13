import { motion } from "framer-motion";
import { User, Bot } from "lucide-react";
import { cn } from "@/utils/cn";
import type { AIHistoryEntry } from "@/types";

export function AIHistoryItem({ entry }: { entry: AIHistoryEntry }) {
  const isHr = entry.role === "hr";
  return (
    <motion.div
      initial={{ opacity: 0, y: 4 }}
      animate={{ opacity: 1, y: 0 }}
      className={cn(
        "flex items-start gap-2 rounded-xl border-l-4 px-3.5 py-2.5 text-sm",
        isHr ? "border-brand-500 bg-brand-50/70 text-ink" : "border-copilot-500 bg-copilot-50/70 text-ink"
      )}
    >
      {isHr ? <User className="mt-0.5 h-3.5 w-3.5 shrink-0 text-brand-600" /> : <Bot className="mt-0.5 h-3.5 w-3.5 shrink-0 text-copilot-600" />}
      <span>
        <strong className="mr-1">{isHr ? "HR:" : "AI:"}</strong>
        {entry.content}
      </span>
    </motion.div>
  );
}
