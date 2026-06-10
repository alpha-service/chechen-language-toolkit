---
phase: 1
plan: "01"
title: Corpus Collection & Preparation
wave: 1
depends_on: []
autonomous: false
requirements: [REQ-1.1, REQ-1.2, REQ-1.3, REQ-1.4, REQ-1.5, REQ-1.6]
files_modified:
  - src/nohcho/data/prepare.py
  - src/nohcho/data/manifest.py
  - src/nohcho/cli.py
  - tests/test_prepare.py
  - data/parallel/
  - data/eval/
  - data/audio/
---

# Phase 1 — Corpus Collection & Preparation

**Goal:** Produce a clean, deduplicated, leak-free che-ru parallel corpus split
into train/eval, plus a TTS audio eval set with a transcript manifest. The
held-out eval split must load via `data/corpus.py` and run through
`nohcho eval-translate`.

`autonomous: false` — acquisition tasks (W1) need the user to drop in private
data and accept source licenses; the rest is autonomous.

---

## Wave 1 — Acquisition (parallel)

<task id="T1.1" wave="1" type="execute">
<action>
Collect the user's existing partial che-ru corpus into `data/raw/user/` and
normalize it to UTF-8 TSV `<che>\t<ru>` at `data/raw/user_che_ru.tsv`. Accept
common inputs (xlsx/csv/txt pairs) and emit the canonical TSV. Do NOT clean or
dedupe here — raw passthrough only, one pair per line.
</action>
<read_first>
- src/nohcho/data/corpus.py
- data/eval/sample_che_ru.tsv
</read_first>
<acceptance_criteria>
- `data/raw/user_che_ru.tsv` exists, UTF-8, every line splits into exactly 2 tab fields.
- Line count logged to stdout.
</acceptance_criteria>
</task>

