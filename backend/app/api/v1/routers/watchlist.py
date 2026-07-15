from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.repositories.movie_repository import MovieRepository
from app.repositories.watchlist_repository import WatchlistRepository
from app.schemas.movie import MovieSummary

router = APIRouter()


@router.get("", response_model=list[MovieSummary])
def get_watchlist(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    movies = WatchlistRepository(db).list_movies(current_user.id)
    return [MovieSummary.model_validate(m) for m in movies]


@router.put("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def add_to_watchlist(
    movie_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    if not MovieRepository(db).get_by_id(movie_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found")
    WatchlistRepository(db).add(current_user.id, movie_id)


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_from_watchlist(
    movie_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    WatchlistRepository(db).remove(current_user.id, movie_id)
