import React from "react";
import { cn } from "@/utils/cn";

const styles: Record<string, string> = {
  neutral: "bg-canvas text-ink-light border border-line",
  brand: "bg-brand-50 text-brand-700 border border-brand-100",
  copilot: "bg-copilot-50 text-copilot-600 border border-copilot-100",
  warn: "bg-amber-50 text-warn border border-amber-200",
};

export function Badge({
  variant = "neutral",
  className,
  ...props
}: React.HTMLAttributes<HTMLSpanElement> & { variant?: keyof typeof styles }) {
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full px-2.5 py-0.5 text-[11px] font-medium tracking-wide",
        styles[variant],
        className
      )}
      {...props}
    />
  );
}
