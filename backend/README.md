# LLM Fundamentals — Interactive Playground

A FastAPI backend + interactive frontend to explore every core LLM concept hands-on.

## Concepts covered

| # | Concept | Endpoint |
|---|---------|----------|
| 1 | Tokens & Tokenization | `POST /api/tokenize` |
| 2 | Context Window | `GET /api/context-window` |
| 3 | Temperature | `POST /api/sampling` |
| 4 | Top-P (Nucleus Sampling) | `POST /api/sampling` |
| 5 | Top-K | `POST /api/sampling` |
| 6 | Max Tokens | (client-side visualization) |
| 7 | Frequency & Presence Penalty | `POST /api/penalty` |
| 8 | Model Pricing | `GET /api/pricing`, `POST /api/pricing/calculate` |
| 9 | Stopping Criteria & Max Length | `POST /api/stopping` |

## Project structure

```
llm-fundamentals/
├── backend/
│   ├── main.py           # FastAPI app with all endpoints
│   └── requirements.txt
└── frontend/
    └── index.html        # Single-page interactive UI
```

## Setup & run

```bash
# Install dependencies
cd backend
pip install -r requirements.txt

# Start the API server
uvicorn main:app --reload --port 8000

# Open the frontend
# Open frontend/index.html in your browser
# OR serve it:
python -m http.server 3000 --directory ../frontend
# then visit http://localhost:3000
```

## API docs

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Key API examples

### Tokenize text
```bash
curl -X POST http://localhost:8000/api/tokenize \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, world!", "model": "gpt-4"}'
```

### Explore sampling parameters
```bash
curl -X POST http://localhost:8000/api/sampling \
  -H "Content-Type: application/json" \
  -d '{"logits": [3.0, 2.5, 1.8, 1.2, 0.9], "temperature": 0.5, "top_p": 0.9, "top_k": 3}'
```

### Calculate pricing
```bash
curl -X POST http://localhost:8000/api/pricing/calculate \
  -H "Content-Type: application/json" \
  -d '{"model": "claude-3-sonnet", "input_tokens": 10000, "output_tokens": 2000}'
```

### Check stopping criteria
```bash
curl -X POST http://localhost:8000/api/stopping \
  -H "Content-Type: application/json" \
  -d '{"generated_text": "Hello world [END]", "max_tokens": 100, "stop_sequences": ["[END]"], "max_length": 500}'
```
