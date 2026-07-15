from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_optional_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.movie import MovieDetail, MovieSearchResult, MovieSummary
from app.services.movie_service import MovieService, MovieNotFoundError

router = APIRouter()


@router.get("", response_model=MovieSearchResult)
def search_movies(
    q: str | None = Query(default=None, description="Title search"),
    genre: str | None = None,
    actor: str | None = None,
    director: str | None = None,
    language: str | None = None,
    min_rating: float | None = Query(default=None, ge=0, le=10),
    max_runtime_minutes: int | None = Query(default=None, ge=1),
    year: int | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=50),
    db: Session = Depends(get_db),
):
    return MovieService(db).search(
        query=q,
        genre=genre,
        actor=actor,
        director=director,
        language=language,
        min_rating=min_rating,
        max_runtime_minutes=max_runtime_minutes,
        year=year,
        page=page,
        page_size=page_size,
    )


@router.get("/trending", response_model=list[MovieSummary])
def trending_movies(limit: int = Query(default=20, ge=1, le=50), db: Session = Depends(get_db)):
    return MovieService(db).trending(limit)


@router.get("/top-rated", response_model=list[MovieSummary])
def top_rated_movies(limit: int = Query(default=20, ge=1, le=50), db: Session = Depends(get_db)):
    return MovieService(db).top_rated(limit)


@router.get("/{movie_id}", response_model=MovieDetail)
def get_movie(
    movie_id: int,
    current_user: User | None = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    try:
        return MovieService(db).get_detail(movie_id, user_id=current_user.id if current_user else None)
    except MovieNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found")
