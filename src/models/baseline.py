"""
Baseline model: global mean + user bias + item bias.
"""

import numpy as np


class BaselineModel:
    """Predicts rating = global_mean + user_bias + item_bias."""

    def __init__(self, global_mean: float, user_bias: dict[int, float], item_bias: dict[int, float]):
        self.global_mean = global_mean
        self.user_bias = user_bias
        self.item_bias = item_bias

    def predict(self, user_id: int, movie_id: int) -> float:
        pred = (
            self.global_mean
            + self.user_bias.get(user_id, 0)
            + self.item_bias.get(movie_id, 0)
        )
        return float(np.clip(pred, 1, 5))

    @classmethod
    def load(cls, filepath) -> "BaselineModel":
        import pickle
        with open(filepath, "rb") as f:
            data = pickle.load(f)
        return cls(data["global_mean"], data["user_bias"], data["item_bias"])