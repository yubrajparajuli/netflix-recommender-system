"""
Train/test split logic using the Netflix Prize probe set.
"""

from pathlib import Path

import polars as pl

from src.data.parser import parse_combined_data_file, parse_probe_file
from src.data.preprocess import build_customer_id_map


def build_train_test_split(
    combined_data_files: list[Path],
    probe_file: Path,
) -> tuple[pl.DataFrame, pl.DataFrame, dict[int, int]]:
    """
    Parse all combined_data files and split them into train/test sets
    using the probe.txt file as the test set definition.

    Returns:
        (train_df, test_df, customer_id_map)
    """
    probe_set = parse_probe_file(probe_file)

    train_records = []
    test_records = []

    for filepath in combined_data_files:
        for movie_id, customer_id, rating, date in parse_combined_data_file(filepath):
            if (movie_id, customer_id) in probe_set:
                test_records.append((movie_id, customer_id, rating, date))
            else:
                train_records.append((movie_id, customer_id, rating, date))

    all_customer_ids = {r[1] for r in train_records} | {r[1] for r in test_records}
    customer_id_map = build_customer_id_map(all_customer_ids)

    train_df = pl.DataFrame({
        "movie_id": [r[0] for r in train_records],
        "customer_id": [customer_id_map[r[1]] for r in train_records],
        "rating": [r[2] for r in train_records],
        "date": [r[3] for r in train_records],
    })

    test_df = pl.DataFrame({
        "movie_id": [r[0] for r in test_records],
        "customer_id": [customer_id_map[r[1]] for r in test_records],
        "rating": [r[2] for r in test_records],
        "date": [r[3] for r in test_records],
    })

    return train_df, test_df, customer_id_map