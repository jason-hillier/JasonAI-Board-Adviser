"""Governed evidence pipeline integration tests."""

from dataclasses import replace

import pytest

from strategic_evidence_assessment import (
    STRATEGIC_DIMENSIONS,
    StrategicSourceDocument,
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

from strategic_evidence_governed_pipeline import (
    evaluate_complete_strategic_evidence,
)


def population():

    sources = []
    candidates = []
    reviews = []

    for dimension in STRATEGIC_DIMENSIONS:

        excerpt = f"Synthetic confirmation of {dimension}."

        source = StrategicSourceDocument(
            source_id=dimension,
            content=excerpt,
        )

        candidate = StrategicEvidenceCandidate(
            dimension=dimension,
            reference=StrategicEvidenceReference(
                source_id=source.source_id,
                excerpt=excerpt,
            ),
            category=EvidenceCategory.DOCUMENTED_FACT,
            direction=EvidenceDirection.SUPPORTING,
            materially_relevant=True,
            rationale="Synthetic integration fixture.",
        )

        review = StrategicEvidenceReview(
            candidate=candidate,
            reviewer_id="TEST-REVIEWER",
            decision=EvidenceReviewDecision.ACCEPTED,
            relevance_confirmed=True,
            credibility_confirmed=True,
            direction_confirmed=True,
            rationale="Synthetic review fixture.",
        )

        sources.append(source)
        candidates.append(candidate)
        reviews.append(review)

    return tuple(candidates), tuple(reviews), tuple(sources)


def test_complete_population_reaches_intervention():

    result = evaluate_complete_strategic_evidence(
        *population()
    )

    assert result.authorised
    assert result.completeness.complete
    assert result.assessment.sufficiency.sufficient

    assert (
        result.assessment.intervention.primary_intervention
        == "OPTIMISE"
    )


def test_missing_review_blocks_intervention():

    candidates, reviews, sources = population()

    result = evaluate_complete_strategic_evidence(
        candidates,
        reviews[:-1],
        sources,
    )

    assert not result.authorised
    assert result.assessment is None
    assert result.status == "INCOMPLETE_EVIDENCE_REVIEW"


def test_outstanding_review_blocks_intervention():

    candidates, reviews, sources = population()

    pending = replace(
        reviews[-1],
        decision=EvidenceReviewDecision.FURTHER_EVIDENCE_REQUIRED,
    )

    result = evaluate_complete_strategic_evidence(
        candidates,
        reviews[:-1] + (pending,),
        sources,
    )

    assert not result.authorised
    assert result.assessment is None
    assert result.status == "INCOMPLETE_EVIDENCE_REVIEW"


def test_rejected_evidence_does_not_establish_sufficiency():

    candidates, reviews, sources = population()

    rejected = replace(
        reviews[-1],
        decision=EvidenceReviewDecision.REJECTED,
    )

    result = evaluate_complete_strategic_evidence(
        candidates,
        reviews[:-1] + (rejected,),
        sources,
    )

    assert result.completeness.complete
    assert not result.authorised
    assert result.status == "INSUFFICIENT_EVIDENCE"


def test_source_tampering_blocks_intervention():

    candidates, reviews, sources = population()

    altered = replace(
        sources[-1],
        content="Different source content.",
    )

    result = evaluate_complete_strategic_evidence(
        candidates,
        reviews,
        sources[:-1] + (altered,),
    )

    assert not result.authorised
    assert result.assessment is None
    assert result.status == "CANDIDATE_VERIFICATION_FAILED"


def test_unreviewed_opposing_evidence_blocks_complete_case():

    candidates, reviews, sources = population()

    source = StrategicSourceDocument(
        source_id="OPPOSING",
        content="Commercial viability contradicted.",
    )

    opposing = replace(
        candidates[1],
        reference=StrategicEvidenceReference(
            source_id=source.source_id,
            excerpt=source.content,
        ),
        direction=EvidenceDirection.CONTRADICTING,
    )

    result = evaluate_complete_strategic_evidence(
        candidates + (opposing,),
        reviews,
        sources + (source,),
    )

    assert not result.authorised
    assert result.status == "INCOMPLETE_EVIDENCE_REVIEW"
    assert result.assessment is None


def test_empty_population_cannot_authorise():

    _, _, sources = population()

    result = evaluate_complete_strategic_evidence(
        (),
        (),
        sources,
    )

    assert result.completeness.complete
    assert not result.authorised
    assert result.status == "INSUFFICIENT_EVIDENCE"


def test_missing_sources_rejected():

    with pytest.raises(ValueError, match="required"):
        evaluate_complete_strategic_evidence((), (), ())


def test_duplicate_sources_rejected():

    candidates, reviews, sources = population()

    with pytest.raises(ValueError, match="Duplicate"):
        evaluate_complete_strategic_evidence(
            candidates,
            reviews,
            sources + (sources[0],),
        )


def test_invalid_confidence_rejected():

    with pytest.raises(ValueError, match="confidence"):
        evaluate_complete_strategic_evidence(
            *population(),
            confidence="CERTAIN",
        )
