"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";
import { api } from "@/lib/api";
import type { ChatMessage } from "@/lib/types";
import { ChatActions } from "./ChatActions";

// Local ids only key the list; crypto.randomUUID is unavailable over plain HTTP on non-localhost hosts.
let nextLocalId = 0;

const localMessage = (role: ChatMessage["role"], content: string, actions: ChatMessage["actions"] = null): ChatMessage => ({
  id: `local-${nextLocalId++}`,
  role,
  content,
  actions,
  created_at: new Date().toISOString(),
});

/** AI assistant sidebar: history, input, loading state and inline action results. */
export function ChatPanel({ onActions, onCollapse }: { onActions: () => void; onCollapse: () => void }) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    api.chatHistory().then(setMessages).catch(console.error);
  }, []);

  useEffect(() => {
    endRef.current?.scrollIntoView?.({ block: "end" });
  }, [messages, loading]);

  const send = async (e: FormEvent) => {
    e.preventDefault();
    const text = input.trim();
    if (!text || loading) return;
    setInput("");
    setError(null);
    setMessages((m) => [...m, localMessage("user", text)]);
    setLoading(true);
    try {
      const reply = await api.chat(text);
      setMessages((m) => [...m, localMessage("assistant", reply.message, reply.actions)]);
      if (reply.actions.length) onActions();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <aside className="flex min-h-0 flex-col border-l border-line bg-panel">
      <div className="flex items-center justify-between border-b border-line px-3 py-1.5">
        <h2 className="text-sm font-medium">Assistant</h2>
        <button data-testid="chat-toggle" onClick={onCollapse} aria-label="Hide assistant" className="text-muted hover:text-text">
          ⟩
        </button>
      </div>
      <div className="min-h-0 flex-1 space-y-3 overflow-y-auto p-3">
        {messages.length === 0 && !loading && (
          <p className="text-sm text-muted">Ask about your portfolio, or tell me to trade, e.g. “buy 5 NVDA”.</p>
        )}
        {messages.map((m) => (
          <Message key={m.id} message={m} />
        ))}
        {loading && (
          <p data-testid="chat-loading" className="text-sm text-muted">
            <span className="animate-pulse">Thinking…</span>
          </p>
        )}
        {error && <p className="text-sm text-down">{error}</p>}
        <div ref={endRef} />
      </div>
      <form onSubmit={send} className="flex gap-2 border-t border-line p-2">
        <input
          data-testid="chat-input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Message FinAlly"
          aria-label="Message"
          className="min-w-0 flex-1 border border-line bg-ink px-2 py-1.5 text-sm placeholder:text-muted"
        />
        <button data-testid="chat-send" type="submit" disabled={loading || !input.trim()}
          className="bg-secondary px-4 text-sm font-medium text-white hover:brightness-125 disabled:opacity-40">
          Send
        </button>
      </form>
    </aside>
  );
}

function Message({ message }: { message: ChatMessage }) {
  const mine = message.role === "user";
  return (
    <div data-testid="chat-message" data-role={message.role} className={mine ? "ml-8" : "mr-4"}>
      <div className={`whitespace-pre-wrap px-3 py-2 text-sm ${mine ? "bg-raised text-text" : "border-l-2 border-primary text-text"}`}>
        {message.content}
      </div>
      {message.actions && message.actions.length > 0 && <ChatActions actions={message.actions} />}
    </div>
  );
}
