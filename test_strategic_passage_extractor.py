"""Passage-based extraction tests."""

import json

import pytest

from strategic_evidence_assessment import (
    StrategicSourceDocument,
)

from strategic_passage_extractor import (
    build_passage_index,
    build_passage_extraction_schema,
    build_passage_extraction_prompt,
    parse_passage_candidates,
    extract_passage_evidence,
)


SOURCES = (
    StrategicSourceDocument(
        source_id="MARKET-001",
        content=(
            "An independent market assessment confirms "
            "that the company's strategic proposition "
            "remains commercially relevant. "
            "The assessment identifies a 24-month "
            "market opportunity window."
        ),
    ),
)


def candidate(**changes):

    item = {
        "passage_id": "P0001",
        "dimension": "strategic_thesis_valid",
        "category": "DOCUMENTED_FACT",
        "direction": "SUPPORTING",
        "materially_relevant": True,
        "rationale": "Documented market assessment.",
    }

    item.update(changes)

    return item


def response(*items):

    return json.dumps({"candidates": list(items)})


def test_exact_original_passage_retrieved():

    result = parse_passage_candidates(
        response(candidate()),
        SOURCES,
    )

    passage = build_passage_index(SOURCES)["P0001"]

    assert result[0].reference.excerpt == passage.excerpt
    assert result[0].reference.source_id == "MARKET-001"


def test_second_passage_retrieved():

    result = parse_passage_candidates(
        response(candidate(passage_id="P0002")),
        SOURCES,
    )

    assert result[0].reference.excerpt == (
        "The assessment identifies a 24-month "
        "market opportunity window."
    )


def test_unknown_passage_rejected():

    with pytest.raises(ValueError, match="Unknown"):
        parse_passage_candidates(
            response(candidate(passage_id="P9999")),
            SOURCES,
        )


def test_generated_quotation_rejected():

    with pytest.raises(ValueError):
        parse_passage_candidates(
            response(candidate(excerpt="Fabricated quote")),
            SOURCES,
        )


def test_generated_source_identifier_rejected():

    with pytest.raises(ValueError):
        parse_passage_candidates(
            response(candidate(source_id="FABRICATED")),
            SOURCES,
        )


def test_duplicate_candidate_rejected():

    with pytest.raises(ValueError, match="Duplicate"):
        parse_passage_candidates(
            response(candidate(), candidate()),
            SOURCES,
        )


def test_multiple_dimensions_allowed():

    result = parse_passage_candidates(
        response(
            candidate(),
            candidate(dimension="business_model_valid"),
        ),
        SOURCES,
    )

    assert len(result) == 2


@pytest.mark.parametrize(
    "changes",
    [
        {"dimension": "INVALID"},
        {"category": "INVALID"},
        {"direction": "INVALID"},
        {"materially_relevant": "true"},
        {"rationale": ""},
    ],
)
def test_invalid_candidate_rejected(changes):

    with pytest.raises(ValueError):
        parse_passage_candidates(
            response(candidate(**changes)),
            SOURCES,
        )


def test_empty_candidates_allowed():

    assert parse_passage_candidates(
        response(),
        SOURCES,
    ) == ()


def test_schema_excludes_generated_quotations():

    schema = build_passage_extraction_schema()

    fields = schema["properties"]["candidates"][
        "items"
    ]["properties"]

    assert "excerpt" not in fields
    assert "source_id" not in fields
    assert "passage_id" in fields


def test_prompt_contains_registered_passages():

    prompt = build_passage_extraction_prompt(SOURCES)

    assert "P0001" in prompt
    assert "P0002" in prompt
    assert "MARKET-001" in prompt


def test_mock_llm_extraction():

    class MockClient:

        def chat(self, **kwargs):

            assert kwargs["options"]["temperature"] == 0.0

            return {
                "message": {
                    "content": response(candidate())
                }
            }

    result = extract_passage_evidence(
        SOURCES,
        client=MockClient(),
    )

    assert len(result) == 1
    assert result[0].reference.source_id == "MARKET-001"


def test_invalid_model_rejected():

    with pytest.raises(ValueError, match="model"):
        extract_passage_evidence(
            SOURCES,
            model="",
        )
