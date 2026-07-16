from __future__ import annotations

from providers.base_provider import BaseProvider


def create_provider(name: str) -> BaseProvider:
    normalized = name.strip().lower()
    if normalized == "openai":
        from providers.openai_provider import OpenAIProvider
        return OpenAIProvider()
    if normalized in {"claude", "anthropic"}:
        from providers.claude_provider import ClaudeProvider
        return ClaudeProvider()
    if normalized in {"gemini", "google"}:
        from providers.gemini_provider import GeminiProvider
        return GeminiProvider()
    raise ValueError(f"Unsupported provider: {name}")
