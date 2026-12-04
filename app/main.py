import logging

from fastapi import FastAPI, HTTPException

from app import rag
from app.schemas import AskRequest, AskResponse

app = FastAPI(title="Grade 9 ICT Textbook Assistant")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    try:
        return rag.ask(req.question.strip())
    except Exception:
        logging.getLogger("uvicorn.error").exception("ask failed")
        raise HTTPException(status_code=502, detail="Could not get an answer. Please try again.")