# NOHCHO — Project State

**Created:** 2026-06-07
**Type:** Low-resource MT + TTS toolkit (Chechen / Нохчийн мотт)

## Goal

Develop and test machine translation and speech synthesis for Chechen.
Chechen is the hub language; pivot pair is Russian + English.

## Architecture (locked — see Brain ADR 2026-06-07)

Hybrid via provider-abstraction (Python `Protocol`): cloud API baseline now,
own fine-tuned models later, swapped without rewriting. Eval harness compares
them on a shared held-out corpus. Surface: Python CLI (`nohcho`) + eval harness.

- **Translate:** Google Cloud Translate (che=`ce`, baseline). NLLB-200 base has
  no Chechen → `translate/nllb_provider.py` is the fine-tune seam.
- **TTS:** Meta MMS `facebook/mms-tts-che` (open baseline) → fine-tune VITS/XTTS.
- **Metrics:** chrF primary (char-level, robust on morphologically rich
  low-resource language); BLEU secondary.

## Status

- ✅ Scaffold built and tested (10/10 unit tests green). CLI live.
- ▶ Phase 1: Corpus Collection & Preparation (planned, not executed).

## Key paths

- Code: `src/nohcho/`
- Data: `data/parallel/` (train), `data/eval/` (held-out), `data/audio/` (TTS)
- Corpus loader: `src/nohcho/data/corpus.py` (UTF-8 TSV `<che>\t<ru>`)
