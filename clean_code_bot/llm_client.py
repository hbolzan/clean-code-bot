"""LLM provider abstraction for OpenAI and Groq (OpenAI-compatible API)."""

from __future__ import annotations

import os
from dataclasses import dataclass

from openai import OpenAI


@dataclass(frozen=True)
class LLMConfig:
    """Runtime configuration for LLM access."""

    provider: str
    model: str
    api_key: str
    base_url: str | None = None


def resolve_config(provider: str | None, model: str | None) -> LLMConfig:
    """Resolve provider/model settings from CLI args and environment variables."""
    chosen_provider = (provider or os.getenv("CLEAN_CODE_BOT_PROVIDER") or "openai").lower()

    if chosen_provider == "groq":
        api_key = os.getenv("GROQ_API_KEY", "")
        chosen_model = model or os.getenv("GROQ_MODEL") or "llama-3.3-70b-versatile"
        base_url = "https://api.groq.com/openai/v1"
    else:
        chosen_provider = "openai"
        api_key = os.getenv("OPENAI_API_KEY", "")
        chosen_model = model or os.getenv("OPENAI_MODEL") or "gpt-4o-mini"
        base_url = None

    if not api_key:
        env_var = "GROQ_API_KEY" if chosen_provider == "groq" else "OPENAI_API_KEY"
        raise ValueError(f"Missing API key. Configure environment variable: {env_var}")

    return LLMConfig(provider=chosen_provider, model=chosen_model, api_key=api_key, base_url=base_url)


class LLMClient:
    """Simple chat-completions wrapper."""

    def __init__(self, config: LLMConfig) -> None:
        self.config = config
        if config.base_url:
            self.client = OpenAI(api_key=config.api_key, base_url=config.base_url)
        else:
            self.client = OpenAI(api_key=config.api_key)

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        """Generate response text for the given prompts."""
        response = self.client.chat.completions.create(
            model=self.config.model,
            temperature=0.2,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        content = response.choices[0].message.content
        return (content or "").strip()
