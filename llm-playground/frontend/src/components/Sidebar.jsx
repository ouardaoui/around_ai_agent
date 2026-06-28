/**
 * components/Sidebar.jsx
 *
 * The right-hand panel containing:
 *   1. Model dropdown
 *   2. LLM parameter sliders
 *   3. ResponseMeta (last response info)
 *   4. Clear conversation button
 *
 * Receives all state and callbacks via props from the page component.
 * This component is "dumb" — it renders and emits events, nothing more.
 */

import React from "react";
import { ParamSlider } from "./ParamSlider";
import { ResponseMeta } from "./ResponseMeta";

// Parameter definitions — label, key, range, step, and explanation
const PARAM_DEFS = [
  {
    key: "temperature",
    label: "Temperature",
    min: 0,
    max: 2,
    step: 0.01,
    description:
      "Controls randomness. 0 = deterministic (always picks the most likely token). 2 = chaotic. Start at 0.7 for balanced output.",
  },
  {
    key: "top_p",
    label: "Top-P (nucleus)",
    min: 0,
    max: 1,
    step: 0.01,
    description:
      "Only sample from the smallest set of tokens whose cumulative probability ≥ top_p. 1.0 = no filtering. Use EITHER temp OR top_p, not both.",
  },
  {
    key: "max_tokens",
    label: "Max Tokens",
    min: 64,
    max: 8192,
    step: 64,
    description:
      "Hard cap on output length. 1 token ≈ 4 characters or ¾ of a word. 1024 is a safe default.",
  },
  {
    key: "frequency_penalty",
    label: "Frequency Penalty",
    min: -2,
    max: 2,
    step: 0.01,
    description:
      "Penalises tokens proportional to how many times they've already appeared. Reduces repetitive phrases. Positive = less repetition.",
  },
  {
    key: "presence_penalty",
    label: "Presence Penalty",
    min: -2,
    max: 2,
    step: 0.01,
    description:
      "Flat penalty for any token that has appeared at all. Encourages topic diversity. Positive = more topic variety.",
  },
];

export function Sidebar({ models, model, onModelChange, llmParams, onParamChange, lastMeta, onClear }) {
  return (
    <aside style={styles.sidebar}>
      <div style={styles.scrollable}>

        {/* ── Model selector ── */}
        <section style={styles.section}>
          <h2 style={styles.sectionTitle}>Model</h2>
          <select
            value={model}
            onChange={(e) => onModelChange(e.target.value)}
            style={styles.select}
          >
            {models.map((m) => (
              <option key={m.id} value={m.id}>
                {m.display_name}
              </option>
            ))}
          </select>
          {models.find((m) => m.id === model) && (
            <p style={styles.modelDesc}>
              {models.find((m) => m.id === model).description}
              {" "}
              <span style={styles.ctxTag}>
                {(models.find((m) => m.id === model).context_window / 1024).toFixed(0)}k ctx
              </span>
            </p>
          )}
        </section>

        {/* ── Parameters ── */}
        <section style={styles.section}>
          <h2 style={styles.sectionTitle}>Parameters</h2>
          {PARAM_DEFS.map((def) => (
            <ParamSlider
              key={def.key}
              label={def.label}
              value={llmParams[def.key]}
              min={def.min}
              max={def.max}
              step={def.step}
              description={def.description}
              onChange={(val) => onParamChange(def.key, val)}
            />
          ))}
        </section>

        {/* ── Response metadata ── */}
        <ResponseMeta meta={lastMeta} />

        {/* ── Clear button ── */}
        <div style={styles.section}>
          <button onClick={onClear} style={styles.clearBtn}>
            Clear conversation
          </button>
        </div>

      </div>
    </aside>
  );
}

const styles = {
  sidebar: {
    width: "320px",
    minWidth: "280px",
    backgroundColor: "#13131f",
    borderLeft: "1px solid #2d2d3f",
    display: "flex",
    flexDirection: "column",
    overflow: "hidden",
  },
  scrollable: {
    overflowY: "auto",
    flex: 1,
  },
  section: {
    padding: "16px",
    borderBottom: "1px solid #2d2d3f",
  },
  sectionTitle: {
    fontSize: "11px",
    fontWeight: "700",
    textTransform: "uppercase",
    letterSpacing: "0.08em",
    color: "#475569",
    margin: "0 0 12px",
  },
  select: {
    width: "100%",
    backgroundColor: "#1e1e2e",
    color: "#e2e8f0",
    border: "1px solid #2d2d3f",
    borderRadius: "6px",
    padding: "8px 10px",
    fontSize: "13px",
    outline: "none",
    cursor: "pointer",
  },
  modelDesc: {
    fontSize: "11px",
    color: "#475569",
    margin: "8px 0 0",
    lineHeight: 1.4,
  },
  ctxTag: {
    backgroundColor: "#1e293b",
    color: "#6366f1",
    padding: "1px 6px",
    borderRadius: "4px",
    fontSize: "10px",
    fontWeight: "700",
  },
  clearBtn: {
    width: "100%",
    backgroundColor: "transparent",
    color: "#64748b",
    border: "1px solid #2d2d3f",
    borderRadius: "6px",
    padding: "8px",
    fontSize: "12px",
    cursor: "pointer",
    transition: "color 0.15s, border-color 0.15s",
  },
};
