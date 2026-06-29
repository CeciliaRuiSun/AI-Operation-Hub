# AI Operations Hub Architecture

```mermaid
flowchart LR
  User["Operations User"] --> UI["Next.js Dashboard"]
  UI --> API["FastAPI API"]
  API --> Agent["ReAct Agent Orchestrator"]
  Agent --> Registry["Tool Registry"]
  Registry --> SQL["SQL Tool"]
  Registry --> RAG["Document Search Tool"]
  Registry --> Python["Python Analysis Tool"]
  SQL --> PG["PostgreSQL Supply Chain Tables"]
  RAG --> Vector["pgvector Document Chunks"]
  Python --> Sandbox["Sandboxed Python Runtime"]
  Agent --> OpenAI["OpenAI Responses API"]
  RAG --> Embeddings["OpenAI Embeddings"]
  API --> Traces["agent_runs Observability"]
```

## Boundaries

- `app/api/routes` owns HTTP transport and request validation.
- `app/agents` owns model orchestration and tool-calling flow.
- `app/tools` exposes centrally registered tool contracts with JSON schemas.
- `app/services` contains reusable IO, OpenAI, document, analysis, and conversation logic.
- `app/models` contains persistence models.
- `app/observability` records agent traces, tool calls, latency, tokens, and errors.

## Agent Flow

1. The user sends a message from `/chat`.
2. FastAPI persists the user message and starts an `agent_runs` trace.
3. The ReAct orchestrator asks the Context Manager for bounded conversation context.
4. The OpenAI service asks the Model Router which model to use for the task.
5. The OpenAI service records token usage through the Token Tracker.
6. If the model emits tool calls, the Tool Registry executes each selected tool.
7. Tool outputs are sent back to the model for a final answer.
8. The assistant response, tool metadata, token usage, cost, and trace metrics are stored.

## Infrastructure Components

- `ContextManager` owns context assembly and currently uses `RecentMessagesStrategy`.
- `ModelRouter` maps task categories such as chat, reasoning, extraction, classification, and embedding to configured models.
- `TokenTracker` normalizes per-request token usage and cost, then attaches it to the active trace for persistence.
- `CacheManager` returns a cache implementation behind `BaseCache`; the default is process-local memory cache, with `NullCache` available when disabled.

These components are intentionally small seams for future prompt compression, summarization, semantic cache, multi-provider routing, cost dashboards, and evaluation workflows.
