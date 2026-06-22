"""
Funk-SVD (SGD-based) Matrix Factorization model.

Note: this file is named als_model.py to match the original project
structure, but the algorithm implemented is Funk-SVD (stochastic
gradient descent), not Alternating Least Squares. The `implicit`
library's ALS is built for implicit feedback and was found unsuitable
for explicit 1-5 star rating prediction (see notebook 07 for details).
"""

import pickle

import numpy as np
from numba import njit


@njit
def _train_funk_svd_numba(user_ids, movie_ids, ratings, n_users, n_movies,
                            k, n_epochs, lr, reg, global_mean):
    user_factors = np.random.normal(0, 0.1, (n_users, k))
    item_factors = np.random.normal(0, 0.1, (n_movies, k))
    user_bias = np.zeros(n_users)
    item_bias = np.zeros(n_movies)

    n_samples = len(ratings)

    for epoch in range(n_epochs):
        for idx in range(n_samples):
            u = user_ids[idx]
            i = movie_ids[idx]
            r = ratings[idx]

            pred = global_mean + user_bias[u] + item_bias[i] + np.dot(user_factors[u], item_factors[i])
            err = r - pred

            user_bias[u] += lr * (err - reg * user_bias[u])
            item_bias[i] += lr * (err - reg * item_bias[i])

            uf_old = user_factors[u].copy()
            user_factors[u] += lr * (err * item_factors[i] - reg * user_factors[u])
            item_factors[i] += lr * (err * uf_old - reg * item_factors[i])

    return user_factors, item_factors, user_bias, item_bias


class FunkSVDModel:
    """Predicts rating using SGD-trained latent factors plus bias terms."""

    def __init__(
        self,
        user_factors: np.ndarray,
        item_factors: np.ndarray,
        user_bias: np.ndarray,
        item_bias: np.ndarray,
        global_mean: float,
        k: int,
        epochs: int,
    ):
        self.user_factors = user_factors
        self.item_factors = item_factors
        self.user_bias = user_bias
        self.item_bias = item_bias
        self.global_mean = global_mean
        self.k = k
        self.epochs = epochs

    def predict(self, user_id: int, movie_id: int) -> float:
        baseline = self.global_mean + self.user_bias[user_id] + self.item_bias[movie_id]
        latent_score = np.dot(self.user_factors[user_id], self.item_factors[movie_id])
        predicted = baseline + latent_score
        return float(np.clip(predicted, 1, 5))

    def fold_in_user(self, ratings, reg: float = 0.1):
        """Compute a new user's factor vector and bias from a small set of
        ratings, without retraining the full model. item_factors and
        item_bias stay fixed; we solve only for this user's taste vector."""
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

    def predict_with_folded_factors(self, user_factors, user_bias: float, movie_id: int) -> float:
        """Predict a rating for a folded-in (new) user using their computed factors."""
        baseline = self.global_mean + user_bias + self.item_bias[movie_id]
        latent_score = np.dot(user_factors, self.item_factors[movie_id])
        predicted = baseline + latent_score
        return float(np.clip(predicted, 1, 5))

    def predict_batch(self, user_id: int, movie_ids: np.ndarray) -> np.ndarray:
        """Vectorized prediction for one existing dataset user across many movies at once."""
        baseline = self.global_mean + self.user_bias[user_id] + self.item_bias[movie_ids]
        latent_scores = self.item_factors[movie_ids] @ self.user_factors[user_id]
        predicted = baseline + latent_scores
        return np.clip(predicted, 1, 5)

    def predict_batch_folded(self, user_factors, user_bias: float, movie_ids: np.ndarray) -> np.ndarray:
        """Vectorized prediction for a folded-in user across many movies at once."""
        baseline = self.global_mean + user_bias + self.item_bias[movie_ids]
        latent_scores = self.item_factors[movie_ids] @ user_factors
        predicted = baseline + latent_scores
        return np.clip(predicted, 1, 5)

    @classmethod
    def train(
        cls,
        user_ids: np.ndarray,
        movie_ids: np.ndarray,
        ratings: np.ndarray,
        n_users: int,
        n_movies: int,
        k: int = 50,
        n_epochs: int = 15,
        lr: float = 0.005,
        reg: float = 0.02,
    ) -> "FunkSVDModel":
        global_mean = float(ratings.mean())
        user_factors, item_factors, user_bias, item_bias = _train_funk_svd_numba(
            user_ids, movie_ids, ratings, n_users, n_movies,
            k, n_epochs, lr, reg, global_mean
        )
        return cls(user_factors, item_factors, user_bias, item_bias, global_mean, k, n_epochs)

    @classmethod
    def load(cls, filepath) -> "FunkSVDModel":
        with open(filepath, "rb") as f:
            data = pickle.load(f)
        return cls(
            data["user_factors"],
            data["item_factors"],
            data["user_bias"],
            data["item_bias"],
            data["global_mean"],
            data["k"],
            data["epochs"],
        )

    def save(self, filepath) -> None:
        with open(filepath, "wb") as f:
            pickle.dump({
                "user_factors": self.user_factors,
                "item_factors": self.item_factors,
                "user_bias": self.user_bias,
                "item_bias": self.item_bias,
                "global_mean": self.global_mean,
                "k": self.k,
                "epochs": self.epochs,
            }, f)