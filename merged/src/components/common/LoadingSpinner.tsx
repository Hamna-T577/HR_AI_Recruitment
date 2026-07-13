import { Loader2 } from "lucide-react";
import { cn } from "@/utils/cn";

export function LoadingSpinner({
  label,
  className,
}: {
  label?: string;
  className?: string;
}) {
  return (
    <div className={cn("flex items-center gap-2 text-sm text-ink-light", className)}>
      <Loader2 className="h-4 w-4 animate-spin text-brand-500" />
      {label && <span>{label}</span>}
    </div>
  );
}

export function SkeletonLine({ className }: { className?: string }) {
  return <div className={cn("animate-pulse rounded-md bg-line/70", className)} />;
}

export function QuestionsSkeleton() {
  return (
    <div className="space-y-3">
      {[0, 1, 2].map((i) => (
        <div key={i} className="rounded-2xl border border-line bg-surface p-4">
          <SkeletonLine className="mb-3 h-4 w-3/4" />
          <SkeletonLine className="mb-2 h-3 w-1/3" />
          <SkeletonLine className="h-3 w-1/4" />
        </div>
      ))}
    </div>
  );
}
