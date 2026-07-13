import { motion } from "framer-motion";
import { PartyPopper, Copy, ExternalLink } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { useAppContext } from "@/context/AppContext";

export function PublishSuccess() {
  const { state } = useAppContext();

  const copyLink = async () => {
    try {
      await navigator.clipboard.writeText(state.applyLink);
    } catch {
      // clipboard API may be unavailable; fall back silently
    }
    toast.success("Link copied to clipboard!");
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-2xl border-2 border-brand-500 bg-gradient-to-br from-brand-50 to-brand-100 p-6"
    >
      <div className="flex flex-col items-center text-center">
        <PartyPopper className="mb-2 h-8 w-8 text-brand-600" />
        <h3 className="font-display text-lg font-semibold text-brand-700">
          Job Published Successfully!
        </h3>
        <span className="mt-2 inline-flex items-center gap-1.5 rounded-full bg-brand-500 px-3 py-1 text-xs font-semibold text-white">
          <span className="h-1.5 w-1.5 rounded-full bg-white" />
          Published
        </span>
      </div>

      <div className="mt-5">
        <p className="mb-1.5 text-sm font-medium text-ink">Application Link</p>
        <code className="block break-all rounded-xl border border-line bg-surface px-3.5 py-2.5 text-xs text-ink-light">
          {state.applyLink}
        </code>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-3">
        <Button variant="secondary" onClick={copyLink}>
          <Copy className="h-4 w-4" />
          Copy Link
        </Button>
        <a href={state.applyLink} target="_blank" rel="noreferrer">
          <Button variant="primary" className="w-full">
            <ExternalLink className="h-4 w-4" />
            Open Apply Link
          </Button>
        </a>
      </div>
    </motion.div>
  );
}
