import logging
import re
import time
from pathlib import Path

import numpy as np
from google import genai
from google.genai import errors, types
from pydantic import BaseModel, ValidationError

from app.config import settings
from app.db import pool
from typing import Literal

log = logging.getLogger("uvicorn.error")
client = genai.Client(api_key=settings.gemini_api_key.get_secret_value())

SYSTEM_PROMPT = (Path(__file__).parent / "prompts" / "system_v4.txt").read_text(encoding="utf-8")
REFUSAL = "This question is not covered in the Grade 9 ICT textbook, so I can't answer it."

CITE_RX = re.compile(r"\([^()]*\bpage\b[^()]*\)", re.I)
# _VERBS = r"cover|mention|explain|describe|discuss|give|include|teach|state|define|specify|say|provide|compare|name|list"
# CAVEAT_RX = re.compile(
#     r"not\s+(?:covered|mentioned|explained|described|discussed|given|included|taught|stated|defined|specified)"
#     r"\s+in\s+the\s+(?:grade\s*9\s+ict\s+)?text\s?book"
#     rf"|text\s?book\s+(?:does\s+not|doesn't|did\s+not|do\s+not)\s+(?:{_VERBS})"
#     r"|text\s?book\s+(?:only|just)\s+(?:includes|shows|uses|gives|mentions)"
#     r"|\bit\s+(?:does\s+not|doesn't)\s+(?:cover|teach)\b",
#     re.I,
# )


class Citation(BaseModel):
    lesson: int
    page: int


class RagAnswer(BaseModel):
    coverage: Literal["full", "partial", "none"]
    answer: str
    citations: list[Citation]


def with_retry(fn, max_tries=3, **kwargs):
    for attempt in range(1, max_tries + 1):
        try:
            return fn(**kwargs)
        except errors.APIError as e:
            if e.code not in {429, 500, 503, 504} or attempt == max_tries:
                raise
            time.sleep(2**attempt)


def embed_query(question: str) -> np.ndarray:
    res = with_retry(
        client.models.embed_content,
        model=settings.embed_model,
        contents=f"task: question answering | query: {question}",
        config=types.EmbedContentConfig(output_dimensionality=settings.embed_dim),
    )
    return np.array(res.embeddings[0].values, dtype=np.float32)


def retrieve(question: str) -> list[dict]:
    params = {"q": embed_query(question), "strategy": settings.strategy, "k": settings.top_k}
    with pool.connection() as conn, conn.cursor() as cur:
        cur.execute(
            """
            select chunk_id, lesson_number, lesson_title, pages, text_with_pages,
                   1 - (embedding <=> %(q)s) as similarity
            from chunks
            where strategy = %(strategy)s
            order by embedding <=> %(q)s
            limit %(k)s
            """,
            params,
        )
        cols = [d.name for d in cur.description]
        rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    for rank, row in enumerate(rows, start=1):
        row["rank"] = rank
    return rows


def build_context(hits):
    return "\n\n".join(
        f'<excerpt id="{h["rank"]}" lesson="{h["lesson_number"]}" title="{h["lesson_title"]}">\n'
        f'{h["text_with_pages"]}\n</excerpt>'
        for h in hits
    )


def finalize(out: RagAnswer) -> str:
    """Strip citations the LLM wrote in the text, then append them from the JSON list."""
    if out.coverage == "none":
        return REFUSAL
    text = CITE_RX.sub("", out.answer)
    text = re.sub(r"\s+([.,;:])", r"\1", text)
    text = re.sub(r"\s{2,}", " ", text).strip()
    cites = sorted({(c.lesson, c.page) for c in out.citations})
    return f"{text} {' '.join(f'(Lesson {l}, page {p})' for l, p in cites)}".strip()


def generate(question: str, hits: list[dict], max_attempts=2):
    prompt = f"Textbook excerpts:\n\n{build_context(hits)}\n\nStudent question: {question}"
    usage = {"input_tokens": 0, "output_tokens": 0, "thinking_tokens": 0}
    for attempt in range(1, max_attempts + 1):
        resp = with_retry(
            client.models.generate_content,
            model=settings.gen_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT, response_mime_type="application/json"
            ),
        )
        if meta := resp.usage_metadata:
            usage["input_tokens"] += meta.prompt_token_count or 0
            usage["output_tokens"] += meta.candidates_token_count or 0
            usage["thinking_tokens"] += meta.thoughts_token_count or 0
        try:
            return RagAnswer.model_validate_json(resp.text), str(resp.model_version), usage
        except ValidationError:
            if attempt == max_attempts:
                raise


def ask(question: str) -> dict:
    t0 = time.time()
    hits = retrieve(question)
    t_retrieved = time.time()
    top1 = float(hits[0]["similarity"]) if hits else 0.0
    gated = top1 < settings.gate_threshold
    served_model = None
    usage = {"input_tokens": 0, "output_tokens": 0, "thinking_tokens": 0}

    if gated:
        out = RagAnswer(coverage="none", answer=REFUSAL, citations=[])
    else:
        out, served_model, usage = generate(question, hits)
    t_generated = time.time()

    answer = finalize(out)
    coverage = out.coverage
    cites = [] if coverage == "none" else sorted({(c.lesson, c.page) for c in out.citations})

    valid = {(h["lesson_number"], p) for h in hits for p in h["pages"]}
    if bad := [c for c in cites if c not in valid]:
        log.warning("Citations not in retrieved chunks: %s", bad)

    return {
        "answer": answer,
        "coverage": coverage,
        "citations": [{"lesson": l, "page": p} for l, p in cites],
        "served_model": served_model,
        "top1": top1,
        "gated": gated,
        "retrieval_ms": round((t_retrieved - t0) * 1000),
        "generate_ms": round((t_generated - t_retrieved) * 1000),
        **usage,
    }