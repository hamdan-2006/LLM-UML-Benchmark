from __future__ import annotations

import re
import unicodedata
from typing import Any, Iterable


def normalize_text(value: Any) -> str:
    """Deterministic text normalization used by UMLBench v1.0."""
    text = unicodedata.normalize("NFKC", str(value or ""))
    text = (
        text.replace("→", "->")
        .replace("⇒", "->")
        .replace("–", "-")
        .replace("—", "-")
    )
    text = re.sub(r"\s+", " ", text.strip())
    return text.casefold()


def normalize_declaration(value: Any) -> str:
    text = normalize_text(value)
    text = re.sub(r"\s*:\s*", ":", text)
    text = re.sub(r"\s*,\s*", ",", text)
    text = re.sub(r"\s*\(\s*", "(", text)
    text = re.sub(r"\s*\)\s*", ")", text)
    text = re.sub(r"\s*=\s*", "=", text)
    return text


def normalize_multiplicity(value: Any) -> str:
    text = normalize_text(value).replace(" ", "")
    aliases = {
        "*": "0..*",
        "many": "0..*",
        "one": "1",
        "zeroorone": "0..1",
        "oneormore": "1..*",
    }
    return aliases.get(text, text)


def normalize_requirement(value: Any) -> str:
    text = normalize_text(value)
    text = re.sub(r"^fr\d+\s*[:.\-]?\s*", "", text)
    text = re.sub(r"[.;]+$", "", text)
    return text


def normalize_unique(
    values: Iterable[Any],
    *,
    function=normalize_text,
) -> frozenset[str]:
    normalized = {function(value) for value in values}
    normalized.discard("")
    return frozenset(normalized)
