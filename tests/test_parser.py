"""
Unit tests for src/data/parser.py
"""

from src.data.parser import parse_combined_data_file, parse_probe_file


def test_parse_combined_data_file(tmp_path):
    sample_file = tmp_path / "sample.txt"
    sample_file.write_text(
        "1:\n"
        "1488844,3,2005-09-06\n"
        "822109,5,2005-05-13\n"
        "2:\n"
        "30878,4,2005-12-26\n"
    )

    results = list(parse_combined_data_file(sample_file))

    assert len(results) == 3
    assert results[0] == (1, 1488844, 3, "2005-09-06")
    assert results[1] == (1, 822109, 5, "2005-05-13")
    assert results[2] == (2, 30878, 4, "2005-12-26")


def test_parse_probe_file(tmp_path):
    sample_file = tmp_path / "probe.txt"
    sample_file.write_text(
        "1:\n"
        "30878\n"
        "2647871\n"
        "2:\n"
        "14756\n"
    )

    probe_set = parse_probe_file(sample_file)

    assert len(probe_set) == 3
    assert (1, 30878) in probe_set
    assert (1, 2647871) in probe_set
    assert (2, 14756) in probe_set
    assert (1, 14756) not in probe_set