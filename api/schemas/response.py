"""
Pydantic response models for the Netflix Recommender API.
"""

from pydantic import BaseModel


class MovieResponse(BaseModel):
    movie_id: int
    title: str
    year: int | None = None
    poster_url: str | None = None


class MovieListResponse(BaseModel):
    movies: list[MovieResponse]
    page: int
    limit: int
    total: int


class RecommendationItem(BaseModel):
    movie_id: int
    title: str
    year: int | None = None
    predicted_rating: float
    poster_url: str | None = None


class RecommendationResponse(BaseModel):
    user_id: int
    recommendations: list[RecommendationItem]


class UserHistoryItem(BaseModel):
    movie_id: int
    title: str
    rating: int


class UserHistoryResponse(BaseModel):
    user_id: int
    history: list[UserHistoryItem]
    total_rated: int


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool