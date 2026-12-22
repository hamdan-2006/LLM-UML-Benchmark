from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class JsonParseResult:
    data: dict[str, Any] | None
    direct_json_valid: bool
    recovered_json_valid: bool
    recovery_method: str | None
    error: str | None


def parse_json_response(raw_text: str) -> JsonParseResult:
    """
    Parse an LLM response as a top-level JSON object.

    Recovery order:
    1. Direct JSON parsing.
    2. Remove one outer Markdown code fence.
    3. Extract the first complete top-level JSON object.
    4. Conservatively append missing closing braces/brackets.

    The parser never changes field names, values, commas, quotation marks,
    or semantic content.
    """
    text = raw_text.strip()

    if not text:
        return JsonParseResult(
            data=None,
            direct_json_valid=False,
            recovered_json_valid=False,
            recovery_method=None,
            error="The model response is empty.",
        )

    # 1. Direct parsing
    direct_result = _try_parse_object(text)

    if direct_result is not None:
        return JsonParseResult(
            data=direct_result,
            direct_json_valid=True,
            recovered_json_valid=True,
            recovery_method="direct",
            error=None,
        )

    try:
        json.loads(text)
    except json.JSONDecodeError as direct_error:
        direct_message = str(direct_error)
    else:
        direct_message = "Top-level JSON value is not an object."

    # 2. Remove one outer Markdown code fence
    unfenced = _remove_outer_code_fence(text)

    if unfenced != text:
        unfenced_result = _try_parse_object(unfenced)

        if unfenced_result is not None:
            return JsonParseResult(
                data=unfenced_result,
                direct_json_valid=False,
                recovered_json_valid=True,
                recovery_method="markdown_fence_removed",
                error=None,
            )

    # 3. Extract the first complete top-level JSON object
    candidate = _extract_first_json_object(unfenced)

    if candidate is not None:
        candidate_result = _try_parse_object(candidate)

        if candidate_result is not None:
            return JsonParseResult(
                data=candidate_result,
                direct_json_valid=False,
                recovered_json_valid=True,
                recovery_method="first_complete_object",
                error=None,
            )

    # 4. Append only missing closing braces/brackets
    completed = _complete_missing_delimiters(unfenced)

    if completed is not None and completed != unfenced:
        completed_result = _try_parse_object(completed)

        if completed_result is not None:
            return JsonParseResult(
                data=completed_result,
                direct_json_valid=False,
                recovered_json_valid=True,
                recovery_method="missing_delimiters_completed",
                error=None,
            )

    return JsonParseResult(
        data=None,
        direct_json_valid=False,
        recovered_json_valid=False,
        recovery_method=None,
        error=direct_message,
    )


def _try_parse_object(text: str) -> dict[str, Any] | None:
    """
    Return a parsed top-level JSON object, or None when parsing fails or the
    top-level value is not an object.
    """
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None

    if not isinstance(data, dict):
        return None

    return data


def _remove_outer_code_fence(text: str) -> str:
    """
    Remove exactly one surrounding Markdown code fence.

    Supported opening fences:
    - ```json
    - ```

    The closing fence must be the final non-whitespace line.
    """
    lines = text.strip().splitlines()

    if len(lines) < 3:
        return text

    first = lines[0].strip().casefold()
    last = lines[-1].strip()

    if first in {"```json", "```"} and last == "```":
        return "\n".join(lines[1:-1]).strip()

    return text


def _extract_first_json_object(text: str) -> str | None:
    """
    Extract the first complete top-level JSON object while respecting quoted
    strings and escaped quotation marks.
    """
    start = text.find("{")

    if start == -1:
        return None

    stack: list[str] = []
    in_string = False
    escaped = False

    for index in range(start, len(text)):
        char = text[index]

        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False

            continue

        if char == '"':
            in_string = True
            continue

        if char in "{[":
            stack.append(char)
            continue

        if char in "}]":
            if not stack:
                return None

            opening = stack[-1]

            if (
                opening == "{"
                and char != "}"
            ) or (
                opening == "["
                and char != "]"
            ):
                return None

            stack.pop()

            if not stack:
                return text[start : index + 1]

    return None


def _complete_missing_delimiters(text: str) -> str | None:
    """
    Append missing closing braces or brackets only.

    Recovery is allowed only when:

    - the response contains a top-level JSON object;
    - all existing delimiters are correctly nested;
    - no unmatched closing delimiter appears;
    - the response does not end inside a quoted string;
    - no dangling escape character remains.

    Examples:

        {"a": [1, 2]
        becomes
        {"a": [1, 2]}

        {"a": 1
        becomes
        {"a": 1}

    This function does not repair commas, quotations, keys, values, or other
    malformed syntax.
    """
    start = text.find("{")

    if start == -1:
        return None

    candidate = text[start:].strip()

    stack: list[str] = []
    in_string = False
    escaped = False

    for char in candidate:
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False

            continue

        if char == '"':
            in_string = True
            continue

        if char in "{[":
            stack.append(char)
            continue

        if char in "}]":
            if not stack:
                return None

            opening = stack[-1]

            if opening == "{" and char != "}":
                return None

            if opening == "[" and char != "]":
                return None

            stack.pop()

    # Do not modify responses ending inside a string or after a dangling slash.
    if in_string or escaped:
        return None

    if not stack:
        return None

    closing = "".join(
        "}" if opening == "{" else "]"
        for opening in reversed(stack)
    )

    return candidate + closing
