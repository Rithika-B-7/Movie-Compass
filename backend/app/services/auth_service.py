from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.exceptions import (
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    InvalidTokenError,
    UserNotFoundError,
)
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserRegister, UserLogin, TokenPair


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepository(db)

    def register(self, data: UserRegister) -> tuple[User, TokenPair]:
        if self.users.get_by_email(data.email):
            raise EmailAlreadyRegisteredError(data.email)

        user = self.users.create(data, hashed_password=hash_password(data.password))
        return user, self._issue_tokens(user)

    def login(self, data: UserLogin) -> tuple[User, TokenPair]:
        user = self.users.get_by_email(data.email)
        if not user or not verify_password(data.password, user.hashed_password):
            raise InvalidCredentialsError()
        return user, self._issue_tokens(user)

    def refresh(self, refresh_token: str) -> TokenPair:
        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise InvalidTokenError()

        user = self.users.get_by_id(int(payload["sub"]))
        if not user:
            raise UserNotFoundError()
        return self._issue_tokens(user)

    def get_current_user(self, access_token: str) -> User:
        payload = decode_token(access_token)
        if not payload or payload.get("type") != "access":
            raise InvalidTokenError()

        user = self.users.get_by_id(int(payload["sub"]))
        if not user:
            raise UserNotFoundError()
        return user

    def _issue_tokens(self, user: User) -> TokenPair:
        subject = str(user.id)
        return TokenPair(
            access_token=create_access_token(subject),
            refresh_token=create_refresh_token(subject),
        )
