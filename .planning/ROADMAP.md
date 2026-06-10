# NOHCHO — Roadmap

Chechen MT + TTS. Phases are sequenced so each unblocks the next: data → baseline
→ fine-tune → compare → ship.

---

## Phase 1: Corpus Collection & Preparation

**Status:** Planned
**Goal:** Assemble, clean, dedupe, and split a che-ru parallel corpus, and
prepare a TTS audio evaluation set with transcripts — the data foundation every
later phase depends on.

**Requirements:**

- REQ-1.1 — Ingest existing partial che-ru corpus + public sources into one
  normalized UTF-8 TSV (`<che>\t<ru>`) loadable by `data/corpus.py`.
- REQ-1.2 — Clean: Unicode NFC, strip control chars, length-ratio filter,
  language sanity (che=Cyrillic Chechen, ru=Russian).
- REQ-1.3 — Deduplicate (exact + near-duplicate).
- REQ-1.4 — Carve a held-out eval split of ~500–1000 pairs into `data/eval/`;
  remainder → `data/parallel/` (train). No leakage between splits.
- REQ-1.5 — Prepare a TTS audio eval set (`data/audio/`) with a transcript
  manifest, from Common Voice ce + any user recordings.
- REQ-1.6 — Emit a data manifest + stats report (counts, dedup rate, split sizes).

**Success criteria:**

- `nohcho eval-translate data/eval/<split>.tsv --from che --to rus` runs end-to-end
  and produces BLEU+chrF (proves the held-out split is valid and loadable).
- Data manifest lists provenance + license per source.

**Depends on:** none (scaffold complete).

---

## Phase 2: Baseline Measurement (planned)

Run Google Translate + MMS-TTS over the held-out sets. Record chrF/BLEU and
collect native-speaker MOS for TTS. Establishes the numbers fine-tuning must beat.

## Phase 3: Fine-tune (planned)

Translation (add Chechen token / adapt NLLB) and TTS (VITS/XTTS on audio).

## Phase 4: Compare & Decide (planned)

A/B fine-tune vs baseline through `eval-translate` + MOS. Production decision.

## Phase 5: Web / API wrapper (planned)

Wrap the CLI core in web/API once a model is chosen.
