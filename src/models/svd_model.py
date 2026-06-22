"""
SVD Matrix Factorization model (scipy.sparse.linalg.svds based).
"""

import pickle

import numpy as np


class SVDModel:
    """Predicts rating using SVD-decomposed latent factors plus bias terms."""

    def __init__(
        self,
        U_sigma: np.ndarray,
        Vt: np.ndarray,
        global_mean: float,
        user_bias: dict[int, float],
        item_bias: dict[int, float],
        k: int,
    ):
        self.U_sigma = U_sigma
        self.Vt = Vt
        self.global_mean = global_mean
        self.user_bias = user_bias
        self.item_bias = item_bias
        self.k = k

    def predict(self, user_id: int, movie_id: int) -> float:
        baseline = (
            self.global_mean
            + self.user_bias.get(user_id, 0)
            + self.item_bias.get(movie_id, 0)
        )
        latent_score = np.dot(self.U_sigma[user_id], self.Vt[:, movie_id])
        predicted = baseline + latent_score
        return float(np.clip(predicted, 1, 5))
    
    def fold_in_user(self, ratings: list[tuple[int, int]], reg: float = 0.1) -> tuple[np.ndarray, float]:
        """
        Compute a new user's factor vector and bias from a small set of
        ratings, WITHOUT retraining the full model. The item_factors and
        item_bias stay completely fixed (frozen, already learned from the
        original 99M ratings); we solve only for this new user's
        50-dimensional taste vector and personal bias.

        Args:
            ratings: list of (movie_id, rating) tuples for the new user
            reg: regularization strength (higher = more conservative estimate
                 for users with very few ratings)

        Returns:
            (new_user_factors, new_user_bias)
        """
        if len(ratings) == 0:
            return np.zeros(self.k), 0.0

        movie_ids = np.array([m for m, _ in ratings])
        actual_ratings = np.array([r for _, r in ratings], dtype=np.float64)

        item_bias_for_ratings = self.item_bias[movie_ids]
        residuals = actual_ratings - self.global_mean - item_bias_for_ratings

        new_user_bias = float(np.mean(residuals))
        residuals_for_factors = residuals - new_user_bias

        V = self.item_factors[movie_ids]
        A = V.T @ V + reg * np.eye(self.k)
        b = V.T @ residuals_for_factors
        new_user_factors = np.linalg.solve(A, b)

        return new_user_factors, new_user_bias

    def predict_with_folded_factors(
        self, user_factors: np.ndarray, user_bias: float, movie_id: int
    ) -> float:
        """Predict a rating for a folded-in (new) user using their computed factors."""
        baseline = self.global_mean + user_bias + self.item_bias[movie_id]
        latent_score = np.dot(user_factors, self.item_factors[movie_id])
        predicted = baseline + latent_score
        return float(np.clip(predicted, 1, 5))

    @classmethod
    def load(cls, filepath) -> "SVDModel":
        with open(filepath, "rb") as f:
            data = pickle.load(f)
        return cls(
            data["U_sigma"],
            data["Vt"],
            data["global_mean"],
            data["user_bias_dict"],
            data["item_bias_dict"],
            data["k"],
        )