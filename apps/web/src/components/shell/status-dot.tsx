import { cn } from "@/lib/utils";

type Status = "ok" | "warn" | "error" | "loading";

const styles: Record<Status, string> = {
  ok: "bg-emerald-400",
  warn: "bg-amber-400",
  error: "bg-red-400",
  loading: "bg-muted-foreground",
};

export function StatusDot({ status, label }: { status: Status; label?: string }) {
  return (
    <span className="inline-flex items-center gap-2">
      <span className="relative flex h-2 w-2">
        {status === "ok" && (
          <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400/60" />
        )}
        <span className={cn("relative inline-flex h-2 w-2 rounded-full", styles[status])} />
      </span>
      {label ? <span className="text-xs text-muted-foreground">{label}</span> : null}
    </span>
  );
}
