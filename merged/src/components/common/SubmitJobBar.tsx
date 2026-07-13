import { motion } from "framer-motion";
import { Send } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useAppContext } from "@/context/AppContext";
import { useConversations } from "@/hooks/useConversations";

export function SubmitJobBar() {
  const { state } = useAppContext();
  const { submitJob } = useConversations();

  if (!state.jdGenerated || state.jobSaved) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="mx-auto w-full max-w-3xl border-t border-line px-4 py-4 md:px-8"
    >
      <div className="flex justify-center">
        <Button
          variant="brand"
          size="lg"
          className="w-full max-w-xs"
          loading={state.submitLoading}
          onClick={submitJob}
        >
          <Send className="h-4 w-4" />
          Submit Job
        </Button>
      </div>
    </motion.div>
  );
}
