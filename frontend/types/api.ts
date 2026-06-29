export type Conversation = {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
};

export type Message = {
  id: string;
  role: "user" | "assistant" | string;
  content: string;
  created_at: string;
};

export type ConversationDetail = Conversation & {
  messages: Message[];
};

export type ToolCall = {
  name: string;
  arguments: Record<string, unknown>;
  result_preview?: string;
  latency_ms?: number;
};

export type ChatResponse = {
  conversation_id: string;
  message_id: string;
  answer: string;
  tool_calls: ToolCall[];
  sources: Array<Record<string, unknown>>;
};

export type DocumentRecord = {
  id: string;
  filename: string;
  content_type: string;
  status: "pending" | "indexing" | "ready" | string;
  created_at: string;
};

export type AnalysisFile = {
  id: string;
  filename: string;
  row_count: number;
  column_count: number;
  created_at: string;
};

export type AnalysisResult = {
  answer: string;
  statistics: Record<string, unknown>;
  charts: string[];
  code: string;
};

export type AgentRun = {
  id: string;
  conversation_id?: string | null;
  user_id?: string | null;
  agent_name: string;
  user_query: string;
  model: string;
  tool_calls: ToolCall[];
  token_usage: Array<Record<string, unknown>>;
  execution_time_ms: number;
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  estimated_cost: number;
  error?: string;
  created_at: string;
};
