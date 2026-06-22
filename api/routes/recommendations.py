"""
Recommendation routes - personalized for dataset users (via the
original trained model), fold-in personalized for new users who have
submitted ratings, and trending fallback for users with no signal at all.
"""

import numpy as np
from fastapi import APIRouter, Depends, Header, HTTPException, Query
from sqlalchemy.orm import Session

from api.auth import decode_access_token
from api.database import Rating, User
from api.schemas.response import RecommendationItem, RecommendationResponse
from api.tmdb import get_poster_url

router = APIRouter(prefix="/recommendations", tags=["recommendations"])

# These will be set by main.py at startup
model = None
movies_df = None
train_df = None
movie_popularity_df = None
get_db_session = None

N_DATASET_USERS = 480189


def _get_optional_user(authorization: str | None = Header(default=None)) -> User | None:
    if not authorization:
        return None
    token = authorization.replace("Bearer ", "")
    payload = decode_access_token(token)
    if not payload:
        return None

    db = get_db_session()
    try:
        return db.query(User).filter(User.id == payload.get("user_id")).first()
    finally:
        db.close()


@router.get("/{customer_id}", response_model=RecommendationResponse)
def get_recommendations(
    customer_id: int,
    n: int = Query(10, le=50),
    current_user: User | None = Depends(_get_optional_user),
):
    """
    Return top-N recommendations.

    Priority:
    1. If customer_id is a real dataset user (0 to 480,188) -> use the
       original trained model directly.
    2. If the authenticated user has submitted their own ratings ->
       fold-in their factors and predict with those.
    3. Otherwise -> trending/popular fallback (cold start).
    """
    if 0 <= customer_id < N_DATASET_USERS:
        rated_movies = set(
            train_df.filter(train_df["customer_id"] == customer_id)["movie_id"].to_list()
        )
        if len(rated_movies) > 0:
            return _predict_with_dataset_model(customer_id, rated_movies, n)

    if current_user is not None:
        db = get_db_session()
        try:
            user_ratings = db.query(Rating).filter(Rating.user_id == current_user.id).all()
        finally:
            db.close()

        if len(user_ratings) >= 3:
            return _predict_with_fold_in(user_ratings, n)

    return _trending_fallback(n)


def _predict_with_dataset_model(customer_id: int, rated_movies: set[int], n: int) -> RecommendationResponse:
    all_movie_ids = np.array(movies_df["movie_id"].to_list())
    n_items = model.item_factors.shape[0]

    valid_mask = np.array([m not in rated_movies and m < n_items for m in all_movie_ids])
    candidate_ids = all_movie_ids[valid_mask]

    scores = model.predict_batch(customer_id, candidate_ids)
    top_idx = np.argsort(scores)[-n:][::-1]
    top_n = list(zip(candidate_ids[top_idx].tolist(), scores[top_idx].tolist()))

    return _build_response(customer_id, top_n)


def _predict_with_fold_in(user_ratings: list, n: int) -> RecommendationResponse:
    ratings_list = [(r.movie_id, r.rating) for r in user_ratings]
    rated_movie_ids = {m for m, _ in ratings_list}

    new_user_factors, new_user_bias = model.fold_in_user(ratings_list, reg=1.5)

    all_movie_ids = np.array(movies_df["movie_id"].to_list())
    n_items = model.item_factors.shape[0]

    valid_mask = np.array([m not in rated_movie_ids and m < n_items for m in all_movie_ids])
    candidate_ids = all_movie_ids[valid_mask]

    scores = model.predict_batch_folded(new_user_factors, new_user_bias, candidate_ids)
    top_idx = np.argsort(scores)[-n:][::-1]
    top_n = list(zip(candidate_ids[top_idx].tolist(), scores[top_idx].tolist()))

    return _build_response(-2, top_n)


def _build_response(user_id: int, top_n: list[tuple[int, float]]) -> RecommendationResponse:
    score_map = dict(top_n)
    result_ids = [p[0] for p in top_n]

    rec_df = movies_df.filter(movies_df["movie_id"].is_in(result_ids))

    items = []
    for row in rec_df.iter_rows(named=True):
        year = int(row["year"]) if row["year"] is not None else None
        items.append(RecommendationItem(
            movie_id=row["movie_id"],
            title=row["title"],
            year=year,
            predicted_rating=round(score_map[row["movie_id"]], 2),
            poster_url=get_poster_url(row["title"], year),
        ))
    items.sort(key=lambda x: x.predicted_rating, reverse=True)

    return RecommendationResponse(user_id=user_id, recommendations=items)


def _trending_fallback(n: int) -> RecommendationResponse:
    """Fallback for new/unknown users with no ratings yet: most popular movies."""
    top_movies = movie_popularity_df.sort("rating_count", descending=True).head(n)

    items = []
    for row in top_movies.iter_rows(named=True):
        year = int(row["year"]) if row["year"] is not None else None
        items.append(RecommendationItem(
            movie_id=row["movie_id"],
            title=row["title"],
            year=year,
            predicted_rating=round(row["avg_rating"], 2),
            poster_url=get_poster_url(row["title"], year),
        ))

    return RecommendationResponse(user_id=-1, recommendations=items)
