"""
Sample profile routes - lets new visitors "try on" an existing
dataset user's taste profile during registration, without needing
to know or type a raw customer_id.
"""

import random

from fastapi import APIRouter, Query
from pydantic import BaseModel

router = APIRouter(prefix="/profiles", tags=["profiles"])

# Set by main.py at startup
train_df = None
movies_df = None

# A curated, fixed pool of interesting customer_ids spanning different
# activity levels, chosen once at startup for consistent demo experience.
_sample_pool: list[int] = []


class ProfileCard(BaseModel):
    customer_id: int
    label: str
    rating_count: int
    top_movies: list[str]


def build_sample_pool(n: int = 30) -> None:
    """Pick a diverse pool of customer_ids by activity level, called once at startup."""
    global _sample_pool

    activity = (
        train_df
        .group_by("customer_id")
        .agg(__import__("polars").len().alias("rating_count"))
    )

    high = activity.filter(activity["rating_count"] >= 3000).sample(n=min(10, activity.filter(activity["rating_count"] >= 3000).shape[0]), seed=42)
    mid = activity.filter((activity["rating_count"] >= 200) & (activity["rating_count"] < 3000)).sample(n=min(10, activity.filter((activity["rating_count"] >= 200) & (activity["rating_count"] < 3000)).shape[0]), seed=42)
    low = activity.filter((activity["rating_count"] >= 20) & (activity["rating_count"] < 200)).sample(n=min(10, activity.filter((activity["rating_count"] >= 20) & (activity["rating_count"] < 200)).shape[0]), seed=42)

    import polars as pl
    combined = pl.concat([high, mid, low])
    _sample_pool = combined["customer_id"].to_list()


def _label_for_count(count: int) -> str:
    if count >= 3000:
        return "Movie Enthusiast"
    if count >= 200:
        return "Regular Viewer"
    return "Casual Viewer"


def _build_card(customer_id: int) -> ProfileCard:
    user_ratings = (
        train_df
        .filter(train_df["customer_id"] == customer_id)
        .sort("rating", descending=True)
        .head(3)
    )
    rating_count = train_df.filter(train_df["customer_id"] == customer_id).shape[0]

    top_movie_ids = user_ratings["movie_id"].to_list()
    titles = (
        movies_df
        .filter(movies_df["movie_id"].is_in(top_movie_ids))["title"]
        .to_list()
    )

    return ProfileCard(
        customer_id=customer_id,
        label=_label_for_count(rating_count),
        rating_count=rating_count,
        top_movies=titles,
    )


@router.get("/samples", response_model=list[ProfileCard])
def get_sample_profiles(limit: int = Query(6, le=10)):
    """Return a few random sample profiles for the registration picker."""
    chosen = random.sample(_sample_pool, min(limit, len(_sample_pool)))
    return [_build_card(cid) for cid in chosen]