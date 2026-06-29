"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { Route } from "next";
import type { ReactNode } from "react";
import { BarChart3, DatabaseZap, FileSearch, MessagesSquare, Radar } from "lucide-react";

import { cn } from "@/lib/utils";

const navItems: Array<{ href: Route; label: string; icon: typeof MessagesSquare }> = [
  { href: "/chat", label: "Chat", icon: MessagesSquare },
  { href: "/documents", label: "Documents", icon: FileSearch },
  { href: "/analysis", label: "Analysis", icon: BarChart3 },
  { href: "/admin", label: "Admin", icon: Radar }
];

export function AppShell({ children }: { children: ReactNode }) {
  const pathname = usePathname();

  return (
    <div className="min-h-screen bg-mist text-ink">
      <aside className="fixed inset-y-0 left-0 hidden w-64 border-r border-line bg-white lg:block">
        <div className="flex h-16 items-center gap-3 border-b border-line px-5">
          <div className="flex h-9 w-9 items-center justify-center rounded bg-fern text-white">
            <DatabaseZap size={19} />
          </div>
          <div>
            <div className="text-sm font-semibold">AI Operations Hub</div>
            <div className="text-xs text-ink/55">Agent Platform</div>
          </div>
        </div>
        <nav className="space-y-1 p-3">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = pathname.startsWith(item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "flex h-10 items-center gap-3 rounded px-3 text-sm transition",
                  active ? "bg-fern text-white" : "text-ink/72 hover:bg-mist hover:text-ink"
                )}
              >
                <Icon size={17} />
                {item.label}
              </Link>
            );
          })}
        </nav>
      </aside>
      <main className="lg:pl-64">
        <div className="min-h-screen">{children}</div>
      </main>
    </div>
  );
}
