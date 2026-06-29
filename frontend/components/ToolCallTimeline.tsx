import { CheckCircle2, Clock3, Wrench } from "lucide-react";

import type { ToolCall } from "@/types/api";

export function ToolCallTimeline({ toolCalls }: { toolCalls: ToolCall[] }) {
  if (toolCalls.length === 0) {
    return null;
  }

  return (
    <div className="mt-3 space-y-2 border-l-2 border-line pl-3">
      {toolCalls.map((call, index) => (
        <div key={`${call.name}-${index}`} className="rounded border border-line bg-white p-3">
          <div className="flex items-center justify-between gap-3">
            <div className="flex items-center gap-2 text-sm font-medium">
              <Wrench size={15} className="text-fern" />
              {call.name}
            </div>
            <div className="flex items-center gap-1 text-xs text-ink/55">
              <Clock3 size={13} />
              {call.latency_ms ? `${call.latency_ms} ms` : "queued"}
            </div>
          </div>
          <pre className="mt-2 max-h-28 overflow-auto whitespace-pre-wrap rounded bg-mist p-2 text-xs text-ink/70">
            {JSON.stringify(call.arguments, null, 2)}
          </pre>
          {call.result_preview ? (
            <div className="mt-2 flex gap-2 text-xs text-ink/70">
              <CheckCircle2 size={14} className="mt-0.5 shrink-0 text-gold" />
              <span className="line-clamp-3">{call.result_preview}</span>
            </div>
          ) : null}
        </div>
      ))}
    </div>
  );
}

