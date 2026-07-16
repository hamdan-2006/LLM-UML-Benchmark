from evaluation.parser.json_response import parse_json_response


def test_missing_final_object_brace_is_recovered():
    raw = """
{
  "diagram_id": "SQ001",
  "participants": [],
  "messages": [],
  "combined_fragments": [],
  "functional_requirements": []
"""

    result = parse_json_response(raw)

    assert result.direct_json_valid is False
    assert result.recovered_json_valid is True
    assert result.recovery_method == "missing_delimiters_completed"
    assert result.data is not None
    assert result.data["diagram_id"] == "SQ001"


def test_missing_array_and_object_delimiters_are_recovered():
    raw = """
{
  "diagram_id": "UC001",
  "actors": [
    "Patron"
"""

    result = parse_json_response(raw)

    assert result.direct_json_valid is False
    assert result.recovered_json_valid is True
    assert result.recovery_method == "missing_delimiters_completed"
    assert result.data == {
        "diagram_id": "UC001",
        "actors": ["Patron"],
    }


def test_unterminated_string_is_not_repaired():
    raw = """
{
  "diagram_id": "UC001
"""

    result = parse_json_response(raw)

    assert result.direct_json_valid is False
    assert result.recovered_json_valid is False
    assert result.data is None


def test_mismatched_delimiters_are_not_repaired():
    raw = """
{
  "actors": [
    "Patron"
  }
"""

    result = parse_json_response(raw)

    assert result.direct_json_valid is False
    assert result.recovered_json_valid is False
    assert result.data is None


def test_missing_comma_is_not_repaired():
    raw = """
{
  "diagram_id": "UC001"
  "diagram_type": "UseCase"
}
"""

    result = parse_json_response(raw)

    assert result.direct_json_valid is False
    assert result.recovered_json_valid is False
    assert result.data is None