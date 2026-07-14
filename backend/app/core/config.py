"""
Centralized application configuration.

All configuration is sourced from environment variables (via a `.env` file
in development). No secret ever lives in source code — this module only
declares the *shape* of the configuration and safe defaults for non-secret
values.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- App ---
    APP_NAME: str = "Movie Compass API"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # --- Security / JWT ---
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # --- Database ---
    DATABASE_URL: str = "sqlite:///./movie_compass.db"

    # --- CORS ---
    FRONTEND_ORIGIN: str = "http://localhost:5173"

    # --- TMDb ---
    TMDB_API_KEY: str = ""
    TMDB_READ_ACCESS_TOKEN: str = ""
    TMDB_BASE_URL: str = "https://api.themoviedb.org/3"
    TMDB_IMAGE_BASE_URL: str = "https://image.tmdb.org/t/p"

    # --- IMDb ---
    IMDB_DATASETS_URL: str = "https://datasets.imdbws.com"
    IMDB_DATA_DIR: str = "./app/data/imdb"

    # --- Recommendation engine weights ---
    REC_WEIGHT_CONTENT: float = 0.4
    REC_WEIGHT_COLLABORATIVE: float = 0.4
    REC_WEIGHT_POPULARITY: float = 0.2

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @property
    def is_sqlite(self) -> bool:
        return self.DATABASE_URL.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    """Cached settings accessor — import this, not Settings() directly."""
    return Settings()


settings = get_settings()
