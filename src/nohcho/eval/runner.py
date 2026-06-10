"""Translation eval runner: corpus in -> provider translate -> scores out."""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass
from pathlib import Path

from nohcho.data.corpus import load_parallel_tsv
from nohcho.eval.translation_metrics import TranslationScores, score_corpus
from nohcho.languages import Language
from nohcho.translate.base import LanguagePairUnsupported, TranslationProvider

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class TranslationEvalReport:
    provider: str
    source: str
    target: str
    scores: TranslationScores
    failures: int
    samples: list[dict]  # first few hyp/ref rows for eyeballing

    def to_json(self, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "provider": self.provider,
            "source": self.source,
            "target": self.target,
            "scores": asdict(self.scores),
            "failures": self.failures,
            "samples": self.samples,
        }
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return path


def evaluate_translation(
    provider: TranslationProvider,
    corpus_path: str | Path,
    source: Language,
    target: Language,
    limit: int | None = None,
    preview: int = 5,
) -> TranslationEvalReport:
    """Translate the source side of a parallel corpus and score against the target side."""
    if not provider.supports(source, target):
        raise LanguagePairUnsupported(
            f"{provider.name} does not support {source.code}->{target.code}"
        )

    pairs = load_parallel_tsv(corpus_path)
    if limit is not None:
        pairs = pairs[:limit]

    hypotheses: list[str] = []
    references: list[str] = []
    failures = 0
    for pair in pairs:
        try:
            result = provider.translate(pair.source, source, target)
        except Exception as exc:  # keep going; one bad line should not kill a run
            logger.warning("translate failed for %r: %s", pair.source[:40], exc)
            failures += 1
            continue
        hypotheses.append(result.text)
        references.append(pair.target)

    scores = score_corpus(hypotheses, references)
    samples = [{"hyp": h, "ref": r} for h, r in list(zip(hypotheses, references, strict=False))[:preview]]
    return TranslationEvalReport(
        provider=provider.name,
        source=source.code,
        target=target.code,
        scores=scores,
        failures=failures,
        samples=samples,
    )
