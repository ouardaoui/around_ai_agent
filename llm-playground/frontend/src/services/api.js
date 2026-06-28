/**
 * services/api.js
 *
 * All HTTP calls to the FastAPI backend live here.
 *
 * WHY a service file?
 *   Components should not know about URLs, headers, or error shapes.
 *   If the API changes, you update this file — not every component.
 *
 * We use the native fetch() API (no axios) to keep the dependency list small
 * and because fetch is now excellent in modern browsers.
 */

const BASE_URL = process.env.REACT_APP_API_URL || "http://localhost:8000";

/**
 * Fetch available models from the backend.
 * @returns {Promise<Array>} Array of model objects
 */
export async function fetchModels() {
  const res = await fetch(`${BASE_URL}/chat/models`);
  if (!res.ok) {
    throw new Error(`Failed to fetch models: ${res.status}`);
  }
  const data = await res.json();
  return data.models;
}

/**
 * Send a chat message to the backend.
 *
 * @param {Object} params
 * @param {string} params.model       - Model ID string
 * @param {Array}  params.messages    - Full conversation history
 * @param {Object} params.llmParams   - Inference parameters
 * @returns {Promise<Object>}         - ChatResponse from the server
 */
export async function sendChatMessage({ model, messages, llmParams }) {
  const res = await fetch(`${BASE_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      model,
      messages,
      params: llmParams,
    }),
  });

  // Always parse the body — even errors have a JSON body from FastAPI
  const data = await res.json();

  if (!res.ok) {
    // FastAPI wraps errors as { detail: "..." }
    throw new Error(data.detail || `Request failed: ${res.status}`);
  }

  return data;
}
