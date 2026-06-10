# Phase 1: Corpus Collection & Preparation - Context

**Gathered:** 2026-06-07
**Status:** Ready for planning
**Source:** Direct discussion (NOHCHO kickoff)

<domain>
## Phase Boundary

Build the data foundation: a clean, deduplicated, split che-ru parallel corpus
plus a TTS audio eval set. Out of scope: training models, baseline measurement
(Phase 2), any UI/API.
</domain>

<decisions>
## Implementation Decisions

### Corpus format (LOCKED)

- UTF-8 TSV, one pair per line: `<che>\t<ru>`. Comments `#`, blank lines skipped.
- Must load via existing `src/nohcho/data/corpus.py::load_parallel_tsv` unchanged.

### Sources (LOCKED)

- User's existing partial che-ru corpus (primary, highest trust).
- OPUS che-ru bitext (e.g. Bible/JW300) — cleanest public parallel.
- Mozilla Common Voice `ce` — audio + transcripts for TTS eval.
- Wikipedia `ce` monolingual — staged for later back-translation, NOT mixed into
  parallel data this phase.
- FLORES-200 — only if a Chechen split exists; else skip.

### Cleaning (LOCKED)

- Unicode NFC normalization; strip C0/C1 control chars except `\t`/`\n`.
- Length-ratio filter: drop pairs where token-length ratio is implausible
  (default keep 0.5–2.0); drop empty/near-empty sides.
- Language sanity: che side must be predominantly Cyrillic; ru side Russian.

### Dedup (LOCKED)

- Exact dedup on normalized `(che, ru)`. Near-dup via hashing (e.g. minhash or
  normalized-string hash); log dedup rate.

### Split (LOCKED)

- Held-out eval: ~500–1000 pairs into `data/eval/`. Remainder → `data/parallel/`.
- Zero leakage: a source sentence in eval must not appear in train.
- Deterministic split (fixed seed) for reproducibility.

### TTS audio (LOCKED)

- `data/audio/` holds WAVs + a transcript manifest (TSV/JSON: path, text, source).
- Keep licenses/provenance per clip.

### Claude's Discretion

- Exact dedup algorithm, dir layout under `data/`, manifest schema, whether to add
  a `nohcho data` CLI subcommand vs standalone scripts under `scripts/`.
  </decisions>

<canonical_refs>

## Canonical References

- `src/nohcho/data/corpus.py` — TSV loader + `ParallelPair`; output MUST satisfy it.
- `src/nohcho/data/sources.py` — vetted public source list (`nohcho sources`).
- `data/eval/sample_che_ru.tsv` — format example (placeholder, replace).
- Brain ADR `decisions/2026-06-07-nohcho-translation-tts-architecture` — locked arch.
  </canonical_refs>

<specifics>
## Specific Ideas

- Reuse `load_parallel_tsv`'s strict validation as a final gate: if the produced
  corpus fails to load, the phase is not done.
- chrF is the metric of record downstream — keep eval split representative
  (varied length/domain), not just short greetings.
  </specifics>

<deferred>
## Deferred Ideas

- Back-translation from Wikipedia ce monolingual → Phase 3.
- ASR alignment / forced alignment for audio → only if TTS fine-tune needs it.
  </deferred>

---

_Phase: 01-corpus-collection_
_Context gathered: 2026-06-07 via direct discussion_
