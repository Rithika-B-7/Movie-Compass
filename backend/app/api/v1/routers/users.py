from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.repositories.movie_repository import MovieRepository
from app.repositories.rating_repository import RatingRepository
from app.repositories.user_repository import UserRepository
from app.schemas.dashboard import DashboardResponse, RatedMovie
from app.schemas.movie import MovieSummary
from app.schemas.user import UserPublic, UserProfileUpdate
from app.services.dashboard_service import DashboardService

router = APIRouter()


@router.get("/me", response_model=UserPublic)
def get_profile(current_user: User = Depends(get_current_active_user)):
    return current_user


@router.patch("/me", response_model=UserPublic)
def update_profile(
    payload: UserProfileUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return UserRepository(db).update_profile(current_user, payload)


@router.get("/me/dashboard", response_model=DashboardResponse)
def get_dashboard(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return DashboardService(db).build(current_user)


@router.get("/me/ratings", response_model=list[RatedMovie])
def get_my_ratings(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ratings = RatingRepository(db).get_for_user(current_user.id)
    movies_by_id = {m.id: m for m in MovieRepository(db).get_by_ids([r.movie_id for r in ratings])}
    return [
        RatedMovie(movie=MovieSummary.model_validate(movies_by_id[r.movie_id]), value=r.value)
        for r in sorted(ratings, key=lambda r: r.updated_at, reverse=True)
        if r.movie_id in movies_by_id
    ]
