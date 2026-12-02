"""Deterministic evidence reconciliation tests."""

from dataclasses import replace

import pytest

from strategic_evidence_assessment import (
    StrategicSourceDocument,
    StrategicEvidenceReference,
)

from strategic_evidence_admissibility import (
    StrategicEvidenceCandidate,
    EvidenceCategory,
    EvidenceDirection,
)

from strategic_evidence_reconciliation import (
    reconcile_strategic_evidence,
)


A = StrategicSourceDocument(
    source_id="A",
    content="Market demand is strong. Management is confident.",
)

B = StrategicSourceDocument(
    source_id="B",
    content="The business model is profitable.",
)

SOURCES = (A, B)


def candidate(source, excerpt, **changes):

    values = {
        "dimension": "strategic_thesis_valid",
        "reference": StrategicEvidenceReference(
            source_id=source,
            excerpt=excerpt,
        ),
        "category": EvidenceCategory.DOCUMENTED_FACT,
        "direction": EvidenceDirection.SUPPORTING,
        "materially_relevant": True,
        "rationale": "Benchmark evidence.",
    }

    values.update(changes)

    return StrategicEvidenceCandidate(**values)


FIRST = candidate("A", "Market demand is strong.")

SECOND = candidate(
    "A",
    "Management is confident.",
    category=EvidenceCategory.MANAGEMENT_ASSERTION,
    direction=EvidenceDirection.NEUTRAL,
)

THIRD = candidate(
    "B",
    "The business model is profitable.",
    dimension="business_model_valid",
)


class MockExtractor:

    def __init__(self, *responses):

        self.responses = iter(responses)
        self.calls = []

    def __call__(self, sources, **kwargs):

        self.calls.append((sources, kwargs))

        return next(self.responses)


def test_complete_primary_requires_no_recovery():

    mock = MockExtractor((FIRST, SECOND, THIRD))

    result = reconcile_strategic_evidence(
        SOURCES,
        extractor=mock,
    )

    assert result.complete
    assert len(mock.calls) == 1
    assert result.recovered_candidate_count == 0


def test_missing_passage_recovered():

    mock = MockExtractor(
        (FIRST, THIRD),
        (SECOND,),
    )

    result = reconcile_strategic_evidence(
        SOURCES,
        extractor=mock,
    )

    assert result.complete
    assert result.primary_candidate_count == 2
    assert result.recovered_candidate_count == 1
    assert len(result.candidates) == 3
    assert result.coverage_percentage == 100.0


def test_secondary_retains_full_source_context():

    mock = MockExtractor(
        (FIRST, THIRD),
        (SECOND,),
    )

    reconcile_strategic_evidence(
        SOURCES,
        extractor=mock,
    )

    assert mock.calls[1][0] == (A,)


def test_primary_candidate_preserved():

    altered = replace(
        FIRST,
        direction=EvidenceDirection.CONTRADICTING,
    )

    mock = MockExtractor(
        (FIRST, THIRD),
        (altered, SECOND),
    )

    result = reconcile_strategic_evidence(
        SOURCES,
        extractor=mock,
    )

    assert FIRST in result.candidates
    assert altered not in result.candidates


def test_unresolved_passage_reported():

    mock = MockExtractor(
        (FIRST, THIRD),
        (),
    )

    result = reconcile_strategic_evidence(
        SOURCES,
        extractor=mock,
    )

    assert not result.complete
    assert len(result.unresolved_passages) == 1
    assert result.coverage_percentage == 66.67

    assert result.unresolved_passages[0].excerpt == (
        "Management is confident."
    )


def test_empty_extraction_not_complete():

    mock = MockExtractor((), (), ())

    result = reconcile_strategic_evidence(
        SOURCES,
        extractor=mock,
    )

    assert not result.complete
    assert result.coverage_percentage == 0.0
    assert len(result.unresolved_passages) == 3


def test_fabricated_primary_reference_rejected():

    fabricated = candidate("A", "Invented evidence.")

    mock = MockExtractor((fabricated,))

    with pytest.raises(ValueError, match="unregistered"):

        reconcile_strategic_evidence(
            SOURCES,
            extractor=mock,
        )


def test_fabricated_secondary_reference_rejected():

    fabricated = candidate("A", "Invented evidence.")

    mock = MockExtractor(
        (FIRST, THIRD),
        (fabricated,),
    )

    with pytest.raises(ValueError, match="unregistered"):

        reconcile_strategic_evidence(
            SOURCES,
            extractor=mock,
        )


def test_cross_source_secondary_reference_rejected():

    mock = MockExtractor(
        (FIRST, THIRD),
        (THIRD,),
    )

    with pytest.raises(ValueError, match="unregistered"):

        reconcile_strategic_evidence(
            SOURCES,
            extractor=mock,
        )


def test_duplicate_candidate_rejected():

    mock = MockExtractor((FIRST, FIRST))

    with pytest.raises(ValueError, match="Duplicate"):

        reconcile_strategic_evidence(
            SOURCES,
            extractor=mock,
        )


def test_invalid_candidate_rejected():

    mock = MockExtractor(("invalid",))

    with pytest.raises(ValueError, match="Invalid"):

        reconcile_strategic_evidence(
            SOURCES,
            extractor=mock,
        )


def test_model_and_client_forwarded():

    mock = MockExtractor(
        (FIRST, THIRD),
        (SECOND,),
    )

    client = object()

    reconcile_strategic_evidence(
        SOURCES,
        client=client,
        model="test-model",
        extractor=mock,
    )

    for _, kwargs in mock.calls:

        assert kwargs["client"] is client
        assert kwargs["model"] == "test-model"


def test_primary_coverage_retained():

    mock = MockExtractor(
        (FIRST, THIRD),
        (SECOND,),
    )

    result = reconcile_strategic_evidence(
        SOURCES,
        extractor=mock,
    )

    assert result.primary_covered_passages == (
        "P0001",
        "P0003",
    )

    assert result.covered_passages == (
        "P0001",
        "P0002",
        "P0003",
    )


def test_multiple_sources_recovered():

    mock = MockExtractor(
        (),
        (FIRST, SECOND),
        (THIRD,),
    )

    result = reconcile_strategic_evidence(
        SOURCES,
        extractor=mock,
    )

    assert result.complete
    assert result.recovered_candidate_count == 3
    assert len(mock.calls) == 3


def test_ambiguous_repeated_passages_rejected():

    source = StrategicSourceDocument(
        source_id="REPEATED",
        content="Repeated evidence. Repeated evidence.",
    )

    with pytest.raises(ValueError, match="Ambiguous"):

        reconcile_strategic_evidence(
            (source,),
            extractor=MockExtractor(),
        )
