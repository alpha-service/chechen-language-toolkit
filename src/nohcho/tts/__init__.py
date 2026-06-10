"""Text-to-speech providers."""

from nohcho.tts.base import SpeechResult, TTSProvider
from nohcho.tts.registry import get_synthesizer

__all__ = ["SpeechResult", "TTSProvider", "get_synthesizer"]
