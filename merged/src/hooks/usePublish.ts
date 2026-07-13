import { useCallback, useState } from "react";
import { toast } from "sonner";
import { useAppContext } from "@/context/AppContext";
import { publishJob } from "@/api/hr";
import { extractErrorMessage } from "@/api/client";

export function usePublish() {
  const { state, dispatch } = useAppContext();
  const [publishing, setPublishing] = useState(false);

  const publish = useCallback(async () => {
    if (!state.jobId) return;
    setPublishing(true);
    try {
      const data = await publishJob(state.jobId);
      dispatch({
        type: "PATCH",
        payload: { published: true, applyLink: data.apply_link ?? "" },
      });
      toast.success("Job published successfully!");
    } catch (e) {
      toast.error(`Failed to publish: ${extractErrorMessage(e)}`);
    } finally {
      setPublishing(false);
    }
  }, [state.jobId, dispatch]);

  return { publish, publishing };
}
