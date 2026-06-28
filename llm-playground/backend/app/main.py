"""
app/main.py

The FastAPI application factory. This file:
  1. Creates the app instance
  2. Configures CORS (so the React dev server can talk to FastAPI)
  3. Registers all routers
  4. Adds a health-check endpoint

WHY app factory pattern?
  Separating app creation from uvicorn startup means you can import `app`
  in tests without starting the server.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.routes.chat import router as chat_router

settings = get_settings()

app = FastAPI(
    title="LLM Playground API",
    description="Backend for the LLM Playground — proxy to Groq's free tier.",
    version="1.0.0",
)

# ── CORS ──────────────────────────────────────────────────────────────────────
# The React dev server runs on localhost:3000. Without CORS headers,
# the browser will block every fetch() call to our API on :8000.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
# All chat-related routes live under /chat
app.include_router(chat_router)


# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/health", tags=["meta"])
async def health():
    """Simple liveness probe. Useful for curl-testing that the server is up."""
    return {"status": "ok", "env": settings.app_env}
