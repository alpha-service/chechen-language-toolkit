import pytest

from nohcho.eval.translation_metrics import score_corpus


def test_perfect_match_scores_high():
    # Sentences need >=4 tokens for BLEU's 4-gram precision to be defined;
    # on shorter input BLEU collapses to 0 — which is why chrF is primary.
    refs = [
        "я изучаю чеченский язык каждый день",
        "сегодня у нас всё хорошо дома",
    ]
    scores = score_corpus(refs, refs)
    assert scores.n == 2
    assert scores.bleu > 99.0
    assert scores.chrf > 99.0


def test_length_mismatch_fails():
    with pytest.raises(ValueError):
        score_corpus(["a"], ["a", "b"])


def test_empty_fails():
    with pytest.raises(ValueError):
        score_corpus([], [])
