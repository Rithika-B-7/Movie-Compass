from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class RatingCreate(BaseModel):
    value: float = Field(ge=0.5, le=5.0)


class RatingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    movie_id: int
    value: float
