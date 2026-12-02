"""Strategic evidence review completeness tests."""

from dataclasses import replace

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

from strategic_evidence_review_completeness import (
    assess_review_completeness,
)


def candidate(
    excerpt="Commercial viability confirmed.",
    direction=EvidenceDirection.SUPPORTING,
):

    return StrategicEvidenceCandidate(
        dimension="business_model_valid",
        reference=StrategicEvidenceReference(
            source_id="SOURCE-001",
            excerpt=excerpt,
        ),
        category=EvidenceCategory.DOCUMENTED_FACT,
        direction=direction,
        materially_relevant=True,
        rationale="Synthetic test evidence.",
    )


def review(
    evidence,
    decision=EvidenceReviewDecision.ACCEPTED,
):

    return StrategicEvidenceReview(
        candidate=evidence,
        reviewer_id="TEST-REVIEWER",
        decision=decision,
        relevance_confirmed=True,
        credibility_confirmed=True,
        direction_confirmed=True,
        rationale="Synthetic test review.",
    )


def test_complete_review_population():

    evidence = candidate()

    result = assess_review_completeness(
        (evidence,),
        (review(evidence),),
    )

    assert result.complete
    assert result.candidate_count == 1
    assert result.reviewed_count == 1


def test_missing_review_blocks_completion():

    evidence = candidate()

    result = assess_review_completeness(
        (evidence,),
        (),
    )

    assert not result.complete
    assert result.missing_reviews == (evidence,)


def test_omitted_contradictory_evidence_blocks_completion():

    supporting = candidate()

    contradicting = candidate(
        excerpt="Commercial viability contradicted.",
        direction=EvidenceDirection.CONTRADICTING,
    )

    result = assess_review_completeness(
        (supporting, contradicting),
        (review(supporting),),
    )

    assert not result.complete
    assert result.missing_reviews == (contradicting,)


def test_outstanding_review_blocks_completion():

    evidence = candidate()

    pending = review(
        evidence,
        EvidenceReviewDecision.FURTHER_EVIDENCE_REQUIRED,
    )

    result = assess_review_completeness(
        (evidence,),
        (pending,),
    )

    assert not result.complete
    assert result.outstanding_reviews == (pending,)


def test_rejected_evidence_accounted_for():

    evidence = candidate()

    result = assess_review_completeness(
        (evidence,),
        (
            review(
                evidence,
                EvidenceReviewDecision.REJECTED,
            ),
        ),
    )

    assert result.complete


def test_unregistered_candidate_rejected():

    with pytest.raises(ValueError, match="unregistered"):
        assess_review_completeness(
            (),
            (review(candidate()),),
        )


def test_altered_candidate_rejected():

    original = candidate()

    altered = replace(
        original,
        direction=EvidenceDirection.CONTRADICTING,
    )

    with pytest.raises(ValueError, match="altered"):
        assess_review_completeness(
            (original,),
            (review(altered),),
        )


def test_duplicate_candidate_rejected():

    evidence = candidate()

    with pytest.raises(ValueError, match="Duplicate"):
        assess_review_completeness(
            (evidence, evidence),
            (),
        )


def test_duplicate_review_rejected():

    evidence = candidate()
    reviewed = review(evidence)

    with pytest.raises(ValueError, match="Duplicate"):
        assess_review_completeness(
            (evidence,),
            (reviewed, reviewed),
        )


def test_empty_population_is_complete_but_not_sufficient():

    result = assess_review_completeness((), ())

    assert result.complete
    assert result.candidate_count == 0
    assert result.reviewed_count == 0


def test_invalid_candidate_rejected():

    with pytest.raises(ValueError):
        assess_review_completeness(("invalid",), ())


def test_invalid_review_rejected():

    with pytest.raises(ValueError):
        assess_review_completeness((), ("invalid",))
