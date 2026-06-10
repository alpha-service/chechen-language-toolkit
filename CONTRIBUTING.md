# Contributing to NOHCHO

Thank you for helping with Chechen language technology. Every contribution matters for a language with almost no open-source NLP tooling.

## Ways to contribute

### Native speaker data (highest impact)

- **Parallel sentences** — Chechen–Russian or Chechen–English sentence pairs in UTF-8 TSV (`<che>\t<ru>`)
- **Audio recordings** — clear speech, single speaker, WAV/FLAC, with transcript
- **Corrections** — if you find translation errors in existing data, open an issue

Put proposed data in `data/` and include a provenance note + license in `data/LICENSES.md`.

### Code contributions

1. Fork the repo and create a branch: `git checkout -b feat/your-feature`
2. Install dev dependencies: `pip install -e ".[dev]"`
3. Make changes — follow the existing code style (ruff, type annotations, no `print()`)
4. Run tests: `pytest && ruff check src`
5. Open a pull request with a clear description

### New providers

Add a new translation or TTS engine by implementing the Protocol in `src/nohcho/translate/base.py` or `src/nohcho/tts/base.py` and registering it in the corresponding `registry.py`. No changes to CLI or eval harness needed.

### Evaluation

We need native Chechen speakers to run MOS (Mean Opinion Score) evaluations on TTS output. If you can help, open an issue labeled `evaluation`.

## Code style

- Python 3.11+, type annotations on all function signatures
- `ruff` for lint + format (runs automatically via CI)
- `pytest` for tests — keep unit tests fast (no model downloads)
- No `print()` — use `logging` or `typer.echo`

## Reporting issues

Open a GitHub issue. For data licensing questions, include the source URL.

## License

By contributing, you agree your contributions are licensed under MIT (code) or CC-BY-4.0 (data, unless you specify otherwise).
