"""Coverage-gated strategic evidence authorisation."""

from dataclasses import dataclass

from strategic_evidence_reconciliation import (
    ReconciledEvidenceResult,
    validate_candidates,
    covered_passages,
)

from strategic_passage_extractor import (
    build_passage_index,
)

from strategic_evidence_governed_pipeline import (
    GovernedEvidencePipelineResult,
    evaluate_complete_strategic_evidence,
)


@dataclass(frozen=True)
class StrategicEvidenceAuthorisation:

    authorised: bool
    status: str
    coverage_percentage: float
    unresolved_passages: tuple
    pipeline: GovernedEvidencePipelineResult | None
    rationale: str


def authorise_reconciled_evidence(
    reconciliation,
    reviews,
    sources,
    confidence="LOW",
):

    if not isinstance(
        reconciliation,
        ReconciledEvidenceResult,
    ):
        raise ValueError("Invalid reconciliation result.")

    if confidence not in ("LOW", "MEDIUM", "HIGH"):
        raise ValueError("Invalid confidence.")

    sources = tuple(sources)

    index = build_passage_index(sources)

    if not index:
        raise ValueError("No registered source passages.")

    references = [
        (passage.source_id, passage.excerpt)
        for passage in index.values()
    ]

    if len(references) != len(set(references)):
        raise ValueError(
            "Ambiguous repeated source passages."
        )

    candidates = validate_candidates(
        reconciliation.candidates,
        index,
    )

    actual_coverage = covered_passages(
        candidates,
        index,
    )

    unresolved = tuple(
        passage
        for alias, passage in index.items()
        if alias not in actual_coverage
    )

    coverage_percentage = round(
        len(actual_coverage) / len(index) * 100,
        2,
    )

    if (
        reconciliation.registered_passage_count
        != len(index)
        or reconciliation.covered_passages
        != actual_coverage
        or reconciliation.unresolved_passages
        != unresolved
    ):

        return StrategicEvidenceAuthorisation(
            authorised=False,
            status="COVERAGE_VERIFICATION_FAILED",
            coverage_percentage=coverage_percentage,
            unresolved_passages=unresolved,
            pipeline=None,
            rationale=(
                "Reported reconciliation coverage does "
                "not match independently calculated coverage."
            ),
        )

    if unresolved:

        return StrategicEvidenceAuthorisation(
            authorised=False,
            status="INCOMPLETE_PASSAGE_COVERAGE",
            coverage_percentage=coverage_percentage,
            unresolved_passages=unresolved,
            pipeline=None,
            rationale=(
                "Strategic assessment withheld because "
                "registered source passages remain unresolved."
            ),
        )

    pipeline = evaluate_complete_strategic_evidence(
        candidates,
        reviews,
        sources,
        confidence=confidence,
    )

    return StrategicEvidenceAuthorisation(
        authorised=pipeline.authorised,
        status=pipeline.status,
        coverage_percentage=coverage_percentage,
        unresolved_passages=(),
        pipeline=pipeline,
        rationale=pipeline.rationale,
    )
