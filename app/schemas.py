from typing import Literal

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=300)


class Citation(BaseModel):
    lesson: int
    page: int


class AskResponse(BaseModel):
    answer: str
    coverage: Literal["full", "partial", "none"]
    citations: list[Citation]
    served_model: str | None = None  # None when no LLM call was made
