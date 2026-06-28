/**
 * components/ChatInput.jsx
 *
 * Text area + Send button. Handles:
 *   - Enter to send (Shift+Enter = newline)
 *   - Disabled state while loading
 *   - Auto-resize is a future enhancement; keeping it simple for now
 */

import React, { useState } from "react";

export function ChatInput({ onSend, isLoading }) {
  const [text, setText] = useState("");

  const handleSend = () => {
    if (!text.trim() || isLoading) return;
    onSend(text);
    setText("");
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div style={styles.container}>
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Type a message… (Enter to send, Shift+Enter for newline)"
        disabled={isLoading}
        rows={3}
        style={styles.textarea}
      />
      <button
        onClick={handleSend}
        disabled={isLoading || !text.trim()}
        style={{
          ...styles.button,
          opacity: isLoading || !text.trim() ? 0.5 : 1,
          cursor: isLoading || !text.trim() ? "not-allowed" : "pointer",
        }}
      >
        {isLoading ? "…" : "Send"}
      </button>
    </div>
  );
}

const styles = {
  container: {
    display: "flex",
    gap: "8px",
    padding: "16px",
    borderTop: "1px solid #2d2d3f",
    backgroundColor: "#13131f",
  },
  textarea: {
    flex: 1,
    backgroundColor: "#1e1e2e",
    color: "#e2e8f0",
    border: "1px solid #2d2d3f",
    borderRadius: "8px",
    padding: "10px 14px",
    fontSize: "14px",
    fontFamily: "inherit",
    resize: "none",
    outline: "none",
    lineHeight: 1.5,
  },
  button: {
    backgroundColor: "#6366f1",
    color: "#fff",
    border: "none",
    borderRadius: "8px",
    padding: "0 20px",
    fontSize: "14px",
    fontWeight: "600",
    alignSelf: "flex-end",
    height: "42px",
    minWidth: "72px",
    transition: "background 0.15s",
  },
};
