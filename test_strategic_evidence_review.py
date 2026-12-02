"""Tests for the strategic evidence review contract."""

import pytest

from strategic_evidence_assessment import (
    StrategicEvidenceReference,
)

from strategic_evidence_admissibility import (
    StrategicEvidenceCandidate,
    EvidenceCategory,
    EvidenceDirection,
)

from strategic_evidence_review import (
    StrategicEvidenceReview,
    EvidenceReviewDecision,
)


def make_candidate(**overrides):
    values = {
        "dimension": "business_model_valid",
        "reference": StrategicEvidenceReference(
            source_id="SOURCE-001",
            excerpt="Audited results confirm positive cash flow.",
        ),
        "category": EvidenceCategory.DOCUMENTED_FACT,
        "direction": EvidenceDirection.SUPPORTING,
        "materially_relevant": True,
        "rationale": "Candidate commercial evidence.",
    }

    values.update(overrides)

    return StrategicEvidenceCandidate(**values)


def make_review(**overrides):
    values = {
        "candidate": make_candidate(),
        "reviewer_id": "REVIEWER-001",
        "decision": EvidenceReviewDecision.ACCEPTED,
        "relevance_confirmed": True,
        "credibility_confirmed": True,
        "direction_confirmed": True,
        "rationale": "Reviewed against supporting evidence.",
    }

    values.update(overrides)

    return StrategicEvidenceReview(**values)


def test_accepted_review():
    assert make_review().accepted is True


@pytest.mark.parametrize(
    "decision",
    [
        EvidenceReviewDecision.REJECTED,
        EvidenceReviewDecision.FURTHER_EVIDENCE_REQUIRED,
    ],
)
def test_nonaccepted_review(decision):
    assert make_review(decision=decision).accepted is False


@pytest.mark.parametrize(
    "field",
    [
        "relevance_confirmed",
        "credibility_confirmed",
        "direction_confirmed",
    ],
)
def test_acceptance_requires_all_confirmations(field):
    with pytest.raises(ValueError, match="confirmations"):
        make_review(**{field: False})


@pytest.mark.parametrize(
    "category",
    [
        EvidenceCategory.MANAGEMENT_ASSERTION,
        EvidenceCategory.UNSUBSTANTIATED_ASSUMPTION,
    ],
)
def test_inadmissible_categories_cannot_be_accepted(category):
    with pytest.raises(ValueError, match="Inadmissible"):
        make_review(
            candidate=make_candidate(category=category)
        )


def test_neutral_evidence_cannot_be_accepted():
    with pytest.raises(ValueError, match="Inadmissible"):
        make_review(
            candidate=make_candidate(
                direction=EvidenceDirection.NEUTRAL
            )
        )


def test_irrelevant_evidence_cannot_be_accepted():
    with pytest.raises(ValueError, match="Inadmissible"):
        make_review(
            candidate=make_candidate(
                materially_relevant=False
            )
        )


def test_review_can_accept_validated_analytical_inference():
    result = make_review(
        candidate=make_candidate(
            category=EvidenceCategory.ANALYTICAL_INFERENCE
        )
    )

    assert result.accepted is True


@pytest.mark.parametrize(
    "overrides",
    [
        {"candidate": "invalid"},
        {"reviewer_id": ""},
        {"reviewer_id": None},
        {"decision": "ACCEPTED"},
        {"relevance_confirmed": "true"},
        {"credibility_confirmed": 1},
        {"direction_confirmed": None},
        {"rationale": ""},
        {"rationale": " "},
        {"rationale": None},
    ],
)
def test_invalid_review_rejected(overrides):
    with pytest.raises(ValueError):
        make_review(**overrides)
