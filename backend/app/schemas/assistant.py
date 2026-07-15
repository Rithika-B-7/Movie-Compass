from __future__ import annotations

from pydantic import BaseModel, Field

from app.schemas.movie import MovieSummary


class AssistantAsk(BaseModel):
    message: str = Field(min_length=1, max_length=500)


class AssistantAnswer(BaseModel):
    reply: str
    understood: dict
    results: list[MovieSummary]
