"""Local NLLB-200 provider.

NLLB-200 covers Russian/English but NOT Chechen out of the box. This provider
exists as the seam for the fine-tune path: load a base checkpoint now for
ru<->en sanity, swap `model_id` to your Chechen-adapted checkpoint later.
"""

from __future__ import annotations

import logging

from nohcho.languages import Language
from nohcho.translate.base import (
    LanguagePairUnsupported,
    TranslationError,
    TranslationResult,
)

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "facebook/nllb-200-distilled-600M"


class NLLBTranslator:
    name = "nllb"

    def __init__(self, model_id: str = DEFAULT_MODEL, device: str = "cpu") -> None:
        try:
            from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
        except ImportError as exc:  # pragma: no cover - import guard
            raise TranslationError(
                "transformers/torch not installed. Run: pip install -e '.[local]'."
            ) from exc
        self._device = device
        self._tokenizer = AutoTokenizer.from_pretrained(model_id)
        self._model = AutoModelForSeq2SeqLM.from_pretrained(model_id).to(device)

    def supports(self, source: Language, target: Language) -> bool:
        return source.nllb is not None and target.nllb is not None

    def translate(self, text: str, source: Language, target: Language) -> TranslationResult:
        if not self.supports(source, target):
            raise LanguagePairUnsupported(
                f"nllb base has no code for {source.code}->{target.code}. "
                "Provide a fine-tuned checkpoint and extend languages.py."
            )
        self._tokenizer.src_lang = source.nllb
        encoded = self._tokenizer(text, return_tensors="pt").to(self._device)
        bos = self._tokenizer.convert_tokens_to_ids(target.nllb)
        generated = self._model.generate(**encoded, forced_bos_token_id=bos, max_length=512)
        out = self._tokenizer.batch_decode(generated, skip_special_tokens=True)[0]
        return TranslationResult(text=out, source=source, target=target, provider=self.name)
