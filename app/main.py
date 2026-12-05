import logging

from fastapi import FastAPI, HTTPException

from app import rag
from app.config import settings
from app.ratelimit import RateLimiter
from app.schemas import AskRequest, AskResponse

app = FastAPI(title="Grade 9 ICT Textbook Assistant")
limiter = RateLimiter(settings.rate_limit_per_minute, settings.rate_limit_per_day)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    if not limiter.allow():
        raise HTTPException(status_code=429, detail="Too many questions right now. Please try again later.")
    try:
        return rag.ask(req.question.strip())
    except Exception:
        logging.getLogger("uvicorn.error").exception("ask failed")
        raise HTTPException(status_code=502, detail="Could not get an answer. Please try again.")