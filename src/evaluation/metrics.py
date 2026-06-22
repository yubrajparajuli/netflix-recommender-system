"""
Evaluation metrics for rating prediction models.
"""

import numpy as np


def rmse(actual: np.ndarray, predicted: np.ndarray) -> float:
    """
    Root Mean Squared Error - the primary metric used in the
    Netflix Prize competition.
    """
    actual = np.asarray(actual)
    predicted = np.asarray(predicted)
    return float(np.sqrt(np.mean((actual - predicted) ** 2)))


def mae(actual: np.ndarray, predicted: np.ndarray) -> float:
    """Mean Absolute Error - a secondary, more interpretable metric."""
    actual = np.asarray(actual)
    predicted = np.asarray(predicted)
    return float(np.mean(np.abs(actual - predicted)))