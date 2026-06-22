"""
Rating submission routes for new users to build a taste profile,
enabling personalized recommendations via fold-in computation.
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from api.auth import decode_access_token
from api.database import Rating, User, get_db
from fastapi import Header

router = APIRouter(prefix="/ratings", tags=["ratings"])


class RatingSubmit(BaseModel):
    movie_id: int
    rating: int


def get_current_user(authorization: str = Header(...), db: Session = Depends(get_db)) -> User:
    token = authorization.replace("Bearer ", "")
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user = db.query(User).filter(User.id == payload.get("user_id")).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


@router.post("")
def submit_rating(
    payload: RatingSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Submit or update a rating for a movie (1-5 stars)."""
    if not 1 <= payload.rating <= 5:
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")

    existing = (
        db.query(Rating)
        .filter(Rating.user_id == current_user.id, Rating.movie_id == payload.movie_id)
        .first()
    )

    if existing:
        existing.rating = payload.rating
    else:
        new_rating = Rating(user_id=current_user.id, movie_id=payload.movie_id, rating=payload.rating)
        db.add(new_rating)

    db.commit()
    return {"status": "ok"}


@router.get("/me")
def get_my_ratings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get all ratings submitted by the current user."""
    ratings = db.query(Rating).filter(Rating.user_id == current_user.id).all()
    return [{"movie_id": r.movie_id, "rating": r.rating} for r in ratings]