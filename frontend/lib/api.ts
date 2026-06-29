import type {
  AgentRun,
  AnalysisFile,
  AnalysisResult,
  ChatResponse,
  Conversation,
  ConversationDetail,
  DocumentRecord
} from "@/types/api";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

// One small request helper keeps error parsing and headers consistent for all pages.
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      ...(init?.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
      ...init?.headers
    },
    cache: "no-store"
  });
  if (!response.ok) {
    const body = await response.text();
    try {
      const payload = JSON.parse(body) as { detail?: string };
      throw new Error(payload.detail ?? `Request failed with status ${response.status}`);
    } catch (error) {
      if (error instanceof SyntaxError) {
        throw new Error(body || `Request failed with status ${response.status}`);
      }
      throw error;
    }
  }
  return response.json() as Promise<T>;
}

// Typed frontend wrapper around the FastAPI routes.
export const api = {
  conversations: () => request<Conversation[]>("/conversations"),
  conversation: (id: string) => request<ConversationDetail>(`/conversations/${id}`),
  chat: (message: string, conversationId?: string) =>
    request<ChatResponse>("/chat", {
      method: "POST",
      body: JSON.stringify({ message, conversation_id: conversationId })
    }),
  documents: () => request<DocumentRecord[]>("/documents"),
  uploadDocument: (formData: FormData) =>
    request<DocumentRecord>("/documents/upload", { method: "POST", body: formData }),
  uploadCsv: (formData: FormData) =>
    request<AnalysisFile>("/analysis/upload", { method: "POST", body: formData }),
  runAnalysis: (fileId: string, question: string) =>
    request<AnalysisResult>("/analysis/run", {
      method: "POST",
      body: JSON.stringify({ file_id: fileId, question })
    }),
  agentRuns: () => request<AgentRun[]>("/agent-runs")
};

export { API_BASE_URL };
