/**
 * hooks/useChat.js
 *
 * Custom hook that owns ALL chat state and logic.
 *
 * WHY a custom hook?
 *   The page component should just render UI. Putting state + effects here
 *   keeps the component clean and makes the logic reusable and testable.
 *
 * This hook manages:
 *   - conversation history (messages[])
 *   - LLM parameters (temperature, top_p, etc.)
 *   - selected model
 *   - loading / error state
 *   - the last response's metadata (tokens, latency, cost)
 */

import { useState, useCallback } from "react";
import { sendChatMessage } from "../services/api";

// Default inference parameters shown on first load
const DEFAULT_PARAMS = {
  temperature: 0.7,
  top_p: 1.0,
  max_tokens: 1024,
  frequency_penalty: 0.0,
  presence_penalty: 0.0,
};

export function useChat(initialModel = "llama-3.1-8b-instant") {
  const [messages, setMessages] = useState([]);
  const [llmParams, setLlmParams] = useState(DEFAULT_PARAMS);
  const [model, setModel] = useState(initialModel);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [lastMeta, setLastMeta] = useState(null); // token usage + latency

  /**
   * Send a user message.
   * Appends it to history, calls the API, appends the reply.
   */
  const sendMessage = useCallback(
    async (userText) => {
      if (!userText.trim() || isLoading) return;

      // Optimistically add the user's message to the UI
      const userMessage = { role: "user", content: userText.trim() };
      const nextMessages = [...messages, userMessage];
      setMessages(nextMessages);
      setIsLoading(true);
      setError(null);

      try {
        const response = await sendChatMessage({
          model,
          messages: nextMessages,
          llmParams,
        });

        // Append the assistant's reply
        setMessages((prev) => [
          ...prev,
          { role: "assistant", content: response.content },
        ]);

        // Save metadata for the sidebar display
        setLastMeta({
          usage: response.usage,
          responseTimeMs: response.response_time_ms,
          estimatedCostUsd: response.estimated_cost_usd,
          model: response.model,
        });
      } catch (err) {
        setError(err.message);
        // Remove the user message we optimistically added, so they can retry
        setMessages(messages);
      } finally {
        setIsLoading(false);
      }
    },
    [messages, model, llmParams, isLoading]
  );

  /** Update a single LLM param by key */
  const updateParam = useCallback((key, value) => {
    setLlmParams((prev) => ({ ...prev, [key]: value }));
  }, []);

  /** Wipe the conversation */
  const clearHistory = useCallback(() => {
    setMessages([]);
    setLastMeta(null);
    setError(null);
  }, []);

  return {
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
  };
}
