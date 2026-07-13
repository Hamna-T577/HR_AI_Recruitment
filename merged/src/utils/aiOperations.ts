import type { AIOperation } from "@/types";

/**
 * Mirrors the original Streamlit `generate_ai_response_message` function:
 * summarizes AI operations into a short human-readable sentence.
 */
export function generateAiResponseMessage(operations: AIOperation[] | undefined): string {
  if (!operations || operations.length === 0) {
    return "Questions updated successfully.";
  }

  const summaries = new Set<string>();

  for (const op of operations) {
    const type = String(op.type ?? "").toLowerCase();
    if (type === "add") summaries.add("Added new question(s)");
    else if (type === "update") summaries.add("Updated question(s)");
    else if (type === "delete") summaries.add("Deleted question(s)");
    else if (type === "reorder") summaries.add("Reordered questions");
  }

  if (summaries.size > 0) {
    return Array.from(summaries).join(". ") + ".";
  }

  return "Questions updated successfully.";
}
