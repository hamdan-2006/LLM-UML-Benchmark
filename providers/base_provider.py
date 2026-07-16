from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Mapping


class ProviderConfigurationError(RuntimeError):
    """Raised when a provider cannot be initialized from the environment."""


@dataclass(slots=True)
class ProviderResult:
    text: str
    provider: str
    model_id: str
    response_id: str | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    finish_reason: str | None = None
    raw_metadata: dict[str, Any] = field(default_factory=dict)

    def metadata_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload.pop("text", None)
        return payload


class BaseProvider(ABC):
    provider_name: str

    @abstractmethod
    def generate(
        self,
        *,
        prompt: str,
        image_path: Path,
        model_config: Mapping[str, Any],
    ) -> ProviderResult:
        """Generate a model response for one UML diagram image."""
        raise NotImplementedError
