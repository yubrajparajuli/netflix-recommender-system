"""
Integration tests: confirm models, evaluator, and metrics work together.
"""

import numpy as np

from src.evaluation.evaluator import evaluate_model
from src.models.baseline import BaselineModel
import polars as pl


def test_baseline_model_predict_in_valid_range():
    model = BaselineModel(
        global_mean=3.6,
        user_bias={0: 0.5, 1: -0.3},
        item_bias={10: 0.2, 20: -0.1},
    )

    pred = model.predict(user_id=0, movie_id=10)
    assert 1 <= pred <= 5


def test_baseline_model_handles_unseen_user_and_movie():
    model = BaselineModel(
        global_mean=3.6,
        user_bias={0: 0.5},
        item_bias={10: 0.2},
    )

    # user_id=999 and movie_id=999 were never seen during training
    pred = model.predict(user_id=999, movie_id=999)
    assert pred == 3.6  # falls back to global mean only


def test_evaluate_model_with_baseline():
    model = BaselineModel(
        global_mean=3.6,
        user_bias={0: 0.0, 1: 0.0},
        item_bias={10: 0.0, 20: 0.0},
    )

    test_df = pl.DataFrame({
        "customer_id": [0, 1],
        "movie_id": [10, 20],
        "rating": [4, 3],
    })

    scores = evaluate_model(test_df, model.predict)

    assert "rmse" in scores
    assert "mae" in scores
    assert scores["rmse"] >= 0
    assert scores["mae"] >= 0