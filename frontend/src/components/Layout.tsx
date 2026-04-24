import { PropsWithChildren } from "react";
import { Sidebar } from "./Sidebar";
import { Topbar } from "./Topbar";

export function Layout({ children }: PropsWithChildren) {
  return (
    <div className="min-h-screen text-[var(--text)] flex">
      <Sidebar />
      <main className="flex-1 p-4 space-y-4">
        <Topbar />
        {children}
      </main>
    </div>
  );
}

