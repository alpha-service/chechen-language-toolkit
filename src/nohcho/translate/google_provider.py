"""Google Cloud Translation provider — baseline that supports Chechen (ce)."""

from __future__ import annotations

import logging

from nohcho.languages import Language
from nohcho.translate.base import (
    LanguagePairUnsupported,
    TranslationError,
    TranslationResult,
)

logger = logging.getLogger(__name__)


class GoogleTranslator:
    name = "google"

    def __init__(self) -> None:
        # Imported lazily so the base install does not require the google extra.
        try:
            from google.cloud import translate_v2 as translate
        except ImportError as exc:  # pragma: no cover - import guard
            raise TranslationError(
                "google-cloud-translate not installed. Run: pip install -e '.[google]' "
                "and set GOOGLE_APPLICATION_CREDENTIALS."
            ) from exc
        self._client = translate.Client()

    def supports(self, source: Language, target: Language) -> bool:
        return source.google is not None and target.google is not None

    def translate(self, text: str, source: Language, target: Language) -> TranslationResult:
        if not self.supports(source, target):
            raise LanguagePairUnsupported(f"google cannot map {source.code}->{target.code}")
        try:
            resp = self._client.translate(
                text,
                source_language=source.google,
                target_language=target.google,
                format_="text",
            )
        except Exception as exc:  # network / auth / quota
            raise TranslationError(f"google translate call failed: {exc}") from exc
        return TranslationResult(
            text=resp["translatedText"],
            source=source,
            target=target,
            provider=self.name,
        )
