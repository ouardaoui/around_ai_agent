/**
 * pages/Playground.jsx
 *
 * The main page. Composes all components together.
 * All state comes from hooks; this file just wires them up.
 *
 * Layout:
 *   ┌─────────────────────────┬──────────────┐
 *   │  Chat area              │  Sidebar     │
 *   │  ┌─────────────────┐    │  - Model     │
 *   │  │ message bubbles │    │  - Params    │
 *   │  └─────────────────┘    │  - Meta      │
 *   │  ┌─────────────────┐    │              │
 *   │  │ input + send    │    │              │
 *   │  └─────────────────┘    │              │
 *   └─────────────────────────┴──────────────┘
 */

import React, { useEffect, useRef } from "react";
import { useChat } from "../hooks/useChat";
import { useModels } from "../hooks/useModels";
import { ChatMessage } from "../components/ChatMessage";
import { ChatInput } from "../components/ChatInput";
import { Sidebar } from "../components/Sidebar";

export function Playground() {
  const { models, modelsLoading } = useModels();

  const {
    messages,
    llmParams,
    model,
    isLoading,
    error,
    lastMeta,
    setModel,
    sendMessage,
    updateParam,
    clearHistory,
  } = useChat(models[0]?.id || "llama3-8b-8192");

  // Auto-scroll to the latest message
  const bottomRef = useRef(null);
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  return (
    <div style={styles.root}>

      {/* ── Header ── */}
      <header style={styles.header}>
        <span style={styles.logo}>⚡ LLM Playground</span>
        <span style={styles.headerSub}>Powered by Groq — free tier</span>
      </header>

      <div style={styles.body}>

        {/* ── Chat area ── */}
        <main style={styles.main}>

          {/* Message list */}
          <div style={styles.messageList}>
            {messages.length === 0 && !isLoading && (
              <div style={styles.empty}>
                <p style={styles.emptyTitle}>Start a conversation</p>
                <p style={styles.emptyHint}>
                  Adjust the parameters on the right, pick a model, and send a message.
                </p>
              </div>
            )}

            {messages.map((msg, i) => (
              <ChatMessage key={i} role={msg.role} content={msg.content} />
            ))}

            {/* Loading indicator */}
            {isLoading && (
              <div style={styles.loading}>
                <span style={styles.dot} />
                <span style={styles.dot} />
                <span style={styles.dot} />
              </div>
            )}

            {/* Error display */}
            {error && (
              <div style={styles.error}>
                <strong>Error:</strong> {error}
              </div>
            )}

            <div ref={bottomRef} />
          </div>

          {/* Input bar */}
          <ChatInput onSend={sendMessage} isLoading={isLoading} />
        </main>

        {/* ── Sidebar ── */}
        {!modelsLoading && (
          <Sidebar
            models={models}
            model={model}
            onModelChange={setModel}
            llmParams={llmParams}
            onParamChange={updateParam}
            lastMeta={lastMeta}
            onClear={clearHistory}
          />
        )}
      </div>
    </div>
  );
}

const styles = {
  root: {
    height: "100vh",
    display: "flex",
    flexDirection: "column",
    backgroundColor: "#0d0d1a",
    color: "#e2e8f0",
    fontFamily: "'Inter', 'Segoe UI', system-ui, sans-serif",
    overflow: "hidden",
  },
  header: {
    height: "52px",
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
    padding: "0 20px",
    borderBottom: "1px solid #2d2d3f",
    backgroundColor: "#13131f",
    flexShrink: 0,
  },
  logo: {
    fontSize: "16px",
    fontWeight: "700",
    color: "#e2e8f0",
    letterSpacing: "-0.02em",
  },
  headerSub: {
    fontSize: "12px",
    color: "#475569",
  },
  body: {
    flex: 1,
    display: "flex",
    overflow: "hidden",
  },
  main: {
    flex: 1,
    display: "flex",
    flexDirection: "column",
    overflow: "hidden",
  },
  messageList: {
    flex: 1,
    overflowY: "auto",
    padding: "20px",
  },
  empty: {
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    justifyContent: "center",
    height: "100%",
    gap: "8px",
    opacity: 0.5,
  },
  emptyTitle: {
    fontSize: "18px",
    fontWeight: "600",
    margin: 0,
    color: "#94a3b8",
  },
  emptyHint: {
    fontSize: "13px",
    margin: 0,
    color: "#475569",
    textAlign: "center",
    maxWidth: "320px",
  },
  loading: {
    display: "flex",
    gap: "6px",
    padding: "12px 16px",
    alignItems: "center",
  },
  dot: {
    width: "8px",
    height: "8px",
    borderRadius: "50%",
    backgroundColor: "#6366f1",
    animation: "pulse 1.2s ease-in-out infinite",
  },
  error: {
    backgroundColor: "#2d1515",
    border: "1px solid #7f1d1d",
    color: "#fca5a5",
    borderRadius: "8px",
    padding: "12px 16px",
    fontSize: "13px",
    margin: "8px 0",
  },
};
