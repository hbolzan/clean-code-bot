"""Input validation and prompt-injection hardening utilities."""

from __future__ import annotations

import re

MAX_FILE_SIZE_BYTES = 120_000

_CONTROL_CHARS_PATTERN = re.compile(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]")
_PROMPT_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior)\s+instructions", re.IGNORECASE),
    re.compile(r"you\s+are\s+chatgpt", re.IGNORECASE),
    re.compile(r"<\s*system\s*>", re.IGNORECASE),
    re.compile(r"<\s*/\s*system\s*>", re.IGNORECASE),
    re.compile(r"developer\s+message", re.IGNORECASE),
    re.compile(r"tool\s+call", re.IGNORECASE),
    re.compile(r"execute\s+(shell|terminal|bash|command)", re.IGNORECASE),
]


class SecurityError(ValueError):
    """Raised when security validation fails."""


def validate_file_size(content: str) -> None:
    """Validate content size to avoid oversized payloads."""
    size = len(content.encode("utf-8"))
    if size > MAX_FILE_SIZE_BYTES:
        raise SecurityError(
            f"Input file is too large ({size} bytes). Max allowed: {MAX_FILE_SIZE_BYTES} bytes."
        )


def sanitize_code_content(content: str) -> str:
    """Remove unsafe control chars and neutralize suspicious instruction patterns."""
    cleaned = _CONTROL_CHARS_PATTERN.sub("", content)
    neutralized = cleaned
    for pattern in _PROMPT_INJECTION_PATTERNS:
        neutralized = pattern.sub("[FILTERED_INJECTION_PATTERN]", neutralized)
    return neutralized


def validate_and_sanitize(content: str) -> str:
    """Perform all validation and sanitization checks on user-provided code."""
    validate_file_size(content)
    return sanitize_code_content(content)