<task id="T1.2" wave="1" type="execute">
<action>
Download OPUS che-ru bitext (try Bible/JW300 collections at https://opus.nlpl.eu/)
into `data/raw/opus/`, extract the aligned che + ru sides, and write
`data/raw/opus_che_ru.tsv` in `<che>\t<ru>` form. Record the OPUS corpus name,
version, and license in `data/raw/opus/SOURCE.md`.
</action>
<read_first>
- src/nohcho/data/sources.py
</read_first>
<acceptance_criteria>
- `data/raw/opus_che_ru.tsv` exists with ≥1 valid pair per line (2 tab fields).
- `data/raw/opus/SOURCE.md` names corpus + version + license URL.
</acceptance_criteria>
</task>

<task id="T1.3" wave="1" type="execute">
<action>
Download Mozilla Common Voice Chechen (`ce`) from
https://commonvoice.mozilla.org/ce into `data/raw/cv_ce/`. Keep validated clips
+ their `validated.tsv` (path,sentence). Record clip count + license in
`data/raw/cv_ce/SOURCE.md`. Do NOT yet copy into `data/audio/` (that is T3.3).
</action>
<read_first>
- src/nohcho/data/sources.py
</read_first>
<acceptance_criteria>
- `data/raw/cv_ce/` contains audio clips + a transcript TSV with a `sentence` column.
- `data/raw/cv_ce/SOURCE.md` records clip count + license.
</acceptance_criteria>
</task>

<task id="T1.4" wave="1" type="execute">
<action>
Stage Wikipedia `ce` monolingual for LATER use: download the latest `cewiki`
dump pointer (or extracted text) into `data/raw/cewiki/` with a `SOURCE.md`.
Mark clearly as monolingual / not-for-parallel-this-phase. No processing.
</action>
<read_first>
- .planning/phases/01-corpus-collection/01-CONTEXT.md
</read_first>
<acceptance_criteria>
- `data/raw/cewiki/SOURCE.md` exists noting "monolingual, deferred to Phase 3".
</acceptance_criteria>
</task>

---

## Wave 2 — Clean, dedupe, validate (depends on Wave 1)

<task id="T2.1" wave="2" type="execute" depends_on="T1.1,T1.2">
<action>
Create `src/nohcho/data/prepare.py` with pure, testable functions:
`normalize_text(s)` (Unicode NFC, strip C0/C1 control chars except tab/newline,
collapse repeated whitespace), `length_ratio_ok(che, ru, lo=0.5, hi=2.0)`, and
`looks_chechen(s)` / `looks_russian(s)` (Cyrillic-share heuristics; Chechen uses
Cyrillic + `Ӏ`/palochka). Provide `clean_pairs(pairs) -> (kept, dropped)` that
applies all filters and returns drop reasons. Immutable: return new lists, never
mutate inputs.
</action>
<read_first>
- src/nohcho/data/corpus.py
- src/nohcho/data/__init__.py
</read_first>
<acceptance_criteria>
- `src/nohcho/data/prepare.py` defines `normalize_text`, `length_ratio_ok`,
  `looks_chechen`, `looks_russian`, `clean_pairs`.
- `clean_pairs` returns kept + dropped-with-reason; does not mutate input.
</acceptance_criteria>
</task>

<task id="T2.2" wave="2" type="execute" depends_on="T2.1">
<action>
Add `dedupe_pairs(pairs) -> (unique, n_exact, n_near)` to `prepare.py`. Exact
dedup on `(normalize_text(che), normalize_text(ru))`; near-dup via a normalized
hash (lowercase, strip punctuation/whitespace) on the che side. Return counts
for the stats report.
</action>
<read_first>
- src/nohcho/data/prepare.py
</read_first>
<acceptance_criteria>
- `dedupe_pairs` removes exact duplicates and reports `n_exact`, `n_near`.
- Deterministic: same input → same output order.
</acceptance_criteria>
</task>

<task id="T2.3" wave="2" type="tdd" depends_on="T2.1,T2.2">
<action>
Write `tests/test_prepare.py` covering: NFC normalization, control-char
stripping, length-ratio rejection, Chechen/Russian detection on known samples
(incl. a palochka `Ӏ` case), exact dedup, and near-dup collapse. Use small inline
fixtures, no network.
</action>
<read_first>
- src/nohcho/data/prepare.py
- tests/test_corpus.py
</read_first>
<acceptance_criteria>
- `pytest tests/test_prepare.py` exits 0 with ≥6 test cases.
- Tests assert drop reasons and dedup counts, not just lengths.
</acceptance_criteria>
</task>

---

## Wave 3 — Merge, split, audio, manifest (depends on Wave 2)

<task id="T3.1" wave="3" type="execute" depends_on="T2.2">
<action>
Add a `nohcho data prepare` CLI command (in `cli.py`, or a `data` Typer
sub-app) that: loads all `data/raw/*_che_ru.tsv`, runs `clean_pairs` then
`dedupe_pairs`, and writes the merged clean corpus to
`data/parallel/clean_che_ru.tsv`. Print kept/dropped/dedup counts.
</action>
<read_first>
- src/nohcho/cli.py
- src/nohcho/data/prepare.py
- src/nohcho/data/corpus.py
</read_first>
<acceptance_criteria>
- `nohcho data prepare` produces `data/parallel/clean_che_ru.tsv` loadable by
  `load_parallel_tsv` without error.
- Counts (kept, dropped, exact-dup, near-dup) printed.
</acceptance_criteria>
</task>

<task id="T3.2" wave="3" type="execute" depends_on="T3.1">
<action>
Add `nohcho data split` that deterministically (fixed seed=42) carves a held-out
eval split of N pairs (default 800, clamp to 500–1000) from
`data/parallel/clean_che_ru.tsv` into `data/eval/eval_che_ru.tsv`, writing the
remainder to `data/parallel/train_che_ru.tsv`. Guarantee zero leakage: no che
source line appears in both. Stratify lightly by sentence length so eval isn't
all short greetings.
</action>
<read_first>
- src/nohcho/data/corpus.py
- src/nohcho/data/prepare.py
</read_first>
<acceptance_criteria>
- `data/eval/eval_che_ru.tsv` has 500–1000 pairs; `train_che_ru.tsv` has the rest.
- Intersection of che sides between train and eval is empty (assert in code/log).
- Re-running with same seed reproduces identical splits.
</acceptance_criteria>
</task>

<task id="T3.3" wave="3" type="execute" depends_on="T1.3">
<action>
Build the TTS audio eval set: select up to 100 validated Common Voice `ce` clips
(plus any user recordings in `data/raw/user_audio/`), copy WAVs into
`data/audio/`, and write `data/audio/manifest.tsv` with columns
`path\ttext\tsource\tlicense`. Normalize audio to 16 kHz mono WAV.
</action>
<read_first>
- src/nohcho/eval/tts_metrics.py
- data/raw/cv_ce/SOURCE.md
</read_first>
<acceptance_criteria>
- `data/audio/manifest.tsv` lists every WAV with non-empty `text` + `source`.
- Every referenced WAV exists and is 16 kHz mono.
</acceptance_criteria>
</task>

<task id="T3.4" wave="3" type="execute" depends_on="T3.2,T3.3">
<action>
Create `src/nohcho/data/manifest.py` + `nohcho data stats` that emits
`data/MANIFEST.md`: per-source provenance + license, pre/post-clean counts,
dedup rate, train/eval split sizes, and audio clip count. This is the REQ-1.6
deliverable.
</action>
<read_first>
- src/nohcho/data/sources.py
- src/nohcho/data/prepare.py
</read_first>
<acceptance_criteria>
- `data/MANIFEST.md` exists with a per-source table (name, kind, pairs/clips, license).
- Reports dedup rate + final train/eval sizes.
</acceptance_criteria>
</task>

---

## must_haves (goal-backward verification)

- [ ] `data/parallel/train_che_ru.tsv` and `data/eval/eval_che_ru.tsv` exist and
      load via `load_parallel_tsv` without error. _(REQ-1.1, REQ-1.4)_
- [ ] Train ∩ eval (che side) is empty — no leakage. _(REQ-1.4)_
- [ ] `nohcho eval-translate data/eval/eval_che_ru.tsv --from che --to rus` runs
      end-to-end and prints BLEU+chrF. _(REQ-1.4 — proves split usable)_
- [ ] `prepare.py` cleaning + dedup covered by passing `tests/test_prepare.py`.
      _(REQ-1.2, REQ-1.3)_
- [ ] `data/audio/manifest.tsv` lists 16 kHz mono WAVs with transcripts. _(REQ-1.5)_
- [ ] `data/MANIFEST.md` documents provenance, license, counts, dedup rate, splits.
      _(REQ-1.6)_

## Verification

```powershell
pytest tests/test_prepare.py -q
nohcho data prepare
nohcho data split
nohcho data stats
nohcho eval-translate data/eval/eval_che_ru.tsv --from che --to rus --limit 50
```

All must succeed; the final command proves the held-out split is real and loadable.

## Notes

- Licenses: verify each public source's terms before committing data. Raw data is
  git-ignored — only manifests/scripts are versioned.
- GSD SDK was unavailable at plan time; these artifacts follow GSD's PLAN.md
  contract and are executable by `/gsd:execute-phase` once the SDK is wired.
