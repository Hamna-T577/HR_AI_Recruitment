import React from "react";
import { cn } from "@/utils/cn";
import { ChevronDown } from "lucide-react";

export function Select({
  className,
  children,
  ...props
}: React.SelectHTMLAttributes<HTMLSelectElement>) {
  return (
    <div className="relative">
      <select
        className={cn(
          "w-full appearance-none rounded-xl border border-line bg-surface px-4 py-2.5 pr-9 text-sm text-ink",
          "focus:outline-none focus:ring-2 focus:ring-brand-500/40 focus:border-brand-500 transition-colors",
          className
        )}
        {...props}
      >
        {children}
      </select>
      <ChevronDown className="pointer-events-none absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-faint" />
    </div>
  );
}
