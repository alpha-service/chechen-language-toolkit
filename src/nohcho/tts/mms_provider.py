"""Meta MMS-TTS provider.

facebook/mms-tts-che is an open VITS checkpoint for Chechen — our speech
baseline. One model is loaded per language and cached for reuse.
"""

from __future__ import annotations

import logging

from nohcho.languages import Language
from nohcho.tts.base import LanguageUnsupported, SpeechResult, TTSError

logger = logging.getLogger(__name__)


class MMSSynthesizer:
    name = "mms"

    def __init__(self, device: str = "cpu") -> None:
        try:
            import torch  # noqa: F401
            from transformers import VitsModel, VitsTokenizer  # noqa: F401
        except ImportError as exc:  # pragma: no cover - import guard
            raise TTSError(
                "transformers/torch not installed. Run: pip install -e '.[local]'."
            ) from exc
        self._device = device
        self._cache: dict[str, tuple] = {}

    def supports(self, language: Language) -> bool:
        return language.mms_tts is not None

    def _load(self, language: Language):
        code = language.mms_tts
        if code not in self._cache:
            from transformers import VitsModel, VitsTokenizer

            model_id = f"facebook/mms-tts-{code}"
            logger.info("loading %s", model_id)
            model = VitsModel.from_pretrained(model_id).to(self._device)
            tokenizer = VitsTokenizer.from_pretrained(model_id)
            self._cache[code] = (model, tokenizer)
        return self._cache[code]

    def synthesize(self, text: str, language: Language) -> SpeechResult:
        if not self.supports(language):
            raise LanguageUnsupported(f"mms has no voice for {language.code}")
        import torch

        model, tokenizer = self._load(language)
        inputs = tokenizer(text, return_tensors="pt").to(self._device)
        with torch.no_grad():
            output = model(**inputs).waveform
        samples = output.squeeze().cpu().numpy()
        return SpeechResult(
            samples=samples,
            sample_rate=model.config.sampling_rate,
            language=language,
            provider=self.name,
        )
