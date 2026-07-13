import { useEffect } from "react";
import { motion } from "framer-motion";
import { CheckCircle2, Plus } from "lucide-react";
import { useAppContext } from "@/context/AppContext";
import { useConversations } from "@/hooks/useConversations";
import { useQuestions } from "@/hooks/useQuestions";
import { QuestionList } from "@/components/questions/QuestionList";
import { AICopilot } from "@/components/copilot/AICopilot";
import { PublishCard } from "@/components/publish/PublishCard";
import { PublishSuccess } from "@/components/publish/PublishSuccess";
import { Button } from "@/components/ui/button";

export function JobWorkflowPanel() {
  const { state } = useAppContext();
  const { startNewChat } = useConversations();
  const { reload } = useQuestions();

  useEffect(() => {
    if (state.jobId && state.questions.length === 0) {
      reload();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [state.jobId]);

  if (!state.jobSaved) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      className="mx-auto w-full max-w-3xl space-y-8 px-4 pb-10 md:px-8"
    >
      <div className="flex items-center gap-2 rounded-xl bg-brand-50 px-4 py-3 text-sm font-medium text-brand-700">
        <CheckCircle2 className="h-4 w-4" />
        Job Submitted Successfully!
      </div>

      <QuestionList />
      <AICopilot />

      <div className="border-t border-line pt-6">
        {state.published ? <PublishSuccess /> : <PublishCard />}
      </div>

      <div className="flex justify-center pt-2">
        <Button variant="secondary" onClick={startNewChat}>
          <Plus className="h-4 w-4" />
          Create Another Job
        </Button>
      </div>
    </motion.div>
  );
}
