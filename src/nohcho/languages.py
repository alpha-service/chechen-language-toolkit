"""Language registry.

One internal code per language; each provider maps it to its own code.
Chechen is the hub; Russian and English are the pivot pair.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Language:
    code: str  # internal canonical code (ISO 639-3)
    name_en: str
    name_native: str
    # Provider-specific codes. None => provider does not support this language.
    google: str | None
    yandex: str | None  # Yandex Translate code (che added ~Apr 2025)
    mms_tts: str | None  # facebook/mms-tts-<code>
    nllb: str | None  # FLORES-200 code, e.g. rus_Cyrl
    # NB: OPUS uses ISO 639-1 'ce' for Chechen, NOT 'che' — querying OPUS with
    # 'che' returns empty and falsely implies no data. Use 'ce' for OPUS.


CHECHEN = Language(
    code="che",
    name_en="Chechen",
    name_native="Нохчийн мотт",
    google="ce",
    yandex="che",  # Yandex Translate added Chechen ~Apr 2025 (first Nakh-Daghestanian lang).
    mms_tts="che",
    nllb=None,  # NLLB-200 base does NOT cover Chechen — fine-tune path only.
)
RUSSIAN = Language(
    code="rus",
    name_en="Russian",
    name_native="Русский",
    google="ru",
    yandex="ru",
    mms_tts="rus",
    nllb="rus_Cyrl",
)
ENGLISH = Language(
    code="eng",
    name_en="English",
    name_native="English",
    google="en",
    yandex="en",
    mms_tts="eng",
    nllb="eng_Latn",
)

_LANGUAGES: dict[str, Language] = {lang.code: lang for lang in (CHECHEN, RUSSIAN, ENGLISH)}

# Accept common aliases at the boundary so the CLI is forgiving.
_ALIASES: dict[str, str] = {
    "ce": "che",
    " ce": "che",
    "chechen": "che",
    "nohchiyn": "che",
    "ru": "rus",
    "russian": "rus",
    "en": "eng",
    "english": "eng",
}


def resolve(code: str) -> Language:
    """Resolve a user-supplied code/alias to a Language. Fail fast on unknown."""
    key = code.strip().lower()
    key = _ALIASES.get(key, key)
    if key not in _LANGUAGES:
        supported = ", ".join(sorted(_LANGUAGES))
        raise ValueError(f"Unknown language {code!r}. Supported: {supported} (+ aliases).")
    return _LANGUAGES[key]


def all_languages() -> list[Language]:
    return list(_LANGUAGES.values())
