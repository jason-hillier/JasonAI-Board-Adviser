"""Tests for deterministic strategic evidence classification."""

import pytest

from strategic_evidence_assessment import (
    EvidenceState,
    StrategicEvidenceReference,
    STRATEGIC_DIMENSIONS,
)

from strategic_evidence_classifier import (
    derive_evidence_state,
    classify_evaluated_evidence,
)


SUPPORT = StrategicEvidenceReference(
    source_id="SOURCE-001",
    excerpt="Independent analysis confirms market demand.",
)

CONTRADICTION = StrategicEvidenceReference(
    source_id="SOURCE-002",
    excerpt="Independent analysis rejects market demand.",
)


@pytest.mark.parametrize(
    "supporting,contradicting,expected",
    [
        ((), (), EvidenceState.UNKNOWN),
        ((SUPPORT,), (), EvidenceState.SUPPORTED),
        ((), (CONTRADICTION,), EvidenceState.CONTRADICTED),
        (
            (SUPPORT,),
            (CONTRADICTION,),
            EvidenceState.CONFLICTED,
        ),
    ],
)
def test_deterministic_classification(
    supporting, contradicting, expected
):
    assert derive_evidence_state(
        supporting, contradicting
    ) == expected


def test_identical_opposing_evidence_rejected():
    with pytest.raises(ValueError, match="Identical"):
        derive_evidence_state((SUPPORT,), (SUPPORT,))


def test_duplicate_supporting_evidence_rejected():
    with pytest.raises(ValueError, match="Duplicate"):
        derive_evidence_state((SUPPORT, SUPPORT), ())


def test_duplicate_contradicting_evidence_rejected():
    with pytest.raises(ValueError, match="Duplicate"):
        derive_evidence_state(
            (), (CONTRADICTION, CONTRADICTION)
        )


def test_invalid_reference_rejected():
    with pytest.raises(ValueError):
        derive_evidence_state(("invalid",), ())


@pytest.mark.parametrize("dimension", STRATEGIC_DIMENSIONS)
def test_all_dimensions_classified(dimension):
    result = classify_evaluated_evidence(
        dimension=dimension,
        rationale="Insufficient admissible evidence.",
    )

    assert result.dimension == dimension
    assert result.state == EvidenceState.UNKNOWN


def test_assessment_state_derived_from_evidence():
    result = classify_evaluated_evidence(
        dimension="strategic_thesis_valid",
        rationale="Market demand independently validated.",
        supporting_evidence=(SUPPORT,),
    )

    assert result.state == EvidenceState.SUPPORTED
    assert result.boolean_value is True


def test_invalid_dimension_rejected():
    with pytest.raises(ValueError):
        classify_evaluated_evidence(
            dimension="invalid",
            rationale="Assessment.",
        )
