import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";

/**
 * index.js
 *
 * Entry point. Creates the React root and mounts App.
 * No global CSS imports — all styles are inline (CSS-in-JS) for portability.
 *
 * The keyframe animation for loading dots is injected here as a style tag
 * since inline styles can't handle @keyframes.
 */

const style = document.createElement("style");
style.textContent = `
  * { box-sizing: border-box; }
  body { margin: 0; padding: 0; background: #0d0d1a; }
  @keyframes pulse {
    0%, 100% { opacity: 0.3; transform: scale(0.8); }
    50% { opacity: 1; transform: scale(1); }
  }
  /* Stagger the three loading dots */
  span[style*="pulse"]:nth-child(2) { animation-delay: 0.2s; }
  span[style*="pulse"]:nth-child(3) { animation-delay: 0.4s; }

  /* Scrollbar styling */
  ::-webkit-scrollbar { width: 6px; }
  ::-webkit-scrollbar-track { background: transparent; }
  ::-webkit-scrollbar-thumb { background: #2d2d3f; border-radius: 3px; }

  /* Select element reset */
  select { appearance: none; -webkit-appearance: none; }
`;
document.head.appendChild(style);

const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(<App />);
