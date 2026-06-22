"""
Netflix Recommender API - main application entry point.
"""

from contextlib import asynccontextmanager

import polars as pl
from fastapi import FastAPI

from api.database import init_db, SessionLocal
from api.middleware.cors import add_cors_middleware
from api.routes import auth, movies, profiles, ratings, recommendations
from src.models.als_model import FunkSVDModel
from src.utils.constants import MODELS_DIR, PROCESSED_DIR


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: load model and data ONCE
    print("Loading model and data...")

    model = FunkSVDModel.load(MODELS_DIR / "best_model" / "model.pkl")

    train_df = pl.read_parquet(PROCESSED_DIR / "train.parquet")
    movies_df = pl.read_parquet(PROCESSED_DIR / "movies.parquet")

    movie_popularity_df = (
        train_df
        .group_by("movie_id")
        .agg(
            pl.len().alias("rating_count"),
            pl.mean("rating").alias("avg_rating"),
        )
        .join(movies_df.select(["movie_id", "title", "year"]), on="movie_id")
    )

    # Attach to route modules
    movies.movies_df = movies_df
    movies.movie_popularity_df = movie_popularity_df
    profiles.train_df = train_df
    profiles.movies_df = movies_df
    profiles.build_sample_pool()

    recommendations.model = model
    recommendations.movies_df = movies_df
    recommendations.train_df = train_df
    recommendations.movie_popularity_df = movie_popularity_df
    recommendations.get_db_session = SessionLocal

    init_db()

    print("Startup complete.")
    yield
    print("Shutting down.")


app = FastAPI(title="Netflix Recommender API", lifespan=lifespan)

add_cors_middleware(app)

app.include_router(auth.router)
app.include_router(movies.router)
app.include_router(profiles.router)
app.include_router(ratings.router)
app.include_router(recommendations.router)


@app.get("/health")
def health_check():
    return {"status": "ok", "model_loaded": recommendations.model is not None}