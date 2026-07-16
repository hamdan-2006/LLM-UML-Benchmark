from evaluation.aggregation.uuaf import aggregate_uuaf
from evaluation.comparators.semantic import (
    compare_class,
    compare_sequence,
    compare_usecase,
)
from evaluation.comparison import compare_multisets
from evaluation.parser.canonical import (
    parse_class,
    parse_sequence,
    parse_usecase,
)

from evaluation.parser.json_response import parse_json_response

def test_basic_multiset_comparison():
    result = compare_multisets(
        ["customer", "admin"],
        ["customer", "manager"],
    )
    assert result.tp == 1
    assert result.fp == 1
    assert result.fn == 1
    assert result.f1 == 0.5


def test_usecase_exact_match():
    data = {
        "diagram_id": "UC001",
        "actors": ["Customer"],
        "use_cases": ["Checkout"],
        "associations": [
            {"actor": "Customer", "use_case": "Checkout"}
        ],
        "include_relationships": [],
        "extend_relationships": [],
        "generalizations": [],
        "functional_requirements": [
            {"id": "FR1", "requirement": "Customer checks out."}
        ],
    }
    model = parse_usecase(data)
    comparison = compare_usecase(model, model)
    assert all(
        result.f1 == 1.0
        for result in comparison.concept_results.values()
    )


def test_class_attribute_omission():
    gold = parse_class(
        {
            "diagram_id": "CL001",
            "classes": [
                {
                    "name": "Customer",
                    "attributes": ["id", "name", "email"],
                    "operations": ["login()", "logout()"],
                }
            ],
            "relationships": [],
            "functional_requirements": [],
        }
    )
    predicted = parse_class(
        {
            "diagram_id": "CL001",
            "classes": [
                {
                    "name": "Customer",
                    "attributes": ["id", "email"],
                    "operations": ["login()"],
                }
            ],
            "relationships": [],
            "functional_requirements": [],
        }
    )
    comparison = compare_class(predicted, gold)
    attributes = comparison.concept_results["attributes"]
    operations = comparison.concept_results["operations"]
    assert attributes.tp == 2
    assert attributes.fp == 0
    assert attributes.fn == 1
    assert round(attributes.f1, 3) == 0.8
    assert operations.tp == 1
    assert operations.fn == 1


def test_sequence_order_error():
    gold = parse_sequence(
        {
            "diagram_id": "SQ001",
            "participants": ["User", "System"],
            "messages": [
                {
                    "sequence": 1,
                    "sender": "User",
                    "receiver": "System",
                    "message": "login",
                    "type": "synchronous",
                },
                {
                    "sequence": 2,
                    "sender": "System",
                    "receiver": "User",
                    "message": "success",
                    "type": "return",
                },
            ],
            "combined_fragments": [],
            "functional_requirements": [],
        }
    )
    predicted = parse_sequence(
        {
            "diagram_id": "SQ001",
            "participants": ["User", "System"],
            "messages": [
                {
                    "sequence": 2,
                    "sender": "User",
                    "receiver": "System",
                    "message": "login",
                    "type": "synchronous",
                },
                {
                    "sequence": 1,
                    "sender": "System",
                    "receiver": "User",
                    "message": "success",
                    "type": "return",
                },
            ],
            "combined_fragments": [],
            "functional_requirements": [],
        }
    )
    comparison = compare_sequence(predicted, gold)
    assert comparison.concept_results["messages"].f1 == 1.0
    assert comparison.concept_results["message_order"].f1 == 0.0


def test_uuaf_aggregation():
    data = {
        "diagram_id": "UC001",
        "actors": ["Customer"],
        "use_cases": ["Checkout"],
        "associations": [
            {"actor": "Customer", "use_case": "Checkout"}
        ],
        "include_relationships": [],
        "extend_relationships": [],
        "generalizations": [],
        "functional_requirements": [],
    }
    model = parse_usecase(data)
    comparison = compare_usecase(model, model)
    assessment = aggregate_uuaf(
        comparison,
        json_valid=True,
        schema_valid=True,
        required_field_completeness=1.0,
    )
    assert assessment.structural_understanding == 1.0
    assert assessment.relationship_understanding == 1.0
    assert assessment.representation_quality == 1.0
    assert assessment.uml_understanding_score == 1.0
    from evaluation.parser.json_response import parse_json_response


def test_direct_json():
    result = parse_json_response('{"status": "OK"}')

    assert result.direct_json_valid is True
    assert result.recovered_json_valid is True
    assert result.recovery_method == "direct"
    assert result.data == {"status": "OK"}


def test_markdown_fenced_json():
    raw = '''```json
{
  "status": "OK"
}
```'''

    result = parse_json_response(raw)

    assert result.direct_json_valid is False
    assert result.recovered_json_valid is True
    assert result.recovery_method == "markdown_fence_removed"
    assert result.data == {"status": "OK"}


def test_json_with_introductory_text():
    raw = 'Here is the result:\n{"status": "OK"}'

    result = parse_json_response(raw)

    assert result.direct_json_valid is False
    assert result.recovered_json_valid is True
    assert result.recovery_method == "first_complete_object"


def test_truncated_json_missing_final_brace_is_recovered():
    result = parse_json_response('{"status": "OK"')

    assert result.direct_json_valid is False
    assert result.recovered_json_valid is True
    assert result.recovery_method == "missing_delimiters_completed"
    assert result.data == {"status": "OK"}
