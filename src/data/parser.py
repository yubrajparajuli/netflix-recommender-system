"""
Parser for Netflix Prize combined_data files.

The raw files use a block format:
    1:
    1488844,3,2005-09-06
    822109,5,2005-05-13
    2:
    ...

Each block starts with "movie_id:" followed by lines of
"customer_id,rating,date" until the next movie_id block.
"""

from pathlib import Path
from typing import Iterator


def parse_combined_data_file(filepath: Path) -> Iterator[tuple[int, int, int, str]]:
    """
    Parse a single combined_data_*.txt file.

    Yields:
        (movie_id, customer_id, rating, date) tuples
    """
    current_movie_id = None

    with open(filepath, "r") as f:
        for line in f:
            line = line.strip()
            if line.endswith(":"):
                current_movie_id = int(line[:-1])
            else:
                customer_id_str, rating_str, date = line.split(",")
                yield (
                    current_movie_id,
                    int(customer_id_str),
                    int(rating_str),
                    date,
                )


def parse_probe_file(filepath: Path) -> set[tuple[int, int]]:
    """
    Parse probe.txt into a set of (movie_id, customer_id) pairs.

    Used to split combined_data ratings into train/test sets.
    """
    probe_set = set()
    current_movie_id = None

    with open(filepath, "r") as f:
        for line in f:
            line = line.strip()
            if line.endswith(":"):
                current_movie_id = int(line[:-1])
            else:
                customer_id = int(line)
                probe_set.add((current_movie_id, customer_id))

    return probe_set