"""
Item-based Collaborative Filtering model (bias-corrected version).
"""

import pickle

import numpy as np
from scipy.sparse import csr_matrix, load_npz


class ItemCFModel:
    """
    Predicts ratings using item-item similarity, weighted by bias-corrected
    deviations from each neighbor's own baseline estimate.
    """

    def __init__(
        self,
        item_similarity_matrix: csr_matrix,
        user_item_matrix: csr_matrix,
        global_mean: float,
        user_bias: dict[int, float],
        item_bias: dict[int, float],
        k_neighbors: int = 20,
    ):
        self.item_similarity_matrix = item_similarity_matrix
        self.user_item_matrix = user_item_matrix
        self.global_mean = global_mean
        self.user_bias = user_bias
        self.item_bias = item_bias
        self.k_neighbors = k_neighbors

    def predict(self, user_id: int, movie_id: int) -> float:
        baseline = (
            self.global_mean
            + self.user_bias.get(user_id, 0)
            + self.item_bias.get(movie_id, 0)
        )

        similar_scores = self.item_similarity_matrix[movie_id].toarray().flatten()
        user_ratings = self.user_item_matrix[user_id].toarray().flatten()

        rated_mask = user_ratings > 0
        similar_scores_rated = similar_scores * rated_mask

        top_k_idx = np.argsort(similar_scores_rated)[-self.k_neighbors:]
        top_k_sim = similar_scores_rated[top_k_idx]
        top_k_ratings = user_ratings[top_k_idx]

        if top_k_sim.sum() == 0:
            return float(np.clip(baseline, 1, 5))

        deviations = np.array([
            top_k_ratings[idx] - (
                self.global_mean
                + self.user_bias.get(user_id, 0)
                + self.item_bias.get(neighbor_movie_id, 0)
            )
            for idx, neighbor_movie_id in enumerate(top_k_idx)
        ])

        weighted_deviation = np.dot(top_k_sim, deviations) / top_k_sim.sum()
        predicted = baseline + weighted_deviation
        return float(np.clip(predicted, 1, 5))

    @classmethod
    def load(cls, similarity_filepath, metadata_filepath, user_item_matrix: csr_matrix) -> "ItemCFModel":
        item_similarity_matrix = load_npz(similarity_filepath)
        with open(metadata_filepath, "rb") as f:
            metadata = pickle.load(f)
        return cls(
            item_similarity_matrix,
            user_item_matrix,
            metadata["global_mean"],
            metadata["user_bias_dict"],
            metadata["item_bias_dict"],
            metadata["k_neighbors"],
        )