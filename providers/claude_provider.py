from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Mapping

from providers.base_provider import BaseProvider, ProviderConfigurationError, ProviderResult
from providers.image_utils import image_base64, image_mime_type


class ClaudeProvider(BaseProvider):
    provider_name = "claude"

    def __init__(self) -> None:
        if not os.getenv("ANTHROPIC_API_KEY"):
            raise ProviderConfigurationError("ANTHROPIC_API_KEY is not set.")
        try:
            from anthropic import Anthropic
        except ImportError as exc:
            raise ProviderConfigurationError("Install the 'anthropic' package.") from exc
        self.client = Anthropic()

    def generate(self, *, prompt: str, image_path: Path, model_config: Mapping[str, Any]) -> ProviderResult:
        kwargs: dict[str, Any] = {
            "model": str(model_config["model_id"]),
            "max_tokens": int(model_config.get("max_output_tokens", 4096)),
            "messages": [{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": image_mime_type(image_path), "data": image_base64(image_path)}},
                {"type": "text", "text": prompt},
            ]}],
        }
        temperature = model_config.get("temperature")
        top_p = model_config.get("top_p")
        if isinstance(temperature, (int, float)):
            kwargs["temperature"] = float(temperature)
        if isinstance(top_p, (int, float)):
            kwargs["top_p"] = float(top_p)
        message = self.client.messages.create(**kwargs)
        text = "".join(getattr(block, "text", "") for block in message.content if getattr(block, "type", None) == "text")
        usage = getattr(message, "usage", None)
        return ProviderResult(
            text=text.strip(), provider=self.provider_name, model_id=str(model_config["model_id"]),
            response_id=getattr(message, "id", None),
            input_tokens=getattr(usage, "input_tokens", None) if usage else None,
            output_tokens=getattr(usage, "output_tokens", None) if usage else None,
            finish_reason=getattr(message, "stop_reason", None),
            raw_metadata={"temperature": model_config.get("temperature"), "top_p": model_config.get("top_p")},
        )
