"use client";

import { useEffect, useState } from "react";
import { AlertTriangle, RefreshCw, Timer } from "lucide-react";

import { SectionHeader } from "@/components/SectionHeader";
import { api } from "@/lib/api";
import type { AgentRun } from "@/types/api";

export default function AdminPage() {
  const [runs, setRuns] = useState<AgentRun[]>([]);

  async function load() {
    setRuns(await api.agentRuns());
  }

  useEffect(() => {
    load().catch(console.error);
  }, []);

  return (
    <div>
      <SectionHeader
        title="Admin"
        subtitle="Review agent traces, tool calls, latency, token usage, and errors."
        action={
          <button onClick={load} className="h-9 w-9 rounded border border-line bg-white" aria-label="Refresh">
            <RefreshCw className="mx-auto" size={16} />
          </button>
        }
      />
      <section className="p-5">
        <div className="grid gap-4 md:grid-cols-4">
          <Metric label="Runs" value={runs.length.toString()} />
          <Metric
            label="Cost"
            value={`$${runs.reduce((sum, run) => sum + (run.estimated_cost ?? 0), 0).toFixed(4)}`}
          />
          <Metric
            label="Avg Latency"
            value={
              runs.length
                ? `${Math.round(runs.reduce((sum, run) => sum + run.execution_time_ms, 0) / runs.length)} ms`
                : "0 ms"
            }
          />
          <Metric label="Errors" value={runs.filter((run) => run.error).length.toString()} />
        </div>
        <div className="mt-5 overflow-hidden rounded border border-line bg-white">
          <table className="w-full min-w-[950px] border-collapse text-left text-sm">
            <thead className="bg-mist text-xs uppercase text-ink/50">
              <tr>
                <th className="px-4 py-3">Time</th>
                <th className="px-4 py-3">Query</th>
                <th className="px-4 py-3">Model</th>
                <th className="px-4 py-3">Agent</th>
                <th className="px-4 py-3">Tools</th>
                <th className="px-4 py-3">Latency</th>
                <th className="px-4 py-3">Tokens</th>
                <th className="px-4 py-3">Cost</th>
                <th className="px-4 py-3">Error</th>
              </tr>
            </thead>
            <tbody>
              {runs.map((run) => (
                <tr key={run.id} className="border-t border-line align-top">
                  <td className="whitespace-nowrap px-4 py-3 text-ink/60">
                    {new Date(run.created_at).toLocaleString()}
                  </td>
                  <td className="max-w-sm px-4 py-3">
                    <span className="line-clamp-3">{run.user_query}</span>
                  </td>
                  <td className="px-4 py-3 text-ink/65">{run.model}</td>
                  <td className="px-4 py-3 text-ink/65">{run.agent_name}</td>
                  <td className="px-4 py-3 text-ink/65">
                    {run.tool_calls.map((tool, index) => (
                      <div key={index}>{tool.name}</div>
                    ))}
                  </td>
                  <td className="px-4 py-3">
                    <span className="inline-flex items-center gap-1">
                      <Timer size={14} />
                      {run.execution_time_ms} ms
                    </span>
                  </td>
                  <td className="px-4 py-3 text-ink/65">
                    {run.total_tokens ?? run.prompt_tokens + run.completion_tokens}
                  </td>
                  <td className="px-4 py-3 text-ink/65">
                    ${(run.estimated_cost ?? 0).toFixed(6)}
                  </td>
                  <td className="px-4 py-3 text-coral">
                    {run.error ? (
                      <span className="inline-flex items-center gap-1">
                        <AlertTriangle size={14} />
                        {run.error}
                      </span>
                    ) : (
                      "None"
                    )}
                  </td>
                </tr>
              ))}
              {runs.length === 0 ? (
                <tr>
                  <td colSpan={9} className="px-4 py-8 text-center text-ink/55">
                    No agent runs recorded yet.
                  </td>
                </tr>
              ) : null}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded border border-line bg-white p-4">
      <div className="text-xs font-semibold uppercase text-ink/45">{label}</div>
      <div className="mt-2 text-2xl font-semibold">{value}</div>
    </div>
  );
}
