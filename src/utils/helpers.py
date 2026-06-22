"""
Shared helper functions used across notebooks, API, and scripts.
"""

from pathlib import Path

import polars as pl
from scipy.sparse import csr_matrix

from src.utils.constants import PROCESSED_DIR


def load_train_test_movies(
    processed_dir: Path = PROCESSED_DIR,
) -> tuple[pl.DataFrame, pl.DataFrame, pl.DataFrame]:
    """
    Load the standard train, test, and movies parquet files.

    Returns:
        (train_df, test_df, movies_df)
    """
    train_df = pl.read_parquet(processed_dir / "train.parquet")
    test_df = pl.read_parquet(processed_dir / "test.parquet")
    movies_df = pl.read_parquet(processed_dir / "movies.parquet")
    return train_df, test_df, movies_df


def build_user_item_matrix(train_df: pl.DataFrame) -> csr_matrix:
    """
    Build a sparse user-item ratings matrix from the training data.
    Used by Item-CF for neighbor lookups.
    """
    n_users = train_df["customer_id"].max() + 1
    n_movies = train_df["movie_id"].max() + 1

    rows = train_df["customer_id"].to_numpy()
    cols = train_df["movie_id"].to_numpy()
    data = train_df["rating"].to_numpy()

    return csr_matrix((data, (rows, cols)), shape=(n_users, n_movies))