import logging
import time

from fastapi import FastAPI, HTTPException

from app import rag
from app.config import settings
from app.logger import log_event
from app.ratelimit import RateLimiter
from app.schemas import AskRequest, AskResponse

app = FastAPI(title="Grade 9 ICT Textbook Assistant")
limiter = RateLimiter(settings.rate_limit_per_minute, settings.rate_limit_per_day)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    t0 = time.time()
    question = req.question.strip()

    def log_ask(outcome: str, severity: str = "INFO", **fields):
        latency_ms = round((time.time() - t0) * 1000)
        log_event("ask", severity, outcome=outcome, question=question, latency_ms=latency_ms, **fields)

    if not limiter.allow():
        log_ask("rate_limited", "WARNING")
        raise HTTPException(status_code=429, detail="Too many questions right now. Please try again later.")
    try:
        result = rag.ask(question)
    except Exception as e:
        log_ask("error", "ERROR", error_type=type(e).__name__)
        logging.getLogger("uvicorn.error").exception("ask failed")
        raise HTTPException(status_code=502, detail="Could not get an answer. Please try again.")

    log_ask(
        "refused" if result["coverage"] == "none" else "answered",
        **{k: v for k, v in result.items() if k not in {"answer", "citations"}},
        citation_count=len(result["citations"]),
    )
    return result