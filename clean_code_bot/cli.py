"""CLI entrypoint for The Clean Code Bot."""

from __future__ import annotations

from pathlib import Path

import click
from dotenv import load_dotenv

from .security import SecurityError


def infer_language_hint(input_file: Path) -> str:
    """Infer language hint from file extension."""
    suffix = input_file.suffix.lower()
    if suffix == ".py":
        return "python"
    if suffix in {".js", ".jsx"}:
        return "javascript"
    if suffix in {".ts", ".tsx"}:
        return "typescript"
    if suffix in {".java"}:
        return "java"
    if suffix in {".cs"}:
        return "csharp"
    return "code"


@click.command()
@click.argument("input_path", type=click.Path(exists=True, path_type=Path))
@click.option("--output", "output_path", type=click.Path(path_type=Path), help="Output file path.")
@click.option("--provider", type=click.Choice(["openai", "groq"], case_sensitive=False), default=None)
@click.option("--model", default=None, help="Model name override.")
@click.option("--save-analysis", type=click.Path(path_type=Path), default=None, help="Optional path to save analysis.")
def main(
    input_path: Path,
    output_path: Path | None,
    provider: str | None,
    model: str | None,
    save_analysis: Path | None,
) -> None:
    """Refactor a dirty/undocumented source file into clean, documented code."""
    load_dotenv()
    try:
        from .llm_client import LLMClient, resolve_config
        from .refactor_service import refactor_code
    except ModuleNotFoundError as exc:
        raise click.ClickException(
            "Missing dependency. Run `pip install -r requirements.txt` before using the bot."
        ) from exc

    raw_code = input_path.read_text(encoding="utf-8")
    language_hint = infer_language_hint(input_path)

    try:
        config = resolve_config(provider=provider, model=model)
        llm = LLMClient(config)
        result = refactor_code(raw_code=raw_code, language_hint=language_hint, llm_client=llm)
    except (ValueError, SecurityError) as exc:
        raise click.ClickException(str(exc)) from exc

    final_output_path = output_path or input_path.with_name(f"{input_path.stem}.clean{input_path.suffix}")
    final_output_path.write_text(result.refactored_code, encoding="utf-8")

    if save_analysis:
        save_analysis.write_text(result.analysis, encoding="utf-8")

    click.echo(f"Refactored file written to: {final_output_path}")
    if save_analysis:
        click.echo(f"Analysis written to: {save_analysis}")


if __name__ == "__main__":
    main()
