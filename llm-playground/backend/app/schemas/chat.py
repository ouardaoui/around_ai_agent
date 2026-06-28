"""
schemas/chat.py

Pydantic models define the shape of data coming IN (request) and going OUT
(response). FastAPI uses these automatically for:
  - Request body validation (400 if invalid)
  - Response serialization
  - Auto-generated OpenAPI docs at /docs

WHY separate schemas from routes?
  Routes deal with HTTP. Schemas deal with data shape. Mixing them makes
  both harder to test and reason about.
"""

from pydantic import BaseModel, Field
from typing import Literal


# ── Incoming message in a conversation ───────────────────────────────────────

class Message(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str


# ── Parameters the user can tune ─────────────────────────────────────────────

class LLMParams(BaseModel):
    """
    These map 1-to-1 to the parameters the model provider accepts.

    temperature   — randomness of sampling (0 = deterministic, 2 = chaotic)
    top_p         — nucleus sampling cutoff (keep tokens whose cumulative
                    probability ≥ top_p). Use EITHER temp OR top_p, not both.
    max_tokens    — hard cap on output length
    frequency_penalty — penalise tokens that have already appeared (reduces
                        repetition of specific phrases)
    presence_penalty  — penalise tokens that appeared at all (encourages
                        topic diversity)
    """
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    top_p: float = Field(default=1.0, ge=0.0, le=1.0)
    max_tokens: int = Field(default=1024, ge=1, le=32768)
    frequency_penalty: float = Field(default=0.0, ge=-2.0, le=2.0)
    presence_penalty: float = Field(default=0.0, ge=-2.0, le=2.0)


# ── POST /chat request body ───────────────────────────────────────────────────

class ChatRequest(BaseModel):
    model: str = Field(
        default="llama-3.1-8b-instant",
        description="Model identifier string from the provider",
    )
    messages: list[Message] = Field(
        ...,
        min_length=1,
        description="Full conversation history including the new user message",
    )
    params: LLMParams = Field(default_factory=LLMParams)


# ── Token usage breakdown ─────────────────────────────────────────────────────

class TokenUsage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


# ── POST /chat response ───────────────────────────────────────────────────────

class ChatResponse(BaseModel):
    content: str                    # The assistant's reply text
    model: str                      # Which model actually answered
    usage: TokenUsage
    response_time_ms: float         # End-to-end latency we measured
    estimated_cost_usd: float | None = None   # None if model is free
