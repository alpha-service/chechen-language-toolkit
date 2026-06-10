"""Translation provider contract.

Any engine (cloud API, local NLLB, future fine-tune) implements this Protocol.
The eval harness and CLI depend only on this surface.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from nohcho.languages import Language


class TranslationError(RuntimeError):
    """Raised when a provider cannot fulfil a translation request."""


class LanguagePairUnsupported(TranslationError):
    """The provider does not support this (source, target) pair."""


@dataclass(frozen=True)
class TranslationResult:
    text: str
    source: Language
    target: Language
    provider: str


@runtime_checkable
class TranslationProvider(Protocol):
    name: str

    def supports(self, source: Language, target: Language) -> bool:
        """True if this provider can translate source -> target."""
        ...

    def translate(self, text: str, source: Language, target: Language) -> TranslationResult:
        """Translate a single string. Raise LanguagePairUnsupported if it cannot."""
        ...
