"""
Generic evaluator for scoring a model's predictions against a test set.
"""

from typing import Callable

import numpy as np
import polars as pl

from src.evaluation.metrics import mae, rmse


def evaluate_model(
    test_df: pl.DataFrame,
    predict_fn: Callable[[int, int], float],
) -> dict[str, float]:
    """
    Evaluate a model by calling predict_fn(user_id, movie_id) for every
    row in test_df, then computing RMSE and MAE against actual ratings.

    Args:
        test_df: DataFrame with columns customer_id, movie_id, rating
        predict_fn: function taking (user_id, movie_id) -> predicted rating

    Returns:
        dict with keys "rmse" and "mae"
    """
    actual = test_df["rating"].to_numpy()
    user_ids = test_df["customer_id"].to_numpy()
    movie_ids = test_df["movie_id"].to_numpy()

    predicted = np.array([
        predict_fn(u, m) for u, m in zip(user_ids, movie_ids)
    ])

    return {
        "rmse": rmse(actual, predicted),
        "mae": mae(actual, predicted),
    }