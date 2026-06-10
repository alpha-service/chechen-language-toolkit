"""TTS provider contract. Engines return raw waveform + sample rate."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, runtime_checkable

from nohcho.languages import Language


class TTSError(RuntimeError):
    """Raised when a provider cannot synthesize speech."""


class LanguageUnsupported(TTSError):
    """The provider has no voice for this language."""


@dataclass(frozen=True)
class SpeechResult:
    # 1-D float32 PCM samples in [-1, 1].
    samples: object  # numpy.ndarray; typed loosely to avoid hard numpy import here
    sample_rate: int
    language: Language
    provider: str

    def save(self, path: str | Path) -> Path:
        import soundfile as sf

        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(path), self.samples, self.sample_rate)
        return path


@runtime_checkable
class TTSProvider(Protocol):
    name: str

    def supports(self, language: Language) -> bool: ...

    def synthesize(self, text: str, language: Language) -> SpeechResult:
        """Synthesize speech. Raise LanguageUnsupported if no voice exists."""
        ...
