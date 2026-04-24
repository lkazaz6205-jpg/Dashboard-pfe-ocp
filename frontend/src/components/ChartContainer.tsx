import { PropsWithChildren } from "react";

export function ChartContainer({ title, children }: PropsWithChildren<{ title: string }>) {
  return (
    <div className="panel p-4">
      <h3 className="text-xs uppercase tracking-widest text-slate-400 mb-3">{title}</h3>
      <div className="h-64">{children}</div>
    </div>
  );
}

