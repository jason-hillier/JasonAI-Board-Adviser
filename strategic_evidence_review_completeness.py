"""Completeness controls for strategic evidence reviews."""

from dataclasses import dataclass

from strategic_evidence_admissibility import (
    StrategicEvidenceCandidate,
)

from strategic_evidence_review import (
    StrategicEvidenceReview,
    EvidenceReviewDecision,
)


@dataclass(frozen=True)
class ReviewCompletenessResult:
    complete: bool
    candidate_count: int
    reviewed_count: int
    missing_reviews: tuple[StrategicEvidenceCandidate, ...]
    outstanding_reviews: tuple[StrategicEvidenceReview, ...]
    rationale: str


def candidate_identity(candidate):

    return (
        candidate.dimension,
        candidate.reference.source_id,
        candidate.reference.excerpt,
    )


def assess_review_completeness(candidates, reviews):

    candidates = tuple(candidates)
    reviews = tuple(reviews)

    indexed = {}
    reviewed = {}

    for candidate in candidates:

        if not isinstance(
            candidate, StrategicEvidenceCandidate
        ):
            raise ValueError("Invalid evidence candidate.")

        identity = candidate_identity(candidate)

        if identity in indexed:
            raise ValueError("Duplicate evidence candidate.")

        indexed[identity] = candidate

    for review in reviews:

        if not isinstance(review, StrategicEvidenceReview):
            raise ValueError("Invalid evidence review.")

        identity = candidate_identity(review.candidate)

        if identity not in indexed:
            raise ValueError(
                "Review refers to an unregistered candidate."
            )

        if review.candidate != indexed[identity]:
            raise ValueError(
                "Evidence candidate altered during review."
            )

        if identity in reviewed:
            raise ValueError("Duplicate evidence review.")

        reviewed[identity] = review

    missing = tuple(
        candidate
        for identity, candidate in indexed.items()
        if identity not in reviewed
    )

    outstanding = tuple(
        review
        for review in reviews
        if review.decision
        == EvidenceReviewDecision.FURTHER_EVIDENCE_REQUIRED
    )

    complete = not missing and not outstanding

    rationale = (
        "All registered evidence candidates have received "
        "a completed review."
        if complete
        else
        "Missing or outstanding evidence reviews prevent "
        "definitive strategic assessment."
    )

    return ReviewCompletenessResult(
        complete=complete,
        candidate_count=len(candidates),
        reviewed_count=len(reviews),
        missing_reviews=missing,
        outstanding_reviews=outstanding,
        rationale=rationale,
    )
