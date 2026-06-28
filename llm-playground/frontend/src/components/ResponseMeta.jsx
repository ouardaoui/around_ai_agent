/**
 * components/ResponseMeta.jsx
 *
 * Displays metadata about the last LLM response:
 *   - Token counts (input / output / total)
 *   - Estimated cost
 *   - Response latency
 *
 * Receives the `lastMeta` object from useChat.
 * Renders nothing if no response has been received yet.
 */

import React from "react";

export function ResponseMeta({ meta }) {
  if (!meta) return null;

  const { usage, responseTimeMs, estimatedCostUsd, model } = meta;

  return (
    <div style={styles.container}>
      <h3 style={styles.heading}>Last Response</h3>

      <div style={styles.grid}>
        <MetaCard label="Model" value={model} />
        <MetaCard label="Input tokens" value={usage.prompt_tokens.toLocaleString()} />
        <MetaCard label="Output tokens" value={usage.completion_tokens.toLocaleString()} />
        <MetaCard label="Total tokens" value={usage.total_tokens.toLocaleString()} />
        <MetaCard
          label="Latency"
          value={`${responseTimeMs.toFixed(0)} ms`}
          accent={responseTimeMs > 5000}
        />
        <MetaCard
          label="Est. cost"
          value={estimatedCostUsd !== null ? `$${estimatedCostUsd.toFixed(6)}` : "Free ✓"}
          highlight={estimatedCostUsd === null}
        />
      </div>
    </div>
  );
}

function MetaCard({ label, value, accent, highlight }) {
  return (
    <div style={styles.card}>
      <span style={styles.cardLabel}>{label}</span>
      <span
        style={{
          ...styles.cardValue,
          color: highlight ? "#4ade80" : accent ? "#f87171" : "#e2e8f0",
        }}
      >
        {value}
      </span>
    </div>
  );
}

const styles = {
  container: {
    padding: "16px",
    borderTop: "1px solid #2d2d3f",
  },
  heading: {
    fontSize: "11px",
    fontWeight: "700",
    textTransform: "uppercase",
    letterSpacing: "0.08em",
    color: "#475569",
    margin: "0 0 12px",
  },
  grid: {
    display: "grid",
    gridTemplateColumns: "1fr 1fr",
    gap: "8px",
  },
  card: {
    backgroundColor: "#1e1e2e",
    borderRadius: "6px",
    padding: "8px 10px",
    display: "flex",
    flexDirection: "column",
    gap: "2px",
  },
  cardLabel: {
    fontSize: "10px",
    color: "#475569",
    fontWeight: "600",
    textTransform: "uppercase",
    letterSpacing: "0.05em",
  },
  cardValue: {
    fontSize: "13px",
    fontWeight: "700",
    fontVariantNumeric: "tabular-nums",
  },
};
