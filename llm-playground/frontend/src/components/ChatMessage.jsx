/**
 * components/ChatMessage.jsx
 *
 * Renders a single message bubble.
 * Receives:  role ("user" | "assistant"), content (string)
 *
 * Design choices:
 *   - User messages are right-aligned, dark background
 *   - Assistant messages are left-aligned, light background
 *   - Whitespace preserved so code blocks in responses look right
 */

import React from "react";

export function ChatMessage({ role, content }) {
  const isUser = role === "user";

  return (
    <div
      style={{
        display: "flex",
        justifyContent: isUser ? "flex-end" : "flex-start",
        marginBottom: "12px",
      }}
    >
      {/* Avatar */}
      {!isUser && (
        <div style={styles.avatar("#6366f1")}>AI</div>
      )}

      {/* Bubble */}
      <div
        style={{
          ...styles.bubble,
          backgroundColor: isUser ? "#6366f1" : "#1e1e2e",
          color: isUser ? "#fff" : "#e2e8f0",
          borderRadius: isUser
            ? "18px 18px 4px 18px"
            : "18px 18px 18px 4px",
          maxWidth: "75%",
        }}
      >
        <pre style={styles.messageText}>{content}</pre>
      </div>

      {/* User avatar */}
      {isUser && (
        <div style={styles.avatar("#334155")}>You</div>
      )}
    </div>
  );
}

const styles = {
  bubble: {
    padding: "12px 16px",
    lineHeight: 1.6,
    fontSize: "14px",
    wordBreak: "break-word",
  },
  messageText: {
    margin: 0,
    fontFamily: "inherit",
    fontSize: "inherit",
    whiteSpace: "pre-wrap",
    wordBreak: "break-word",
  },
  avatar: (bg) => ({
    width: "32px",
    height: "32px",
    borderRadius: "50%",
    backgroundColor: bg,
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    fontSize: "10px",
    fontWeight: "700",
    color: "#fff",
    flexShrink: 0,
    margin: "0 8px",
    alignSelf: "flex-end",
  }),
};
