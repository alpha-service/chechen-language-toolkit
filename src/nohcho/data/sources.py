"""Pointers to public Chechen (che) data sources for bootstrapping.

Not auto-downloaded — listed so the team has a vetted starting set. Verify
licenses before training. Quantities are approximate as of 2026.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DataSource:
    name: str
    kind: str  # parallel-text | monolingual | speech
    pair: str  # e.g. "che-ru", "che", "che-en"
    url: str
    note: str


PUBLIC_SOURCES: tuple[DataSource, ...] = (
    DataSource(
        name="nmd-ce-ru-171k-v0 (arXiv 2507.12672)",
        kind="parallel-text",
        pair="che-ru",
        url="https://huggingface.co/datasets/NM-development/nmd-ce-ru-171k-v0",
        note=(
            "CROWN JEWEL. 171,584 rows, 16.7 MB, MIT license — the ONLY "
            "commercially-clean che-ru parallel resource found. Heavily sourced "
            "from the Matsiev che-ru dictionary, so 'pairs' span words/phrases, "
            "not only full sentences. Download FIRST. Companion NLLB-200 fine-tune "
            "(che->ru BLEU 20.9/chrF++ 44.6; ru->che 8.3/34.7) is CC-BY-NC."
        ),
    ),
    DataSource(
        name="OPUS (query under code 'ce', NOT 'che')",
        kind="parallel-text",
        pair="che-ru / che-en",
        url="https://opus.nlpl.eu/",
        note=(
            "OPUS DOES host Chechen bitext under ISO 639-1 'ce' (~600 target "
            "langs incl. ru, en). Querying 'che' returns EMPTY and falsely "
            "implies no data. Per-corpus volumes/licenses must be checked per "
            "corpus. WARNING: JW300/bible-uedin splits carry jw.org copyright "
            "risk — NOT a clean source despite being 'religious parallel text'."
        ),
    ),
    DataSource(
        name="allenai/nllb (mined bitext)",
        kind="parallel-text",
        pair="che-ru / che-en",
        url="https://huggingface.co/datasets/allenai/nllb",
        note=(
            "NLLB mined bitext, ODC-BY + bound to each original source's terms. "
            "Candidate for che-ru/che-en; exact Chechen pair counts unconfirmed."
        ),
    ),
    DataSource(
        name="Wikipedia (ce) dump",
        kind="monolingual",
        pair="che",
        url="https://ce.wikipedia.org/",
        note="Monolingual Chechen for LM/back-translation. Dump via Wikimedia.",
    ),
    DataSource(
        name="OSCAR (ce)",
        kind="monolingual",
        pair="che",
        url="https://oscar-project.org/",
        note=(
            "Common-Crawl-derived monolingual che. CC0 covers ONLY packaging/"
            "metadata — OSCAR does NOT own the text; copyright risk is the user's. "
            "che-specific volume not quantified."
        ),
    ),
    DataSource(
        name="IBT Chechen Audio Bible (dramatized NT)",
        kind="speech",
        pair="che",
        url="https://ibt.org.ru/ru/audio",
        note=(
            "RICHEST alignable che audio+text: full dramatized New Testament "
            "(~180 voices, sound FX) by Institute for Bible Translation. Audio "
            "also on Apple Podcasts; matching che TEXT on YouVersion "
            "(bible.com/languages/che). Align audio<->text with MMS-ASR to mint "
            "a speech corpus. LICENSE: IBT/copyright — RESEARCH/PROTOTYPE ONLY, "
            "NOT commercial without permission. Dramatized = many speakers, "
            "expressive (not ideal single-speaker TTS, good for ASR/alignment)."
        ),
    ),
    DataSource(
        name="Faith Comes By Hearing / bible.is (che)",
        kind="speech",
        pair="che",
        url="https://www.bible.com/ru/languages/che",
        note=(
            "Another che audio Scripture source + readable che text. Same "
            "copyright caveat as IBT — non-commercial. Alignable for ASR/TTS R&D."
        ),
    ),
    DataSource(
        name="facebook/mms-1b-all (ASR, che SUPPORTED)",
        kind="speech",
        pair="che",
        url="https://huggingface.co/facebook/mms-1b-all",
        note=(
            "MMS multilingual ASR — 'che' IS in the 1162-lang adapter list "
            "(confirmed). NOT a dataset: use it to force-align audio Bible to "
            "text and to bootstrap transcripts. CC-BY-NC-4.0. NB: Whisper and "
            "mms-1b-fl102 (102 FLEURS langs) do NOT cover che."
        ),
    ),
    DataSource(
        name="Mozilla Common Voice — NO Chechen (gap)",
        kind="speech",
        pair="che",
        url="https://commondatakit.mozilla.org/",
        note=(
            "GAP: scripted-speech v25.0 (290 locales) contains NEITHER 'ce' NOR "
            "'che'. Since Oct 2025 data moved off HuggingFace to Mozilla Data "
            "Collective. Chechen contribution UI being localized != a released "
            "corpus. Also absent: FLEURS, OpenSLR, VoxLingua107, sherpa-onnx/"
            "Piper/Coqui/XTTS/CosyVoice voices. => Clean commercial che speech "
            "must be self-recorded."
        ),
    ),
    DataSource(
        name="FLORES+ (eval only)",
        kind="parallel-text",
        pair="che-eng / che-ru",
        url="https://huggingface.co/datasets/openlanguagedata/flores_plus",
        note=(
            "Evaluation benchmark, CC-BY-SA-4.0, 'should NOT be used as training "
            "data'. Chechen (che_Cyrl) coverage UNRESOLVED — verify on the HF "
            "language table before relying on it as held-out eval."
        ),
    ),
)


def describe_sources() -> str:
    lines = ["Public Chechen data sources (verify license before use):", ""]
    for s in PUBLIC_SOURCES:
        lines.append(f"- [{s.kind}] {s.name} ({s.pair})")
        lines.append(f"    {s.url}")
        lines.append(f"    {s.note}")
    return "\n".join(lines)
