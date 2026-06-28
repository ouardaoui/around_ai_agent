/**
 * hooks/useModels.js
 *
 * Fetches the available model list from /chat/models on mount.
 * Separated from useChat so the concerns stay clean:
 *   useModels  → what models exist
 *   useChat    → conversation state
 */

import { useState, useEffect } from "react";
import { fetchModels } from "../services/api";

export function useModels() {
  const [models, setModels] = useState([]);
  const [modelsLoading, setModelsLoading] = useState(true);
  const [modelsError, setModelsError] = useState(null);

  useEffect(() => {
    fetchModels()
      .then(setModels)
      .catch((err) => setModelsError(err.message))
      .finally(() => setModelsLoading(false));
  }, []);

  return { models, modelsLoading, modelsError };
}
