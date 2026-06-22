"""
Unit tests for src/evaluation/metrics.py
"""

import numpy as np

from src.evaluation.metrics import mae, rmse


def test_rmse_perfect_prediction():
    actual = np.array([1, 2, 3, 4, 5])
    predicted = np.array([1, 2, 3, 4, 5])
    assert rmse(actual, predicted) == 0.0


def test_rmse_known_value():
    actual = np.array([3, 3])
    predicted = np.array([1, 5])
    # errors: -2, 2 -> squared: 4, 4 -> mean: 4 -> sqrt: 2
    assert rmse(actual, predicted) == 2.0


def test_mae_perfect_prediction():
    actual = np.array([1, 2, 3])
    predicted = np.array([1, 2, 3])
    assert mae(actual, predicted) == 0.0


def test_mae_known_value():
    actual = np.array([3, 3])
    predicted = np.array([1, 5])
    # errors: 2, 2 -> mean: 2
    assert mae(actual, predicted) == 2.0


def test_rmse_penalizes_large_errors_more_than_mae():
    actual = np.array([3, 3, 3, 3])
    predicted_small_errors = np.array([4, 4, 4, 4])
    predicted_one_large_error = np.array([4, 3, 3, 6])

    rmse_small = rmse(actual, predicted_small_errors)
    rmse_large = rmse(actual, predicted_one_large_error)

    assert rmse_large > rmse_small