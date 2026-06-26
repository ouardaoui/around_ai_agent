from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
import re
import random
import math

app = FastAPI(title="LLM Fundamentals API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount frontend static files
app.mount("/static", StaticFiles(directory="../frontend"), name="static")


# ── Models ──────────────────────────────────────────────────────────────────

class TokenizeRequest(BaseModel):
    text: str
    model: str = "gpt-4"

class SamplingRequest(BaseModel):
    logits: list[float]
    temperature: float = 1.0
    top_p: float = 1.0
    top_k: int = 0

class PricingRequest(BaseModel):
    model: str
    input_tokens: int
    output_tokens: int

class PenaltyRequest(BaseModel):
    text: str
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0

class StoppingRequest(BaseModel):
    generated_text: str
    max_tokens: int = 100
    stop_sequences: list[str] = []
    max_length: int = 500


# ── Tokenization ─────────────────────────────────────────────────────────────
# Pure-Python BPE approximation (no network required).
# Splits on whitespace, punctuation, and common English sub-word boundaries
# to closely approximate GPT-style tokenization counts.

COMMON_SUFFIXES = ["ing", "tion", "ness", "ment", "able", "ible", "ize", "ise",
                   "ful", "less", "ous", "ive", "ation", "ity", "ism", "ist",
                   "ery", "ary", "ory", "al", "ic", "ical", "ent", "ant",
                   "er", "est", "ed", "ly", "un", "re", "pre", "dis", "mis",
                   "over", "under", "out", "up"]

def bpe_split_word(word: str) -> list[str]:
    """Approximate BPE: split long words at suffix boundaries."""
    if len(word) <= 5:
        return [word]
    for suffix in sorted(COMMON_SUFFIXES, key=len, reverse=True):
        idx = word.rfind(suffix)
        if 2 < idx < len(word) - 1:
            stem = word[:idx]
            rest = word[idx:]
            return bpe_split_word(stem) + [rest]
    # Fallback: split into chunks of ~4 chars
    if len(word) > 8:
        mid = len(word) // 2
        return [word[:mid], word[mid:]]
    return [word]

def tokenize_text(text: str, model: str = "gpt-4") -> list[str]:
    """Approximate GPT/Claude tokenization."""
    # Raw split: words, spaces, punctuation
    raw = re.findall(r" ?[A-Za-z']+|[0-9]+| +|[^A-Za-z0-9\s]", text)
    tokens: list[str] = []
    for chunk in raw:
        stripped = chunk.lstrip(" ")
        prefix = chunk[: len(chunk) - len(stripped)]
        parts = bpe_split_word(stripped) if stripped else [stripped]
        if prefix and parts:
            parts[0] = prefix + parts[0]
        elif prefix:
            parts = [prefix]
        tokens.extend(parts)
    # gpt-2 mode: slightly more tokens (smaller vocabulary)
    if model == "gpt-2":
        extra: list[str] = []
        for t in tokens:
            if len(t) > 6:
                mid = len(t) // 2
                extra += [t[:mid], t[mid:]]
            else:
                extra.append(t)
        return extra
    return tokens

def stable_hash(s: str) -> int:
    h = 5381
    for c in s:
        h = ((h << 5) + h) + ord(c)
    return h & 0x7FFFFFFF

@app.post("/api/tokenize")
def tokenize(req: TokenizeRequest):
    tokens = tokenize_text(req.text, req.model)
    token_ids = [stable_hash(t) % 100000 for t in tokens]

    colors = [
        "#EEEDFE", "#E1F5EE", "#FAECE7", "#FBEAF0",
        "#E6F1FB", "#EAF3DE", "#FAEEDA", "#FCEBEB",
    ]
    segments = [
        {"id": tid, "text": tok, "color": colors[i % len(colors)]}
        for i, (tid, tok) in enumerate(zip(token_ids, tokens))
    ]

    return {
        "token_count": len(tokens),
        "char_count": len(req.text),
        "segments": segments,
        "token_ids": token_ids,
        "ratio": round(len(req.text) / max(len(tokens), 1), 2),
    }


# ── Context Window ────────────────────────────────────────────────────────────

CONTEXT_WINDOWS = {
    "GPT-4":           {"tokens": 128000,  "color": "#EEEDFE"},
    "GPT-3.5":         {"tokens": 16385,   "color": "#E1F5EE"},
    "Claude 3 Opus":   {"tokens": 200000,  "color": "#FAECE7"},
    "Claude 3 Sonnet": {"tokens": 200000,  "color": "#FBEAF0"},
    "Gemini 1.5 Pro":  {"tokens": 1000000, "color": "#E6F1FB"},
    "Llama 3":         {"tokens": 8192,    "color": "#EAF3DE"},
}

@app.get("/api/context-window")
def context_window():
    return {
        "models": [
            {"name": k, "tokens": v["tokens"], "color": v["color"],
             "pages": round(v["tokens"] / 500)}
            for k, v in CONTEXT_WINDOWS.items()
        ],
        "reference": {
            "tweet":   280,
            "email":   500,
            "article": 5000,
            "novel":   90000,
            "book":    300000,
        }
    }


# ── Temperature / Top-P / Top-K Sampling ─────────────────────────────────────

VOCAB = ["cat", "dog", "fish", "bird", "lion", "bear", "wolf", "fox", "deer", "owl"]

@app.post("/api/sampling")
def sampling(req: SamplingRequest):
    logits = req.logits if req.logits else [3.0, 2.5, 1.8, 1.2, 0.9, 0.5, 0.2, -0.3, -0.8, -1.5]

    # Apply temperature
    temp = max(req.temperature, 1e-8)
    scaled = [l / temp for l in logits]

    # Softmax
    max_l = max(scaled)
    exp_l = [math.exp(l - max_l) for l in scaled]
    total = sum(exp_l)
    probs = [e / total for e in exp_l]

    # Top-K filter
    if req.top_k > 0:
        indexed = sorted(enumerate(probs), key=lambda x: -x[1])
        keep = {i for i, _ in indexed[:req.top_k]}
        probs = [p if i in keep else 0 for i, p in enumerate(probs)]
        total = sum(probs)
        probs = [p / total for p in probs]

    # Top-P (nucleus) filter
    if req.top_p < 1.0:
        sorted_idx = sorted(range(len(probs)), key=lambda i: -probs[i])
        cumulative = 0
        keep = set()
        for idx in sorted_idx:
            cumulative += probs[idx]
            keep.add(idx)
            if cumulative >= req.top_p:
                break
        probs = [p if i in keep else 0 for i, p in enumerate(probs)]
        total = sum(probs)
        probs = [p / total if total > 0 else 0 for p in probs]

    tokens = [{"token": VOCAB[i], "logit": round(logits[i], 3), "prob": round(p * 100, 2)} for i, p in enumerate(probs)]

    return {
        "tokens": tokens,
        "temperature": req.temperature,
        "top_p": req.top_p,
        "top_k": req.top_k,
        "entropy": round(-sum(p * math.log2(p + 1e-10) for p in probs if p > 0), 3),
    }


# ── Model Pricing ─────────────────────────────────────────────────────────────

PRICING = {
    "claude-3-opus":    {"input": 15.00,  "output": 75.00},
    "claude-3-sonnet":  {"input": 3.00,   "output": 15.00},
    "claude-3-haiku":   {"input": 0.25,   "output": 1.25},
    "gpt-4o":           {"input": 5.00,   "output": 15.00},
    "gpt-4-turbo":      {"input": 10.00,  "output": 30.00},
    "gpt-3.5-turbo":    {"input": 0.50,   "output": 1.50},
    "gemini-1.5-pro":   {"input": 3.50,   "output": 10.50},
    "llama-3-70b":      {"input": 0.59,   "output": 0.79},
}

@app.get("/api/pricing")
def pricing():
    return {
        "models": [
            {
                "name": name,
                "input_per_mtok": rates["input"],
                "output_per_mtok": rates["output"],
            }
            for name, rates in PRICING.items()
        ]
    }

@app.post("/api/pricing/calculate")
def calculate_pricing(req: PricingRequest):
    if req.model not in PRICING:
        return {"error": "Model not found"}
    rates = PRICING[req.model]
    input_cost  = (req.input_tokens  / 1_000_000) * rates["input"]
    output_cost = (req.output_tokens / 1_000_000) * rates["output"]
    return {
        "model": req.model,
        "input_tokens": req.input_tokens,
        "output_tokens": req.output_tokens,
        "input_cost":  round(input_cost,  6),
        "output_cost": round(output_cost, 6),
        "total_cost":  round(input_cost + output_cost, 6),
    }


# ── Frequency & Presence Penalty ─────────────────────────────────────────────

@app.post("/api/penalty")
def penalty(req: PenaltyRequest):
    words = req.text.lower().split()
    freq: dict[str, int] = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1

    word_scores = []
    for word, count in sorted(freq.items(), key=lambda x: -x[1]):
        base_logit = 2.0
        freq_adj   = -req.frequency_penalty * count
        pres_adj   = -req.presence_penalty * (1 if count > 0 else 0)
        adjusted   = base_logit + freq_adj + pres_adj
        word_scores.append({
            "word":          word,
            "count":         count,
            "base_logit":    round(base_logit, 3),
            "freq_penalty":  round(freq_adj, 3),
            "pres_penalty":  round(pres_adj, 3),
            "adjusted":      round(adjusted, 3),
        })

    return {
        "word_scores": word_scores[:15],
        "unique_words": len(freq),
        "total_words":  len(words),
        "frequency_penalty": req.frequency_penalty,
        "presence_penalty":  req.presence_penalty,
    }


# ── Stopping Criteria ─────────────────────────────────────────────────────────

@app.post("/api/stopping")
def stopping(req: StoppingRequest):
    text  = req.generated_text
    words = text.split()

    token_count = len(words)
    char_count  = len(text)

    triggered = []
    remaining_tokens = max(0, req.max_tokens - token_count)
    remaining_chars  = max(0, req.max_length  - char_count)

    if token_count >= req.max_tokens:
        triggered.append({"reason": "max_tokens", "detail": f"Reached {req.max_tokens} tokens"})
    if char_count >= req.max_length:
        triggered.append({"reason": "max_length",  "detail": f"Reached {req.max_length} characters"})

    seq_hits = []
    for seq in req.stop_sequences:
        if seq in text:
            seq_hits.append(seq)
            triggered.append({"reason": "stop_sequence", "detail": f'Found "{seq}"'})

    return {
        "token_count":       token_count,
        "char_count":        char_count,
        "remaining_tokens":  remaining_tokens,
        "remaining_chars":   remaining_chars,
        "stop_triggered":    len(triggered) > 0,
        "triggers":          triggered,
        "stop_sequences_hit": seq_hits,
        "pct_tokens":        round(min(token_count / max(req.max_tokens, 1) * 100, 100), 1),
        "pct_chars":         round(min(char_count  / max(req.max_length,  1) * 100, 100), 1),
    }


# ── Root ─────────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return FileResponse("../frontend/index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
