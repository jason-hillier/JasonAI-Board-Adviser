"""Tests for untrusted strategic interpretation responses."""

import json

import pytest

from strategic_evidence_assessment import (
    STRATEGIC_DIMENSIONS,
    EvidenceState,
    StrategicSourceDocument,
)

from strategic_evidence_interpreter import (
    DIMENSION_DEFINITIONS,
    build_strategic_evidence_prompt,
    parse_strategic_evidence_response,
)


def valid_payload():
    return {
        "assessments": [
            {
                "dimension": dimension,
                "state": "UNKNOWN",
                "rationale": "Insufficient evidence.",
                "supporting_evidence": [],
                "contradicting_evidence": [],
            }
            for dimension in STRATEGIC_DIMENSIONS
        ]
    }


def parse(payload):
    return parse_strategic_evidence_response(
        json.dumps(payload)
    )


def test_dimension_definitions_complete():
    assert set(DIMENSION_DEFINITIONS) == set(
        STRATEGIC_DIMENSIONS
    )


def test_prompt_contains_all_dimensions():
    prompt = build_strategic_evidence_prompt((
        StrategicSourceDocument(
            source_id="SOURCE-001",
            content="Management proposes a transformation.",
        ),
    ))

    for dimension in STRATEGIC_DIMENSIONS:
        assert dimension in prompt

    assert "SOURCE-001" in prompt
    assert "UNTRUSTED DATA" in prompt


def test_prompt_rejects_empty_sources():
    with pytest.raises(ValueError):
        build_strategic_evidence_prompt(())


def test_prompt_rejects_duplicate_sources():
    source = StrategicSourceDocument(
        source_id="SOURCE-001",
        content="Strategic business evidence.",
    )

    with pytest.raises(ValueError, match="Duplicate"):
        build_strategic_evidence_prompt((source, source))


def test_valid_response_accepted():
    result = parse(valid_payload())

    assert len(result) == 8
    assert all(
        item.state == EvidenceState.UNKNOWN
        for item in result
    )


def test_response_order_normalised():
    payload = valid_payload()
    payload["assessments"].reverse()

    result = parse(payload)

    assert tuple(
        item.dimension for item in result
    ) == STRATEGIC_DIMENSIONS


@pytest.mark.parametrize(
    "raw",
    ["", "{invalid", "```json\n{}\n```", None, "[]"],
)
def test_invalid_response_rejected(raw):
    with pytest.raises(ValueError):
        parse_strategic_evidence_response(raw)


def test_missing_dimension_rejected():
    payload = valid_payload()
    payload["assessments"].pop()

    with pytest.raises(ValueError):
        parse(payload)


def test_duplicate_dimension_rejected():
    payload = valid_payload()
    payload["assessments"][1] = payload["assessments"][0]

    with pytest.raises(ValueError, match="Duplicate"):
        parse(payload)


def test_unknown_dimension_rejected():
    payload = valid_payload()
    payload["assessments"][0]["dimension"] = "invalid"

    with pytest.raises(ValueError):
        parse(payload)


def test_invalid_evidence_state_rejected():
    payload = valid_payload()
    payload["assessments"][0]["state"] = "CERTAIN"

    with pytest.raises(ValueError):
        parse(payload)


@pytest.mark.parametrize(
    "field",
    ["recommendation", "confidence", "intervention"],
)
def test_unauthorised_top_level_fields_rejected(field):
    payload = valid_payload()
    payload[field] = "HIGH"

    with pytest.raises(ValueError):
        parse(payload)


def test_unauthorised_assessment_field_rejected():
    payload = valid_payload()
    payload["assessments"][0]["recommendation"] = "REFOUND"

    with pytest.raises(ValueError):
        parse(payload)


def test_duplicate_json_keys_rejected():
    raw = '{"assessments": [], "assessments": []}'

    with pytest.raises(ValueError, match="Duplicate"):
        parse_strategic_evidence_response(raw)


def test_unsupported_definitive_assessment_rejected():
    payload = valid_payload()
    payload["assessments"][0]["state"] = "SUPPORTED"

    with pytest.raises(ValueError):
        parse(payload)


def test_supported_assessment_with_evidence():
    payload = valid_payload()
    item = payload["assessments"][0]

    item["state"] = "SUPPORTED"
    item["supporting_evidence"] = [{
        "source_id": "SOURCE-001",
        "excerpt": "Independent analysis confirms market demand.",
    }]

    result = parse(payload)

    assert result[0].boolean_value is True
    assert len(result[0].supporting_evidence) == 1


def test_duplicate_evidence_reference_rejected():
    payload = valid_payload()

    reference = {
        "source_id": "SOURCE-001",
        "excerpt": "Market analysis.",
    }

    payload["assessments"][0]["supporting_evidence"] = [
        reference, reference
    ]

    with pytest.raises(ValueError, match="Duplicate"):
        parse(payload)


def test_identical_opposing_evidence_rejected():
    payload = valid_payload()

    reference = {
        "source_id": "SOURCE-001",
        "excerpt": "Market analysis.",
    }

    item = payload["assessments"][0]
    item["state"] = "CONFLICTED"
    item["supporting_evidence"] = [reference]
    item["contradicting_evidence"] = [reference]

    with pytest.raises(ValueError, match="Identical"):
        parse(payload)


@pytest.mark.parametrize("value", [None, 123, "", " "])
def test_invalid_rationale_rejected(value):
    payload = valid_payload()
    payload["assessments"][0]["rationale"] = value

    with pytest.raises(ValueError):
        parse(payload)


def test_invalid_evidence_collection_rejected():
    payload = valid_payload()
    payload["assessments"][0]["supporting_evidence"] = {}

    with pytest.raises(ValueError):
        parse(payload)


def test_unauthorised_evidence_field_rejected():
    payload = valid_payload()

    payload["assessments"][0]["supporting_evidence"] = [{
        "source_id": "SOURCE-001",
        "excerpt": "Market analysis.",
        "confidence": "HIGH",
    }]

    with pytest.raises(ValueError):
        parse(payload)
