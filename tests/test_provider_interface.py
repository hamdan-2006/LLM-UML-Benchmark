from pathlib import Path

import pytest

from providers.base_provider import BaseProvider, ProviderResult
from providers.factory import create_provider
from providers.image_utils import image_mime_type


def test_provider_result_metadata_excludes_text():
    result = ProviderResult(text="secret body", provider="test", model_id="model")
    metadata = result.metadata_dict()
    assert "text" not in metadata
    assert metadata["provider"] == "test"


def test_factory_rejects_unknown_provider():
    with pytest.raises(ValueError, match="Unsupported provider"):
        create_provider("unknown")


def test_image_type_validation(tmp_path: Path):
    image = tmp_path / "diagram.png"
    image.write_bytes(b"not-a-real-image-but-type-check-only")
    assert image_mime_type(image) == "image/png"


def test_base_provider_is_abstract():
    with pytest.raises(TypeError):
        BaseProvider()  # type: ignore[abstract]
