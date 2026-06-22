"""
Data validation checks for train/test splits.
"""

import polars as pl


def check_duplicates(df: pl.DataFrame) -> int:
    """Return count of duplicate (movie_id, customer_id) pairs."""
    duplicates = df.filter(
        pl.struct(["movie_id", "customer_id"]).is_duplicated()
    )
    return duplicates.shape[0]


def check_rating_range(df: pl.DataFrame) -> tuple[int, int]:
    """Return (min_rating, max_rating) found in the data."""
    return df["rating"].min(), df["rating"].max()


def check_train_test_overlap(train_df: pl.DataFrame, test_df: pl.DataFrame) -> int:
    """
    Return count of (movie_id, customer_id) pairs present in BOTH
    train and test sets. Should be 0 - any overlap means data leakage.
    """
    train_pairs = set(zip(train_df["movie_id"].to_list(), train_df["customer_id"].to_list()))
    test_pairs = set(zip(test_df["movie_id"].to_list(), test_df["customer_id"].to_list()))
    return len(train_pairs & test_pairs)

def check_orphan_movie_ids(train_df: pl.DataFrame, movies_df: pl.DataFrame) -> int:
    """Return count of movie_ids in train_df that don't exist in movies_df."""
    train_movie_ids = set(train_df["movie_id"].unique().to_list())
    valid_movie_ids = set(movies_df["movie_id"].unique().to_list())
    return len(train_movie_ids - valid_movie_ids)


def check_cold_start(train_df: pl.DataFrame, test_df: pl.DataFrame) -> dict[str, int]:
    """
    Return counts of users/movies present in test but never seen in train
    (cold start cases the model has no information about).
    """
    train_users = set(train_df["customer_id"].unique().to_list())
    test_users = set(test_df["customer_id"].unique().to_list())
    cold_start_users = len(test_users - train_users)

    train_movies = set(train_df["movie_id"].unique().to_list())
    test_movies = set(test_df["movie_id"].unique().to_list())
    cold_start_movies = len(test_movies - train_movies)

    return {"cold_start_users": cold_start_users, "cold_start_movies": cold_start_movies}


def run_all_validations(train_df: pl.DataFrame, test_df: pl.DataFrame, movies_df: pl.DataFrame) -> dict:
    """Run all validation checks and return a summary dict."""
    min_r, max_r = check_rating_range(train_df)
    cold_start = check_cold_start(train_df, test_df)

    return {
        "train_duplicates": check_duplicates(train_df),
        "test_duplicates": check_duplicates(test_df),
        "rating_min": min_r,
        "rating_max": max_r,
        "train_test_overlap": check_train_test_overlap(train_df, test_df),
        "orphan_movie_ids": check_orphan_movie_ids(train_df, movies_df),
        **cold_start,
    }