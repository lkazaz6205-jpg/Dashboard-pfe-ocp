import clsx from "clsx";

export function AlertBadge({ severity }: { severity: "CRITIQUE" | "WARNING" | "NORMAL" }) {
  return (
    <span
      className={clsx(
        "px-2 py-1 text-xs rounded-full border",
        severity === "CRITIQUE" && "text-critical border-critical bg-red-500/10",
        severity === "WARNING" && "text-warning border-warning bg-amber-500/10",
        severity === "NORMAL" && "text-ok border-ok bg-green-500/10"
      )}
    >
      {severity}
    </span>
  );
}

