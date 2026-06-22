"""
Movie browsing and search routes.
"""

from fastapi import APIRouter, HTTPException, Query

from api.schemas.response import MovieListResponse, MovieResponse
from api.tmdb import get_poster_url

router = APIRouter(prefix="/movies", tags=["movies"])

# These will be set by main.py at startup
movies_df = None
movie_popularity_df = None


def _to_movie_response(row: dict) -> MovieResponse:
    year = int(row["year"]) if row["year"] is not None else None
    return MovieResponse(
        movie_id=row["movie_id"],
        title=row["title"],
        year=year,
        poster_url=get_poster_url(row["title"], year),
    )


@router.get("/trending", response_model=MovieListResponse)
def get_trending_movies(limit: int = Query(20, le=100)):
    """Return the most popular movies, used as fallback for new users."""
    top_movies = movie_popularity_df.sort("rating_count", descending=True).head(limit)

    movies = [_to_movie_response(row) for row in top_movies.iter_rows(named=True)]

    return MovieListResponse(movies=movies, page=1, limit=limit, total=len(movies))


@router.get("/top-rated", response_model=MovieListResponse)
def get_top_rated_movies(limit: int = Query(20, le=100)):
    """Return movies with the highest average rating (min 1000 ratings to avoid noise)."""
    top_rated = (
        movie_popularity_df
        .filter(movie_popularity_df["rating_count"] >= 1000)
        .sort("avg_rating", descending=True)
        .head(limit)
    )

    movies = [_to_movie_response(row) for row in top_rated.iter_rows(named=True)]

    return MovieListResponse(movies=movies, page=1, limit=limit, total=len(movies))


@router.get("/recent", response_model=MovieListResponse)
def get_recent_movies(limit: int = Query(20, le=100)):
    """Return the most recently released movies in the catalog."""
    recent = (
        movies_df
        .drop_nulls(subset=["year"])
        .sort("year", descending=True)
        .head(limit)
    )

    movies = [_to_movie_response(row) for row in recent.iter_rows(named=True)]

    return MovieListResponse(movies=movies, page=1, limit=limit, total=len(movies))


@router.get("/hidden-gems", response_model=MovieListResponse)
def get_hidden_gems(limit: int = Query(20, le=100)):
    """Return highly-rated movies with fewer ratings (long tail discoveries)."""
    gems = (
        movie_popularity_df
        .filter(
            (movie_popularity_df["rating_count"] >= 100) &
            (movie_popularity_df["rating_count"] < 2000) &
            (movie_popularity_df["avg_rating"] >= 4.0)
        )
        .sort("avg_rating", descending=True)
        .head(limit)
    )

    movies = [_to_movie_response(row) for row in gems.iter_rows(named=True)]

    return MovieListResponse(movies=movies, page=1, limit=limit, total=len(movies))


@router.get("/search", response_model=MovieListResponse)
def search_movies(q: str = Query(..., min_length=1), limit: int = Query(20, le=100)):
    """Search movies by title (case-insensitive substring match)."""
    matches = movies_df.filter(
        movies_df["title"].str.to_lowercase().str.contains(q.lower())
    ).head(limit)

    movies = [_to_movie_response(row) for row in matches.iter_rows(named=True)]

    return MovieListResponse(movies=movies, page=1, limit=limit, total=len(movies))


@router.get("", response_model=MovieListResponse)
def list_movies(page: int = Query(1, ge=1), limit: int = Query(20, le=100)):
    """Paginated list of all movies."""
    offset = (page - 1) * limit
    page_movies = movies_df.slice(offset, limit)

    movies = [_to_movie_response(row) for row in page_movies.iter_rows(named=True)]

    return MovieListResponse(movies=movies, page=page, limit=limit, total=movies_df.shape[0])


@router.get("/{movie_id}", response_model=MovieResponse)
def get_movie(movie_id: int):
    """Get details for a single movie."""
    result = movies_df.filter(movies_df["movie_id"] == movie_id)
    if result.shape[0] == 0:
        raise HTTPException(status_code=404, detail="Movie not found")

    row = result.row(0, named=True)
    return _to_movie_response(row)