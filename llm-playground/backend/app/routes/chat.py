"""
routes/chat.py

FastAPI route handlers. These are intentionally thin:
  - Parse the validated request (FastAPI does this automatically via schemas)
  - Call the service
  - Return the response or a meaningful HTTP error

No business logic here. No provider knowledge here.
"""

from fastapi import APIRouter, HTTPException
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.llm_service import call_llm, ProviderError
from app.utils.models import MODEL_CATALOG

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Send a message and get an LLM response.

    The request body must include:
      - model: one of the supported model IDs
      - messages: full conversation history
      - params: inference parameters (temperature, top_p, etc.)
    """
    # Validate model is in our catalog
    if request.model not in MODEL_CATALOG:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown model '{request.model}'. "
                   f"Valid options: {list(MODEL_CATALOG.keys())}",
        )

    try:
        return await call_llm(request)
    except ProviderError as e:
        # Map provider errors to appropriate HTTP status codes
        status = 502 if e.status_code >= 500 else 400
        raise HTTPException(status_code=status, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.get("/models")
async def list_models():
    """
    Return the list of available models with their metadata.
    The frontend uses this to populate the model dropdown.
    """
    return {
        "models": [
            {
                "id": info.id,
                "display_name": info.display_name,
                "context_window": info.context_window,
                "description": info.description,
            }
            for info in MODEL_CATALOG.values()
        ]
    }
