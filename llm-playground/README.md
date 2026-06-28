# LLM Playground

A full-stack LLM chat interface with parameter controls, token usage tracking,
and multi-model support. Built with FastAPI + React, using Groq's free tier.

---

## Project Structure

```
llm-playground/
├── backend/
│   ├── app/
│   │   ├── main.py              ← FastAPI app factory + CORS
│   │   ├── core/
│   │   │   └── config.py        ← Settings from .env (pydantic-settings)
│   │   ├── routes/
│   │   │   └── chat.py          ← HTTP handlers: POST /chat, GET /chat/models
│   │   ├── services/
│   │   │   └── llm_service.py   ← All Groq API calls live here
│   │   ├── schemas/
│   │   │   └── chat.py          ← Pydantic request/response models
│   │   └── utils/
│   │       └── models.py        ← Model catalog + cost estimation
│   ├── requirements.txt
│   └── .env.example
│
└── frontend/
    ├── public/
    │   └── index.html
    ├── src/
    │   ├── App.js
    │   ├── index.js
    │   ├── pages/
    │   │   └── Playground.jsx   ← Main page, composes everything
    │   ├── components/
    │   │   ├── ChatMessage.jsx  ← Single message bubble
    │   │   ├── ChatInput.jsx    ← Text area + send button
    │   │   ├── ParamSlider.jsx  ← Reusable slider control
    │   │   ├── Sidebar.jsx      ← Model + params + meta panel
    │   │   └── ResponseMeta.jsx ← Token/latency/cost display
    │   ├── hooks/
    │   │   ├── useChat.js       ← All chat state + API calls
    │   │   └── useModels.js     ← Loads model list on mount
    │   └── services/
    │       └── api.js           ← fetch() wrappers for the backend
    └── package.json
```

---

## Quick Start

### 1. Get a free Groq API key

Go to https://console.groq.com → sign up → create an API key.

### 2. Backend setup

```bash
cd backend

# Copy and fill in your API key
cp .env.example .env
# Edit .env: GROQ_API_KEY=gsk_...

# Create a virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn app.main:app --reload --port 8000
```

Visit http://localhost:8000/docs for the auto-generated API docs.

### 3. Test the backend with curl

```bash
# Health check
curl http://localhost:8000/health

# List models
curl http://localhost:8000/chat/models

# Send a message
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama3-8b-8192",
    "messages": [{"role": "user", "content": "What is 2+2?"}],
    "params": {"temperature": 0.7, "max_tokens": 256}
  }'
```

### 4. Frontend setup

```bash
cd frontend

npm install
npm start
```

Open http://localhost:3000 — the proxy in package.json routes /chat to :8000.

---

## How LLM Parameters Work

| Parameter | Effect | Typical value |
|---|---|---|
| **temperature** | Randomness of sampling. 0 = deterministic, 2 = chaotic. | 0.7 |
| **top_p** | Nucleus sampling: only sample from the top-p probability mass. | 1.0 |
| **max_tokens** | Hard cap on output length (1 token ≈ ¾ word). | 1024 |
| **frequency_penalty** | Penalise tokens proportional to how often they've appeared. Reduces repeated phrases. | 0.0 |
| **presence_penalty** | Flat penalty for any token that appeared at all. Encourages new topics. | 0.0 |

**tip:** Use either temperature OR top_p, not both at extreme values. They interact multiplicatively.

---

## Adding a New Model

Edit `backend/app/utils/models.py` and add a new entry to `MODEL_CATALOG`.
The frontend picks it up automatically via `/chat/models`.

## Switching Providers

All provider logic is in `backend/app/services/llm_service.py`.
Groq uses the OpenAI-compatible format, so switching to Together AI or OpenAI
requires changing:
1. `GROQ_API_KEY` → your new key in `.env`
2. `groq_base_url` in `config.py`
3. Model IDs in `utils/models.py`
