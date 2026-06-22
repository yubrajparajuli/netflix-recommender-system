"""
Preprocessing functions: movie titles cleaning, bias computation,
and CustomerID remapping.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import polars as pl


def load_movie_titles(filepath: Path) -> pd.DataFrame:
    """
    Parse movie_titles.csv, handling titles that contain commas.

    Returns a DataFrame with columns: movie_id (int), year (float or NaN), title (str)
    """
    records = []
    with open(filepath, encoding="latin-1") as f:
        for line in f:
            parts = line.strip().split(",", 2)
            if len(parts) == 3:
                records.append(parts)

    movies_df = pd.DataFrame(records, columns=["movie_id", "year", "title"])
    movies_df["movie_id"] = movies_df["movie_id"].astype(int)
    movies_df["year"] = movies_df["year"].replace("NULL", np.nan)
    movies_df["year"] = pd.to_numeric(movies_df["year"], errors="coerce")

    return movies_df


def build_customer_id_map(customer_ids: set[int]) -> dict[int, int]:
    """
    Map original (sparse, gappy) customer IDs to sequential IDs
    starting from 0. This makes the user-movie matrix compact.
    """
    return {old_id: new_id for new_id, old_id in enumerate(sorted(customer_ids))}


def compute_global_mean(train_df: pl.DataFrame) -> float:
    """Compute the global mean rating from the training set."""
    return train_df["rating"].mean()


def compute_user_bias(train_df: pl.DataFrame, global_mean: float) -> dict[int, float]:
    """Compute per-user rating bias relative to the global mean."""
    user_bias_df = (
        train_df
        .group_by("customer_id")
        .agg((pl.mean("rating") - global_mean).alias("user_bias"))
    )
    return dict(zip(user_bias_df["customer_id"].to_list(), user_bias_df["user_bias"].to_list()))


def compute_item_bias(train_df: pl.DataFrame, global_mean: float) -> dict[int, float]:
    """Compute per-movie rating bias relative to the global mean."""
    item_bias_df = (
        train_df
        .group_by("movie_id")
        .agg((pl.mean("rating") - global_mean).alias("item_bias"))
    )
    return dict(zip(item_bias_df["movie_id"].to_list(), item_bias_df["item_bias"].to_list()))