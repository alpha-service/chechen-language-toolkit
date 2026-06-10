import pytest

from nohcho.data.corpus import load_parallel_tsv


def test_loads_valid_corpus(tmp_path):
    p = tmp_path / "c.tsv"
    p.write_text("# comment\nСалам\tПривет\n\nМарша\tЗдравствуй\n", encoding="utf-8")
    pairs = load_parallel_tsv(p)
    assert len(pairs) == 2
    assert pairs[0].source == "Салам"
    assert pairs[0].target == "Привет"


def test_malformed_line_fails(tmp_path):
    p = tmp_path / "bad.tsv"
    p.write_text("only one column\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_parallel_tsv(p)


def test_missing_file_fails(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_parallel_tsv(tmp_path / "nope.tsv")
