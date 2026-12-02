"""Integration tests for reviewed strategic evidence."""

import pytest

from strategic_evidence_assessment import (
    STRATEGIC_DIMENSIONS,
    StrategicSourceDocument,
    StrategicEvidenceReference,
    EvidenceState,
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

from strategic_evidence_pipeline import (
    build_reviewed_strategic_assessments,
    evaluate_reviewed_strategic_evidence,
)


SOURCES = (
    StrategicSourceDocument(
        source_id="SOURCE-001",
        content="Commercial sustainability confirmed.",
    ),
    StrategicSourceDocument(
        source_id="SOURCE-002",
        content="Commercial sustainability contradicted.",
    ),
)


def make_review(
    dimension="business_model_valid",
    direction=EvidenceDirection.SUPPORTING,
    decision=EvidenceReviewDecision.ACCEPTED,
    source_id="SOURCE-001",
    excerpt="Commercial sustainability confirmed.",
):
    candidate = StrategicEvidenceCandidate(
        dimension=dimension,
        reference=StrategicEvidenceReference(
            source_id=source_id,
            excerpt=excerpt,
        ),
        category=EvidenceCategory.DOCUMENTED_FACT,
        direction=direction,
        materially_relevant=True,
        rationale="Synthetic benchmark evidence.",
    )

    return StrategicEvidenceReview(
        candidate=candidate,
        reviewer_id="TEST-REVIEWER",
        decision=decision,
        relevance_confirmed=True,
        credibility_confirmed=True,
        direction_confirmed=True,
        rationale="Simulated semantic review.",
    )


def get_business_model_assessment(reviews):
    assessments = build_reviewed_strategic_assessments(
        reviews
    )

    return next(
        item for item in assessments
        if item.dimension == "business_model_valid"
    )


def test_empty_reviews_produce_all_unknown():
    assessments = build_reviewed_strategic_assessments(())

    assert len(assessments) == 8
    assert all(
        item.state == EvidenceState.UNKNOWN
        for item in assessments
    )


def test_accepted_supporting_evidence():
    result = get_business_model_assessment(
        (make_review(),)
    )

    assert result.state == EvidenceState.SUPPORTED


def test_accepted_contradicting_evidence():
    result = get_business_model_assessment((
        make_review(
            direction=EvidenceDirection.CONTRADICTING,
            source_id="SOURCE-002",
            excerpt="Commercial sustainability contradicted.",
        ),
    ))

    assert result.state == EvidenceState.CONTRADICTED


@pytest.mark.parametrize(
    "decision",
    [
        EvidenceReviewDecision.REJECTED,
        EvidenceReviewDecision.FURTHER_EVIDENCE_REQUIRED,
    ],
)
def test_nonaccepted_evidence_excluded(decision):
    result = get_business_model_assessment((
        make_review(decision=decision),
    ))

    assert result.state == EvidenceState.UNKNOWN
    assert not result.supporting_evidence


def test_conflicting_accepted_evidence():
    result = get_business_model_assessment((
        make_review(),
        make_review(
            direction=EvidenceDirection.CONTRADICTING,
            source_id="SOURCE-002",
            excerpt="Commercial sustainability contradicted.",
        ),
    ))

    assert result.state == EvidenceState.CONFLICTED


def test_duplicate_reviews_rejected():
    review = make_review()

    with pytest.raises(ValueError, match="Duplicate"):
        build_reviewed_strategic_assessments(
            (review, review)
        )


def test_invalid_review_rejected():
    with pytest.raises(ValueError):
        build_reviewed_strategic_assessments(
            ("invalid",)
        )


def test_empty_reviews_block_intervention():
    result = evaluate_reviewed_strategic_evidence(
        (), SOURCES
    )

    assert result.authorised is False
    assert result.intervention is None
    assert result.status == "INSUFFICIENT_EVIDENCE"


def test_partial_evidence_blocks_intervention():
    result = evaluate_reviewed_strategic_evidence(
        (make_review(),), SOURCES
    )

    assert result.authorised is False
    assert result.intervention is None
    assert result.sufficiency.coverage_percentage == 12.5


def test_accepted_fabricated_excerpt_blocks_intervention():
    result = evaluate_reviewed_strategic_evidence(
        (make_review(excerpt="Fabricated evidence."),),
        SOURCES,
    )

    assert result.authorised is False
    assert result.intervention is None
    assert result.status == "EVIDENCE_VERIFICATION_FAILED"


def test_missing_sources_rejected():
    with pytest.raises(ValueError):
        evaluate_reviewed_strategic_evidence((), ())


def test_all_dimensions_preserved_in_order():
    assessments = build_reviewed_strategic_assessments(())

    assert tuple(
        item.dimension for item in assessments
    ) == STRATEGIC_DIMENSIONS
