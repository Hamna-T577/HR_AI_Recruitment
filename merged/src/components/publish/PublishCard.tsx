import { Rocket, Info } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { usePublish } from "@/hooks/usePublish";

export function PublishCard() {
  const { publish, publishing } = usePublish();

  return (
    <Card className="p-1">
      <CardContent className="pt-4">
        <h3 className="flex items-center gap-2 font-display text-lg font-semibold text-ink">
          <Rocket className="h-5 w-5 text-brand-500" />
          Publish Job
        </h3>
        <div className="mt-3 flex items-start gap-2 rounded-xl bg-brand-50 px-3.5 py-3 text-sm text-brand-700">
          <Info className="mt-0.5 h-4 w-4 shrink-0" />
          Once published, candidates can apply using the generated link.
        </div>
        <Button variant="brand" className="mt-4 w-full" loading={publishing} onClick={publish}>
          <Rocket className="h-4 w-4" />
          Publish Job
        </Button>
      </CardContent>
    </Card>
  );
}
