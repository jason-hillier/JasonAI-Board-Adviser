"""Governed strategic assessment from reviewed evidence."""

from strategic_evidence_assessment import (
    STRATEGIC_DIMENSIONS,
    StrategicSourceDocument,
    StrategicDimensionAssessment,
    GovernedStrategicAssessmentResult,
    evaluate_governed_strategic_assessment,
)

from strategic_evidence_classifier import (
    classify_evaluated_evidence,
)

from strategic_evidence_admissibility import (
    EvidenceDirection,
)

from strategic_evidence_review import (
    StrategicEvidenceReview,
)


def build_reviewed_strategic_assessments(
    reviews: tuple[StrategicEvidenceReview, ...],
) -> tuple[StrategicDimensionAssessment, ...]:
    """Build strategic assessments from accepted reviews only."""

    reviews = tuple(reviews)
    seen = set()

    for review in reviews:

        if not isinstance(review, StrategicEvidenceReview):
            raise ValueError("Invalid strategic evidence review.")

        candidate = review.candidate

        identity = (
            candidate.dimension,
            candidate.reference.source_id,
            candidate.reference.excerpt,
        )

        if identity in seen:
            raise ValueError(
                "Duplicate or conflicting evidence reviews."
            )

        seen.add(identity)

    assessments = []

    for dimension in STRATEGIC_DIMENSIONS:

        supporting = []
        contradicting = []
        rationales = []

        for review in reviews:

            candidate = review.candidate

            if candidate.dimension != dimension:
                continue

            if not review.accepted:
                continue

            if candidate.direction == EvidenceDirection.SUPPORTING:
                supporting.append(candidate.reference)

            elif candidate.direction == EvidenceDirection.CONTRADICTING:
                contradicting.append(candidate.reference)

            else:
                raise ValueError(
                    "Accepted evidence has invalid direction."
                )

            rationales.append(review.rationale)

        rationale = (
            " | ".join(rationales)
            if rationales
            else "No accepted directional evidence is available."
        )

        assessment = classify_evaluated_evidence(
            dimension=dimension,
            rationale=rationale,
            supporting_evidence=tuple(supporting),
            contradicting_evidence=tuple(contradicting),
        )

        assessments.append(assessment)

    return tuple(assessments)


def evaluate_reviewed_strategic_evidence(
    reviews: tuple[StrategicEvidenceReview, ...],
    sources: tuple[StrategicSourceDocument, ...],
    confidence: str = "LOW",
) -> GovernedStrategicAssessmentResult:
    """Evaluate reviewed evidence through existing governance."""

    sources = tuple(sources)

    if not sources:
        raise ValueError("Strategic source documents are required.")

    assessments = build_reviewed_strategic_assessments(
        reviews
    )

    return evaluate_governed_strategic_assessment(
        assessments=assessments,
        sources=sources,
        confidence=confidence,
    )
