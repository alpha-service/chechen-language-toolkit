"""Translator factory — resolve a provider name to an instance, lazily."""

from __future__ import annotations

from collections.abc import Callable

from nohcho.translate.base import TranslationError, TranslationProvider


def _make_google() -> TranslationProvider:
    from nohcho.translate.google_provider import GoogleTranslator

    return GoogleTranslator()


def _make_nllb() -> TranslationProvider:
    from nohcho.translate.nllb_provider import NLLBTranslator

    return NLLBTranslator()


_BUILDERS: dict[str, Callable[[], TranslationProvider]] = {
    "google": _make_google,
    "nllb": _make_nllb,
}


def get_translator(name: str) -> TranslationProvider:
    key = name.strip().lower()
    if key not in _BUILDERS:
        known = ", ".join(sorted(_BUILDERS))
        raise TranslationError(f"Unknown translate provider {name!r}. Known: {known}.")
    return _BUILDERS[key]()


def available_providers() -> list[str]:
    return sorted(_BUILDERS)
