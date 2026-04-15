"""Core refactoring workflow."""

from __future__ import annotations

from dataclasses import dataclass

from .llm_client import LLMClient
from .prompts import SYSTEM_PROMPT, build_analysis_prompt, build_refactor_prompt
from .security import validate_and_sanitize


@dataclass
class RefactorResult:
    """Refactor pipeline output."""

    analysis: str
    refactored_code: str


def refactor_code(
    raw_code: str,
    language_hint: str,
    llm_client: LLMClient,
) -> RefactorResult:
    """Run secure two-step LLM refactor flow."""
    sanitized_code = validate_and_sanitize(raw_code)

    analysis_prompt = build_analysis_prompt(language_hint=language_hint, sanitized_code=sanitized_code)
    analysis = llm_client.complete(system_prompt=SYSTEM_PROMPT, user_prompt=analysis_prompt)

    refactor_prompt = build_refactor_prompt(
        language_hint=language_hint,
        sanitized_code=sanitized_code,
        analysis=analysis,
    )
    refactored_code = llm_client.complete(system_prompt=SYSTEM_PROMPT, user_prompt=refactor_prompt)

    return RefactorResult(analysis=analysis, refactored_code=refactored_code)
