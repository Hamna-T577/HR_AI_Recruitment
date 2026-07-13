import { Trash2, Briefcase } from "lucide-react";
import { cn } from "@/utils/cn";
import type { ChatSummary } from "@/types";

export function ConversationItem({
  chat,
  active,
  onSelect,
  onDelete,
}: {
  chat: ChatSummary;
  active: boolean;
  onSelect: () => void;
  onDelete: () => void;
}) {
  return (
    <div
      className={cn(
        "group flex items-center gap-2 rounded-xl px-3 py-2.5 transition-colors cursor-pointer",
        active ? "bg-ink text-white" : "text-ink-light hover:bg-canvas"
      )}
      onClick={onSelect}
    >
      <Briefcase className={cn("h-4 w-4 shrink-0", active ? "text-white" : "text-ink-faint")} />
      <span className="flex-1 truncate text-sm font-medium">{chat.title || "New Job"}</span>
      <button
        aria-label="Delete conversation"
        onClick={(e) => {
          e.stopPropagation();
          onDelete();
        }}
        className={cn(
          "rounded-lg p-1 opacity-0 transition-opacity group-hover:opacity-100",
          active ? "hover:bg-white/15 text-white" : "hover:bg-line/60 text-ink-faint"
        )}
      >
        <Trash2 className="h-3.5 w-3.5" />
      </button>
    </div>
  );
}
