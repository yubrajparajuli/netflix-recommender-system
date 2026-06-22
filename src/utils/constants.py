"""
Project-wide constants: file paths for raw, interim, and processed data.
"""

from pathlib import Path

# Base data directories
DATA_DIR = Path("data/raw")
INTERIM_DIR = Path("data/interim")
PROCESSED_DIR = Path("data/processed")
MODELS_DIR = Path("models")

# Raw input files
COMBINED_DATA_FILES = [
    DATA_DIR / "combined_data_1.txt",
    DATA_DIR / "combined_data_2.txt",
    DATA_DIR / "combined_data_3.txt",
    DATA_DIR / "combined_data_4.txt",
]
MOVIE_TITLES_FILE = DATA_DIR / "movie_titles.csv"
PROBE_FILE = DATA_DIR / "probe.txt"
QUALIFYING_FILE = DATA_DIR / "qualifying.txt"

# Processed output files
TRAIN_FILE = PROCESSED_DIR / "train.parquet"
TEST_FILE = PROCESSED_DIR / "test.parquet"
MOVIES_FILE = PROCESSED_DIR / "movies.parquet"

# Model files
BASELINE_MODEL_FILE = MODELS_DIR / "baseline" / "baseline_mean_bias.pkl"
ITEM_CF_SIMILARITY_FILE = MODELS_DIR / "item_cf" / "item_similarity_matrix.npz"
ITEM_CF_METADATA_FILE = MODELS_DIR / "item_cf" / "item_cf_metadata.pkl"
SVD_MODEL_FILE = MODELS_DIR / "svd" / "svd_k60.pkl"
FUNK_SVD_MODEL_FILE = MODELS_DIR / "als" / "funk_svd_k50_e15.pkl"