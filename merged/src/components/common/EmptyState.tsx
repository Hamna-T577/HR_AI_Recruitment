import { LucideIcon } from "lucide-react";
import { cn } from "@/utils/cn";

export function EmptyState({
  icon: Icon,
  title,
  description,
  className,
}: {
  icon: LucideIcon;
  title: string;
  description?: string;
  className?: string;
}) {
  return (
    <div className={cn("flex flex-col items-center justify-center gap-2 py-10 text-center", className)}>
      <div className="flex h-11 w-11 items-center justify-center rounded-full bg-canvas text-ink-faint">
        <Icon className="h-5 w-5" />
      </div>
      <p className="text-sm font-medium text-ink-light">{title}</p>
      {description && <p className="max-w-xs text-xs text-ink-faint">{description}</p>}
    </div>
  );
}
