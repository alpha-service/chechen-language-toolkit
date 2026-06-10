"""NOHCHO CLI — translate, speak, evaluate, inspect data sources."""

from __future__ import annotations

import logging
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from nohcho import __version__
from nohcho.config import load_settings
from nohcho.data.sources import describe_sources
from nohcho.eval.runner import evaluate_translation
from nohcho.languages import all_languages, resolve
from nohcho.translate.registry import get_translator
from nohcho.tts.registry import get_synthesizer

app = typer.Typer(help="Chechen (Нохчийн мотт) translation + TTS toolkit", no_args_is_help=True)
console = Console()
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")


@app.command()
def version() -> None:
    """Print version."""
    console.print(f"nohcho {__version__}")


@app.command()
def languages() -> None:
    """List supported languages and their per-provider codes."""
    table = Table(title="Languages")
    for col in ("code", "native", "google", "mms-tts", "nllb"):
        table.add_column(col)
    for lang in all_languages():
        table.add_row(
            lang.code, lang.name_native, lang.google or "—", lang.mms_tts or "—", lang.nllb or "—"
        )
    console.print(table)


@app.command()
def translate(
    text: str = typer.Argument(..., help="Text to translate"),
    source: str = typer.Option(..., "--from", "-f", help="Source language code"),
    target: str = typer.Option(..., "--to", "-t", help="Target language code"),
    provider: str | None = typer.Option(None, help="Override translate provider"),
) -> None:
    """Translate a single string."""
    settings = load_settings()
    src, tgt = resolve(source), resolve(target)
    engine = get_translator(provider or settings.translate_provider)
    result = engine.translate(text, src, tgt)
    console.print(result.text)


@app.command()
def speak(
    text: str = typer.Argument(..., help="Text to synthesize"),
    language: str = typer.Option("che", "--lang", "-l", help="Language code"),
    out: Path = typer.Option(Path("outputs/speech.wav"), "--out", "-o", help="Output WAV path"),
    provider: str | None = typer.Option(None, help="Override TTS provider"),
) -> None:
    """Synthesize speech to a WAV file."""
    settings = load_settings()
    lang = resolve(language)
    engine = get_synthesizer(provider or settings.tts_provider)
    result = engine.synthesize(text, lang)
    saved = result.save(out)
    console.print(f"[green]wrote[/green] {saved}  ({result.sample_rate} Hz, {result.provider})")


@app.command(name="eval-translate")
def eval_translate(
    corpus: Path = typer.Argument(..., help="Parallel TSV: <source>\\t<target>"),
    source: str = typer.Option(..., "--from", "-f"),
    target: str = typer.Option(..., "--to", "-t"),
    provider: str | None = typer.Option(None, help="Override translate provider"),
    limit: int | None = typer.Option(None, help="Only evaluate first N pairs"),
    report: Path | None = typer.Option(None, help="Write JSON report here"),
) -> None:
    """Evaluate a translation provider on a parallel corpus (BLEU + chrF)."""
    settings = load_settings()
    src, tgt = resolve(source), resolve(target)
    engine = get_translator(provider or settings.translate_provider)
    rep = evaluate_translation(engine, corpus, src, tgt, limit=limit)

    table = Table(title=f"{rep.provider}: {rep.source}->{rep.target}  (n={rep.scores.n})")
    table.add_column("metric")
    table.add_column("score", justify="right")
    table.add_row("BLEU", f"{rep.scores.bleu}")
    table.add_row("chrF", f"{rep.scores.chrf}")
    table.add_row("failures", f"{rep.failures}")
    console.print(table)

    out = report or (settings.output_dir / f"eval_{rep.provider}_{rep.source}_{rep.target}.json")
    saved = rep.to_json(out)
    console.print(f"[green]report[/green] {saved}")


@app.command()
def sources() -> None:
    """Show public Chechen data sources for bootstrapping."""
    console.print(describe_sources())


if __name__ == "__main__":
    app()
