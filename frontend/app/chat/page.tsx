"use client";

import { FormEvent, useEffect, useRef, useState } from "react";
import { AlertTriangle, Bot, Loader2, Plus, Send, UserRound } from "lucide-react";

import { SectionHeader } from "@/components/SectionHeader";
import { ToolCallTimeline } from "@/components/ToolCallTimeline";
import { api } from "@/lib/api";
import type { Conversation, Message, ToolCall } from "@/types/api";

type ChatMessage = Message & {
  tool_calls?: ToolCall[];
  sources?: Array<Record<string, unknown>>;
};

export default function ChatPage() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [conversationId, setConversationId] = useState<string | undefined>();
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [status, setStatus] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    // Load the sidebar once when the chat page first appears.
    api.conversations().then(setConversations).catch(console.error);
  }, []);

  useEffect(() => {
    // Keep the newest message visible after sends, replies, or status changes.
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, status]);

  async function openConversation(id: string) {
    const detail = await api.conversation(id);
    setConversationId(id);
    setMessages(detail.messages);
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    const message = input.trim();
    if (!message || status) return;

    // Add the user's message immediately so the UI feels responsive while the
    // backend agent decides whether to call SQL, RAG, or analysis tools.
    setInput("");
    setError(null);
    setStatus("Thinking...");
    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: message,
      created_at: new Date().toISOString()
    };
    setMessages((current) => [...current, userMessage]);

    try {
      const response = await api.chat(message, conversationId);
      setConversationId(response.conversation_id);
      setMessages((current) => [
        ...current,
        {
          id: response.message_id,
          role: "assistant",
          content: response.answer,
          created_at: new Date().toISOString(),
          tool_calls: response.tool_calls,
          sources: response.sources
        }
      ]);
      setConversations(await api.conversations());
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "The agent could not complete this request."
      );
    } finally {
      setStatus(null);
    }
  }

  return (
    <div className="flex min-h-screen flex-col">
      <SectionHeader
        title="Chat"
        subtitle="Ask operations questions, query SQL data, search documents, or trigger analysis tools."
        action={
          <button
            className="inline-flex h-9 items-center gap-2 rounded bg-ink px-3 text-sm font-medium text-white"
            onClick={() => {
              setConversationId(undefined);
              setMessages([]);
            }}
          >
            <Plus size={16} />
            New
          </button>
        }
      />
      <div className="grid min-h-0 flex-1 grid-cols-1 lg:grid-cols-[280px_1fr]">
        <aside className="hidden border-r border-line bg-white lg:block">
          <div className="px-4 py-3 text-xs font-semibold uppercase text-ink/45">Conversations</div>
          <div className="space-y-1 px-3">
            {conversations.map((conversation) => (
              <button
                key={conversation.id}
                onClick={() => openConversation(conversation.id)}
                className="block w-full rounded px-3 py-2 text-left text-sm text-ink/75 hover:bg-mist"
              >
                <span className="line-clamp-2">{conversation.title}</span>
              </button>
            ))}
          </div>
        </aside>
        <section className="flex min-h-[calc(100vh-73px)] flex-col">
          <div className="scrollbar-thin flex-1 space-y-5 overflow-y-auto px-4 py-5 md:px-8">
            {messages.length === 0 ? (
              <div className="mx-auto mt-16 max-w-2xl text-center">
                <h2 className="text-2xl font-semibold">AI Operations Hub</h2>
                <p className="mt-2 text-sm text-ink/60">
                  Try “What are the top delayed shipments?” or upload documents and ask for cited answers.
                </p>
              </div>
            ) : null}
            {messages.map((message) => (
              <article key={message.id} className="mx-auto flex max-w-4xl gap-3">
                <div className="mt-1 flex h-8 w-8 shrink-0 items-center justify-center rounded bg-white text-ink shadow-soft">
                  {message.role === "user" ? <UserRound size={16} /> : <Bot size={16} />}
                </div>
                <div className="min-w-0 flex-1">
                  <div className="whitespace-pre-wrap rounded border border-line bg-white p-4 text-sm leading-6">
                    {message.content}
                  </div>
                  <ToolCallTimeline toolCalls={message.tool_calls ?? []} />
                  {message.sources?.length ? (
                    <div className="mt-3 rounded border border-line bg-white p-3 text-xs text-ink/65">
                      <div className="mb-2 font-semibold text-ink">Sources</div>
                      {message.sources.map((source, index) => (
                        <div key={index} className="border-t border-line py-2 first:border-t-0">
                          {String(source.source_label ?? source.chunk_id ?? "source")}
                        </div>
                      ))}
                    </div>
                  ) : null}
                </div>
              </article>
            ))}
            {status ? (
              <div className="mx-auto flex max-w-4xl items-center gap-2 text-sm text-ink/60">
                <Loader2 className="animate-spin" size={16} />
                {status}
              </div>
            ) : null}
            {error ? (
              <div className="mx-auto flex max-w-4xl gap-2 rounded border border-coral/35 bg-white p-3 text-sm text-coral">
                <AlertTriangle className="mt-0.5 shrink-0" size={16} />
                <span>{error}</span>
              </div>
            ) : null}
            <div ref={bottomRef} />
          </div>
          <form onSubmit={submit} className="border-t border-line bg-white p-4">
            <div className="mx-auto flex max-w-4xl gap-2">
              <textarea
                value={input}
                onChange={(event) => setInput(event.target.value)}
                placeholder="Ask about shipments, inventory, documents, or uploaded CSVs..."
                className="min-h-12 flex-1 resize-none rounded border border-line px-3 py-3 text-sm outline-none focus:border-fern"
              />
              <button className="h-12 w-12 rounded bg-fern text-white" aria-label="Send message">
                <Send className="mx-auto" size={18} />
              </button>
            </div>
          </form>
        </section>
      </div>
    </div>
  );
}
