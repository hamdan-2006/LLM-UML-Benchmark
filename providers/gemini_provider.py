from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Mapping

from providers.base_provider import BaseProvider, ProviderConfigurationError, ProviderResult
from providers.image_utils import image_mime_type


class GeminiProvider(BaseProvider):
    provider_name = "gemini"

    def __init__(self) -> None:
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ProviderConfigurationError("GEMINI_API_KEY or GOOGLE_API_KEY is not set.")
        try:
            from google import genai
        except ImportError as exc:
            raise ProviderConfigurationError("Install the 'google-genai' package.") from exc
        self._types = __import__("google.genai.types", fromlist=["types"])
        self.client = genai.Client(api_key=api_key)

    def generate(self, *, prompt: str, image_path: Path, model_config: Mapping[str, Any]) -> ProviderResult:
        part = self._types.Part.from_bytes(data=image_path.read_bytes(), mime_type=image_mime_type(image_path))
        config = self._types.GenerateContentConfig(
            temperature=float(model_config.get("temperature", 0.0)),
            top_p=float(model_config.get("top_p", 1.0)),
            max_output_tokens=int(model_config.get("max_output_tokens", 4096)),
            response_mime_type="application/json",
        )
        response = self.client.models.generate_content(
            model=str(model_config["model_id"]), contents=[part, prompt], config=config
        )
        usage = getattr(response, "usage_metadata", None)
        candidates = getattr(response, "candidates", None) or []
        return ProviderResult(
            text=(getattr(response, "text", "") or "").strip(), provider=self.provider_name,
            model_id=str(model_config["model_id"]), response_id=getattr(response, "response_id", None),
            input_tokens=getattr(usage, "prompt_token_count", None) if usage else None,
            output_tokens=getattr(usage, "candidates_token_count", None) if usage else None,
            finish_reason=str(getattr(candidates[0], "finish_reason", "")) if candidates else None,
            raw_metadata={"temperature": model_config.get("temperature"), "top_p": model_config.get("top_p")},
        )
