from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Mapping

from providers.base_provider import BaseProvider, ProviderConfigurationError, ProviderResult
from providers.image_utils import image_data_url


class OpenAIProvider(BaseProvider):
    provider_name = "openai"

    def __init__(self) -> None:
        if not os.getenv("OPENAI_API_KEY"):
            raise ProviderConfigurationError("OPENAI_API_KEY is not set.")
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise ProviderConfigurationError("Install the 'openai' package.") from exc
        self.client = OpenAI()

    def generate(self, *, prompt: str, image_path: Path, model_config: Mapping[str, Any]) -> ProviderResult:
        kwargs: dict[str, Any] = {
            "model": str(model_config["model_id"]),
            "max_output_tokens": int(model_config.get("max_output_tokens", 4096)),
            "input": [{"role": "user", "content": [
                {"type": "input_text", "text": prompt},
                {"type": "input_image", "image_url": image_data_url(image_path),
                 "detail": str(model_config.get("image_detail", "high"))},
            ]}],
        }
        if model_config.get("temperature") is not None:
            kwargs["temperature"] = float(model_config["temperature"])
        if model_config.get("top_p") is not None:
            kwargs["top_p"] = float(model_config["top_p"])
        response = self.client.responses.create(**kwargs)
        usage = getattr(response, "usage", None)
        return ProviderResult(
            text=(getattr(response, "output_text", "") or "").strip(),
            provider=self.provider_name,
            model_id=str(model_config["model_id"]),
            response_id=getattr(response, "id", None),
            input_tokens=getattr(usage, "input_tokens", None) if usage else None,
            output_tokens=getattr(usage, "output_tokens", None) if usage else None,
            raw_metadata={"temperature": model_config.get("temperature"), "top_p": model_config.get("top_p")},
        )
