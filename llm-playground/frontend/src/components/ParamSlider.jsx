/**
 * components/ParamSlider.jsx
 *
 * Reusable slider control for LLM parameters.
 * Shows label, current value, range [min, max], and a description tooltip.
 *
 * Each parameter has a different step size:
 *   temperature / top_p / penalties  →  0.01
 *   max_tokens                        →  1  (integer)
 */

import React from "react";

export function ParamSlider({ label, value, min, max, step, onChange, description }) {
  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <span style={styles.label} title={description}>{label} ⓘ</span>
        <span style={styles.value}>{value}</span>
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => {
          const parsed = step < 1 ? parseFloat(e.target.value) : parseInt(e.target.value, 10);
          onChange(parsed);
        }}
        style={styles.slider}
      />
      <div style={styles.rangeLabels}>
        <span>{min}</span>
        <span>{max}</span>
      </div>
      {description && (
        <p style={styles.description}>{description}</p>
      )}
    </div>
  );
}

const styles = {
  container: {
    marginBottom: "20px",
  },
  header: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: "6px",
  },
  label: {
    fontSize: "12px",
    fontWeight: "600",
    color: "#94a3b8",
    textTransform: "uppercase",
    letterSpacing: "0.05em",
    cursor: "help",
  },
  value: {
    fontSize: "13px",
    fontWeight: "700",
    color: "#6366f1",
    fontVariantNumeric: "tabular-nums",
  },
  slider: {
    width: "100%",
    accentColor: "#6366f1",
    cursor: "pointer",
  },
  rangeLabels: {
    display: "flex",
    justifyContent: "space-between",
    fontSize: "10px",
    color: "#475569",
    marginTop: "2px",
  },
  description: {
    fontSize: "11px",
    color: "#475569",
    margin: "4px 0 0",
    lineHeight: 1.4,
  },
};
