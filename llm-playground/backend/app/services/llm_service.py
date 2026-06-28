"""
services/llm_service.py

This is the ONLY place that knows about Groq.

WHY a service layer?
  The route handler should do two things: parse the request, return the
  response. All actual work — calling the provider, handling errors,
  computing cost — lives here. That means:
    - You can unit-test this without running a server
    - Swapping providers = rewriting this file, nothing else
    - Route code stays small and readable

Groq exposes an OpenAI-compatible API, so the request/response shape is
identical to OpenAI. This means this service would also work with OpenAI,
Together AI, or any other OAI-compatible provider by changing the base URL
and API key.
"""

import time
import httpx

from app.core.config import get_settings
from app.schemas.chat import ChatRequest, ChatResponse, TokenUsage
from app.utils.models import estimate_cost


async def call_llm(request: ChatRequest) -> ChatResponse:
    """
    Send a chat request to Groq and return a structured ChatResponse.

    Flow:
      1. Build the OpenAI-compatible payload
      2. POST to Groq's /chat/completions endpoint
      3. Parse the response
      4. Compute metadata (latency, cost)
      5. Return a ChatResponse (schema-validated)
    """
    settings = get_settings()

    # ── 1. Build the payload ──────────────────────────────────────────────────
    # This is the standard OpenAI chat completions format.
    payload = {
        "model": request.model,
        "messages": [m.model_dump() for m in request.messages],
        "temperature": request.params.temperature,
        "top_p": request.params.top_p,
        "max_tokens": request.params.max_tokens,
        "frequency_penalty": request.params.frequency_penalty,
        "presence_penalty": request.params.presence_penalty,
    }

    headers = {
        "Authorization": f"Bearer {settings.groq_api_key}",
        "Content-Type": "application/json",
    }

    # ── 2. Make the HTTP request ──────────────────────────────────────────────
    # We use httpx (async) instead of the openai SDK to keep things
    # transparent — you can see exactly what's being sent and received.
    # timeout=60s because large models + large outputs can be slow.
    start_time = time.perf_counter()

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            f"{settings.groq_base_url}/chat/completions",
            json=payload,
            headers=headers,
        )

    elapsed_ms = (time.perf_counter() - start_time) * 1000

    # ── 3. Handle provider errors ─────────────────────────────────────────────
    # httpx doesn't raise on 4xx/5xx by default, so we do it ourselves.
    # This gives us the provider's error message in the exception.
    if response.status_code != 200:
        error_body = response.json()
        error_msg = error_body.get("error", {}).get("message", "Unknown provider error")
        raise ProviderError(
            status_code=response.status_code,
            message=error_msg,
        )

    # ── 4. Parse the response ─────────────────────────────────────────────────
    data = response.json()

    content = data["choices"][0]["message"]["content"]
    usage_data = data["usage"]

    usage = TokenUsage(
        prompt_tokens=usage_data["prompt_tokens"],
        completion_tokens=usage_data["completion_tokens"],
        total_tokens=usage_data["total_tokens"],
    )

    # ── 5. Estimate cost ──────────────────────────────────────────────────────
    cost = estimate_cost(
        model_id=request.model,
        prompt_tokens=usage.prompt_tokens,
        completion_tokens=usage.completion_tokens,
    )

    return ChatResponse(
        content=content,
        model=data["model"],
        usage=usage,
        response_time_ms=round(elapsed_ms, 2),
        estimated_cost_usd=cost,
    )


# ── Custom exception ──────────────────────────────────────────────────────────

class ProviderError(Exception):
    """Raised when the LLM provider returns a non-200 response."""

    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(f"Provider error {status_code}: {message}")
