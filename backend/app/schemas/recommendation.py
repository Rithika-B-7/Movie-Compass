from __future__ import annotations

from enum import Enum

from pydantic import BaseModel

from app.schemas.movie import MovieSummary


class RecommendationReason(str, Enum):
    CONTENT_BASED = "content_based"
    COLD_START = "cold_start"


class RecommendationResponse(BaseModel):
    reason: RecommendationReason
    message: str
    results: list[MovieSummary]
