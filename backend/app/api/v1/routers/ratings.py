from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.repositories.movie_repository import MovieRepository
from app.repositories.rating_repository import RatingRepository
from app.schemas.rating import RatingCreate, RatingOut
from app.ml.recommender_cache import invalidate_collaborative_recommender_cache

router = APIRouter()


@router.put("/{movie_id}/rating", response_model=RatingOut)
def rate_movie(
    movie_id: int,
    payload: RatingCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    if not MovieRepository(db).get_by_id(movie_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found")

    rating = RatingRepository(db).upsert(current_user.id, movie_id, payload.value)
    invalidate_collaborative_recommender_cache()
    return rating


@router.delete("/{movie_id}/rating", status_code=status.HTTP_204_NO_CONTENT)
def unrate_movie(
    movie_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    RatingRepository(db).remove(current_user.id, movie_id)
    invalidate_collaborative_recommender_cache()
