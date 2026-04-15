"""Tests for command-line behavior that do not require external API calls."""

from __future__ import annotations

from click.testing import CliRunner

from clean_code_bot.cli import infer_language_hint, main


def test_infer_language_hint_python() -> None:
    """Language inference should detect Python source files."""
    from pathlib import Path

    assert infer_language_hint(Path("example.py")) == "python"


def test_cli_help_works_without_api_key() -> None:
    """CLI help should render without requiring API credentials."""
    runner = CliRunner()

    result = runner.invoke(main, ["--help"])

    assert result.exit_code == 0
    assert "Refactor a dirty/undocumented source file" in result.output


def test_cli_returns_clear_error_when_api_key_is_missing(tmp_path) -> None:
    """Execution should fail fast with a readable missing-key message."""
    dirty_file = tmp_path / "dirty.py"
    dirty_file.write_text("print('hello')\n", encoding="utf-8")

    runner = CliRunner()
    result = runner.invoke(
        main,
        [str(dirty_file), "--provider", "groq"],
        env={"GROQ_API_KEY": "", "OPENAI_API_KEY": "", "CLEAN_CODE_BOT_PROVIDER": "groq"},
    )

    assert result.exit_code != 0
    assert "Missing API key. Configure environment variable: GROQ_API_KEY" in result.output
