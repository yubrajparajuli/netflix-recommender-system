"""
Unit tests for src/recommender/recommend.py
"""

import polars as pl

from src.recommender.recommend import get_recommendations


class MockModel:
    """A simple mock model that predicts higher ratings for higher movie_ids."""

    def predict(self, user_id: int, movie_id: int) -> float:
        return float(movie_id) % 5 + 1


def test_get_recommendations_excludes_rated_movies():
    movies_df = pl.DataFrame({
        "movie_id": [1, 2, 3, 4, 5],
        "year": [2000, 2001, 2002, 2003, 2004],
        "title": ["A", "B", "C", "D", "E"],
    })

    train_df = pl.DataFrame({
        "customer_id": [0, 0, 1],
        "movie_id": [1, 2, 3],
        "rating": [5, 4, 3],
        "date": ["2005-01-01", "2005-01-02", "2005-01-03"],
    })

    model = MockModel()
    recs = get_recommendations(user_id=0, model=model, movies_df=movies_df, train_df=train_df, n=2)

    rec_ids = recs["movie_id"].to_list()
    assert 1 not in rec_ids
    assert 2 not in rec_ids
    assert len(recs) == 2


def test_get_recommendations_returns_n_results():
    movies_df = pl.DataFrame({
        "movie_id": [1, 2, 3, 4, 5],
        "year": [2000, 2001, 2002, 2003, 2004],
        "title": ["A", "B", "C", "D", "E"],
    })

    train_df = pl.DataFrame({
        "customer_id": [0],
        "movie_id": [1],
        "rating": [5],
        "date": ["2005-01-01"],
    })

    model = MockModel()
    recs = get_recommendations(user_id=0, model=model, movies_df=movies_df, train_df=train_df, n=3)

    assert len(recs) == 3


def test_get_recommendations_sorted_descending():
    movies_df = pl.DataFrame({
        "movie_id": [1, 2, 3],
        "year": [2000, 2001, 2002],
        "title": ["A", "B", "C"],
    })

    train_df = pl.DataFrame({
        "customer_id": [],
        "movie_id": [],
        "rating": [],
        "date": [],
    }, schema={"customer_id": pl.Int64, "movie_id": pl.Int64, "rating": pl.Int64, "date": pl.Utf8})

    model = MockModel()
    recs = get_recommendations(user_id=0, model=model, movies_df=movies_df, train_df=train_df, n=3)

    scores = recs["predicted_rating"].to_list()
    assert scores == sorted(scores, reverse=True)