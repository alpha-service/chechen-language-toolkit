"""Corpus-level translation metrics via sacrebleu.

chrF is the primary signal for Chechen: it is character-level, so it stays
meaningful on a morphologically rich, low-resource language where BLEU is noisy.
"""

from __future__ import annotations

from dataclasses import dataclass

import sacrebleu


@dataclass(frozen=True)
class TranslationScores:
    bleu: float
    chrf: float
    n: int


def score_corpus(hypotheses: list[str], references: list[str]) -> TranslationScores:
    if len(hypotheses) != len(references):
        raise ValueError(f"hyp/ref length mismatch: {len(hypotheses)} != {len(references)}")
    if not hypotheses:
        raise ValueError("nothing to score: empty hypotheses")

    refs = [references]  # sacrebleu expects a list of reference streams
    bleu = sacrebleu.corpus_bleu(hypotheses, refs).score
    chrf = sacrebleu.corpus_chrf(hypotheses, refs).score
    return TranslationScores(bleu=round(bleu, 2), chrf=round(chrf, 2), n=len(hypotheses))
