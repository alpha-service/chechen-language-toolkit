"""Synthesizer factory — resolve a provider name to an instance, lazily."""

from __future__ import annotations

from collections.abc import Callable

from nohcho.tts.base import TTSError, TTSProvider


def _make_mms() -> TTSProvider:
    from nohcho.tts.mms_provider import MMSSynthesizer

    return MMSSynthesizer()


_BUILDERS: dict[str, Callable[[], TTSProvider]] = {
    "mms": _make_mms,
}


def get_synthesizer(name: str) -> TTSProvider:
    key = name.strip().lower()
    if key not in _BUILDERS:
        known = ", ".join(sorted(_BUILDERS))
        raise TTSError(f"Unknown tts provider {name!r}. Known: {known}.")
    return _BUILDERS[key]()


def available_providers() -> list[str]:
    return sorted(_BUILDERS)
