"""Governed strategic evidence assessment entry point."""

from dataclasses import dataclass

from strategic_evidence_assessment import (
    GovernedStrategicAssessmentResult,
    StrategicSourceDocument,
    StrategicEvidenceReference,
)

from strategic_evidence_admissibility import (
    StrategicEvidenceCandidate,
)

from strategic_evidence_review import (
    StrategicEvidenceReview,
)

from strategic_evidence_review_completeness import (
    ReviewCompletenessResult,
    assess_review_completeness,
)

from strategic_evidence_pipeline import (
    evaluate_reviewed_strategic_evidence,
)


@dataclass(frozen=True)
class GovernedEvidencePipelineResult:
    authorised: bool
    status: str
    completeness: ReviewCompletenessResult
    assessment: GovernedStrategicAssessmentResult | None
    rationale: str


def evaluate_complete_strategic_evidence(
    candidates: tuple[StrategicEvidenceCandidate, ...],
    reviews: tuple[StrategicEvidenceReview, ...],
    sources: tuple[StrategicSourceDocument, ...],
    confidence: str = "LOW",
) -> GovernedEvidencePipelineResult:

    if confidence not in ("LOW", "MEDIUM", "HIGH"):
        raise ValueError("Invalid assessment confidence.")

    candidates = tuple(candidates)
    reviews = tuple(reviews)
    sources = tuple(sources)

    if not sources:
        raise ValueError("Strategic source documents are required.")

    source_index = {}

    for source in sources:

        if not isinstance(source, StrategicSourceDocument):
            raise ValueError("Invalid strategic source document.")

        if source.source_id in source_index:
            raise ValueError("Duplicate source document.")

        source_index[source.source_id] = source.content

    completeness = assess_review_completeness(
        candidates,
        reviews,
    )

    for candidate in candidates:

        reference = candidate.reference

        if not isinstance(
            reference, StrategicEvidenceReference
        ):
            raise ValueError("Invalid evidence reference.")

        if (
            reference.source_id not in source_index
            or reference.excerpt
            not in source_index[reference.source_id]
        ):
            return GovernedEvidencePipelineResult(
                authorised=False,
                status="CANDIDATE_VERIFICATION_FAILED",
                completeness=completeness,
                assessment=None,
                rationale=(
                    "A registered evidence candidate failed "
                    "source verification."
                ),
            )

    if not completeness.complete:

        return GovernedEvidencePipelineResult(
            authorised=False,
            status="INCOMPLETE_EVIDENCE_REVIEW",
            completeness=completeness,
            assessment=None,
            rationale=completeness.rationale,
        )

    assessment = evaluate_reviewed_strategic_evidence(
        reviews=reviews,
        sources=sources,
        confidence=confidence,
    )

    return GovernedEvidencePipelineResult(
        authorised=assessment.authorised,
        status=assessment.status,
        completeness=completeness,
        assessment=assessment,
        rationale=assessment.rationale,
    )
