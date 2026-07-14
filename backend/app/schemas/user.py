"""
Request/response schemas for users and authentication.

Kept separate from ORM models (app.models.user.User) on purpose: the API
contract should be free to diverge from the storage shape — e.g. we never
want `hashed_password` serialized in a response, and registration accepts a
plain `password` field that never touches the DB directly.
"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserBase(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=1, max_length=150)


class UserRegister(UserBase):
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserPublic(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    avatar_url: str | None = None
    is_verified: bool
    favorite_genres: list[str] = []
    favorite_actors: list[str] = []
    favorite_directors: list[str] = []
    created_at: datetime


class UserProfileUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=150)
    avatar_url: str | None = None
    favorite_genres: list[str] | None = None
    favorite_actors: list[str] | None = None
    favorite_directors: list[str] | None = None


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str
