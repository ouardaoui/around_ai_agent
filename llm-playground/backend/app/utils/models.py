"""
utils/models.py

A static catalog of models available via Groq's free tier.
Keeping this here (not in config, not in routes) means:
  - Routes just import MODEL_CATALOG
  - Adding a new model = one line here, nothing else changes
  - Cost estimation lives in one place

Groq's free tier (as of 2024) has no per-token charge, so cost = 0.
If you later switch to a paid provider, fill in the USD values.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ModelInfo:
    id: str               # provider's model string
    display_name: str     # shown in the UI dropdown
    context_window: int   # max tokens the model can see (input + output)
    cost_per_1k_input: float   # USD, 0 if free
    cost_per_1k_output: float  # USD, 0 if free
    description: str


MODEL_CATALOG: dict[str, ModelInfo] = {
    "llama-3.1-8b-instant": ModelInfo(
        id="llama-3.1-8b-instant",
        display_name="Llama 3.1 8B Instant",
        context_window=131072,
        cost_per_1k_input=0.0,
        cost_per_1k_output=0.0,
        description="Fast and lightweight. Best for everyday tasks. 128k context.",
    ),
    "llama-3.3-70b-versatile": ModelInfo(
        id="llama-3.3-70b-versatile",
        display_name="Llama 3.3 70B Versatile",
        context_window=131072,
        cost_per_1k_input=0.0,
        cost_per_1k_output=0.0,
        description="Most capable free model. Best for complex reasoning. 128k context.",
    ),
    "meta-llama/llama-4-scout-17b-16e-instruct": ModelInfo(
        id="meta-llama/llama-4-scout-17b-16e-instruct",
        display_name="Llama 4 Scout 17B",
        context_window=131072,
        cost_per_1k_input=0.00011,
        cost_per_1k_output=0.00034,
        description="Meta's latest Llama 4. Mixture-of-experts, multimodal. Extremely fast.",
    ),
    "llama-3.1-70b-versatile": ModelInfo(
        id="llama-3.1-70b-versatile",
        display_name="Llama 3.1 70B Versatile",
        context_window=131072,
        cost_per_1k_input=0.0,
        cost_per_1k_output=0.0,
        description="Previous-gen 70B. Solid all-around performance. 128k context.",
    ),
}


def get_model_info(model_id: str) -> ModelInfo | None:
    return MODEL_CATALOG.get(model_id)


def estimate_cost(model_id: str, prompt_tokens: int, completion_tokens: int) -> float | None:
    """
    Returns USD cost, or None if the model has no pricing data.
    """
    info = get_model_info(model_id)
    if info is None:
        return None
    cost = (
        (prompt_tokens / 1000) * info.cost_per_1k_input
        + (completion_tokens / 1000) * info.cost_per_1k_output
    )
    # Return None for fully-free models to keep the UI honest
    if info.cost_per_1k_input == 0.0 and info.cost_per_1k_output == 0.0:
        return None
    return round(cost, 6)
