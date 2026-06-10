"""Translation providers."""

from nohcho.translate.base import TranslationProvider, TranslationResult
from nohcho.translate.registry import get_translator

__all__ = ["TranslationProvider", "TranslationResult", "get_translator"]
