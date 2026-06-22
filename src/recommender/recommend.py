"""
Generate top-N movie recommendations for a user using a trained model.
"""

import polars as pl


def get_recommendations(
    user_id: int,
    model,
    movies_df: pl.DataFrame,
    train_df: pl.DataFrame,
    n: int = 10,
) -> pl.DataFrame:
    """
    Recommend the top-N highest-predicted-rating movies for a user,
    excluding movies they've already rated.

    Args:
        user_id: the user to generate recommendations for
        model: any model with a .predict(user_id, movie_id) method
        movies_df: DataFrame with movie_id, year, title
        train_df: DataFrame used to find already-rated movies to exclude
        n: number of recommendations to return

    Returns:
        DataFrame with title, year, predicted_rating, sorted descending
    """
    rated_movies = set(
        train_df.filter(pl.col("customer_id") == user_id)["movie_id"].to_list()
    )

    all_movie_ids = movies_df["movie_id"].to_list()
    candidate_movies = [m for m in all_movie_ids if m not in rated_movies]

    predictions = [
        (movie_id, model.predict(user_id, movie_id))
        for movie_id in candidate_movies
    ]
    predictions.sort(key=lambda x: x[1], reverse=True)
    top_n = predictions[:n]

    result_ids = [p[0] for p in top_n]
    score_map = dict(top_n)

    rec_df = movies_df.filter(pl.col("movie_id").is_in(result_ids))
    rec_df = rec_df.with_columns(
        pl.col("movie_id").replace_strict(score_map).alias("predicted_rating")
    ).sort("predicted_rating", descending=True)

    return rec_df