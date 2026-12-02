"""Evidence assessment contract for strategic intervention decisions."""

from dataclasses import dataclass, field
from enum import Enum


STRATEGIC_DIMENSIONS = (
    "strategic_thesis_valid",
    "business_model_valid",
    "operating_model_fit",
    "technology_data_fit",
    "organisational_boundaries_fit",
    "incumbent_changeable",
    "transformation_economics_viable",
    "time_to_value_acceptable",
)


class EvidenceState(str, Enum):
    SUPPORTED = "SUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    UNKNOWN = "UNKNOWN"
    CONFLICTED = "CONFLICTED"


@dataclass(frozen=True)
class StrategicEvidenceReference:
    source_id: str
    excerpt: str

    def __post_init__(self):
        if not self.source_id.strip():
            raise ValueError("Evidence source is required.")

        if not self.excerpt.strip():
            raise ValueError("Evidence excerpt is required.")


@dataclass(frozen=True)
class StrategicDimensionAssessment:
    dimension: str
    state: EvidenceState
    rationale: str
    supporting_evidence: tuple[
        StrategicEvidenceReference, ...
    ] = field(default_factory=tuple)
    contradicting_evidence: tuple[
        StrategicEvidenceReference, ...
    ] = field(default_factory=tuple)

    def __post_init__(self):
        if self.dimension not in STRATEGIC_DIMENSIONS:
            raise ValueError("Unknown strategic dimension.")

        if not isinstance(self.state, EvidenceState):
            raise ValueError("Invalid evidence state.")

        if not self.rationale.strip():
            raise ValueError("Assessment rationale is required.")

        if self.state == EvidenceState.SUPPORTED:
            if not self.supporting_evidence:
                raise ValueError("Supporting evidence is required.")

            if self.contradicting_evidence:
                raise ValueError("Conflicting evidence must be resolved.")

        if self.state == EvidenceState.CONTRADICTED:
            if not self.contradicting_evidence:
                raise ValueError("Contradicting evidence is required.")

            if self.supporting_evidence:
                raise ValueError("Conflicting evidence must be resolved.")

        if self.state == EvidenceState.CONFLICTED:
            if not (
                self.supporting_evidence
                and self.contradicting_evidence
            ):
                raise ValueError(
                    "Conflicted assessments require opposing evidence."
                )

    @property
    def resolved(self) -> bool:
        return self.state in (
            EvidenceState.SUPPORTED,
            EvidenceState.CONTRADICTED,
        )

    @property
    def boolean_value(self) -> bool | None:
        if self.state == EvidenceState.SUPPORTED:
            return True

        if self.state == EvidenceState.CONTRADICTED:
            return False

        return None


@dataclass(frozen=True)
class StrategicEvidenceSufficiencyResult:
    sufficient: bool
    resolved_dimensions: tuple[str, ...]
    missing_dimensions: tuple[str, ...]
    unknown_dimensions: tuple[str, ...]
    conflicted_dimensions: tuple[str, ...]
    rationale: str

    @property
    def coverage_percentage(self) -> float:
        return round(
            len(self.resolved_dimensions)
            / len(STRATEGIC_DIMENSIONS) * 100,
            2,
        )


def assess_strategic_evidence_sufficiency(
    assessments: tuple[StrategicDimensionAssessment, ...],
) -> StrategicEvidenceSufficiencyResult:
    """Determine whether strategic evidence is structurally sufficient."""

    indexed = {}

    for assessment in assessments:
        if not isinstance(
            assessment, StrategicDimensionAssessment
        ):
            raise ValueError("Invalid strategic assessment.")

        if assessment.dimension in indexed:
            raise ValueError(
                f"Duplicate strategic dimension: "
                f"{assessment.dimension}"
            )

        indexed[assessment.dimension] = assessment

    missing = tuple(
        dimension
        for dimension in STRATEGIC_DIMENSIONS
        if dimension not in indexed
    )

    resolved = tuple(
        dimension
        for dimension in STRATEGIC_DIMENSIONS
        if dimension in indexed
        and indexed[dimension].resolved
    )

    unknown = tuple(
        dimension
        for dimension in STRATEGIC_DIMENSIONS
        if dimension in indexed
        and indexed[dimension].state == EvidenceState.UNKNOWN
    )

    conflicted = tuple(
        dimension
        for dimension in STRATEGIC_DIMENSIONS
        if dimension in indexed
        and indexed[dimension].state == EvidenceState.CONFLICTED
    )

    sufficient = not (missing or unknown or conflicted)

    if sufficient:
        rationale = (
            "All strategic dimensions are resolved. "
            "Structural evidence sufficiency achieved."
        )
    else:
        rationale = (
            "Strategic evidence is insufficient for definitive "
            "intervention classification. "
            f"Missing: {len(missing)}; "
            f"Unknown: {len(unknown)}; "
            f"Conflicted: {len(conflicted)}."
        )

    return StrategicEvidenceSufficiencyResult(
        sufficient=sufficient,
        resolved_dimensions=resolved,
        missing_dimensions=missing,
        unknown_dimensions=unknown,
        conflicted_dimensions=conflicted,
        rationale=rationale,
    )


def build_governed_intervention_assessment(
    assessments: tuple[StrategicDimensionAssessment, ...],
    confidence: str,
):
    """Convert resolved strategic evidence into an intervention assessment."""

    from strategic_intervention import (
        StrategicInterventionAssessment,
    )

    sufficiency = assess_strategic_evidence_sufficiency(
        assessments
    )

    if not sufficiency.sufficient:
        raise ValueError(sufficiency.rationale)

    if confidence not in ("LOW", "MEDIUM", "HIGH"):
        raise ValueError("Invalid assessment confidence.")

    values = {
        assessment.dimension: assessment.boolean_value
        for assessment in assessments
    }

    if any(type(value) is not bool for value in values.values()):
        raise ValueError("Unresolved strategic assessment.")

    return StrategicInterventionAssessment(
        **values,
        confidence=confidence,
    )


@dataclass(frozen=True)
class StrategicSourceDocument:
    source_id: str
    content: str

    def __post_init__(self):
        if not isinstance(self.source_id, str) or not self.source_id.strip():
            raise ValueError("Source identifier is required.")

        if not isinstance(self.content, str) or not self.content.strip():
            raise ValueError("Source content is required.")


@dataclass(frozen=True)
class StrategicEvidenceVerificationResult:
    verified: bool
    verified_references: int
    failures: tuple[str, ...]


def verify_strategic_evidence_sources(
    assessments: tuple[StrategicDimensionAssessment, ...],
    sources: tuple[StrategicSourceDocument, ...],
) -> StrategicEvidenceVerificationResult:
    """Verify evidence excerpts against supplied source documents."""

    indexed_sources = {}

    for source in sources:
        if not isinstance(source, StrategicSourceDocument):
            raise ValueError("Invalid strategic source document.")

        if source.source_id in indexed_sources:
            raise ValueError(
                f"Duplicate source identifier: {source.source_id}"
            )

        indexed_sources[source.source_id] = source.content

    failures = []
    verified_references = 0

    for assessment in assessments:
        if not isinstance(
            assessment, StrategicDimensionAssessment
        ):
            raise ValueError("Invalid strategic assessment.")

        references = (
            tuple(assessment.supporting_evidence)
            + tuple(assessment.contradicting_evidence)
        )

        for reference in references:
            if not isinstance(reference, StrategicEvidenceReference):
                failures.append(
                    f"{assessment.dimension}: invalid evidence reference."
                )
                continue

            if reference.source_id not in indexed_sources:
                failures.append(
                    f"{assessment.dimension}: unknown source "
                    f"{reference.source_id}."
                )
                continue

            source_content = indexed_sources[reference.source_id]

            if reference.excerpt not in source_content:
                failures.append(
                    f"{assessment.dimension}: excerpt not found "
                    f"in source {reference.source_id}."
                )
                continue

            verified_references += 1

    return StrategicEvidenceVerificationResult(
        verified=not failures,
        verified_references=verified_references,
        failures=tuple(failures),
    )


from strategic_intervention import (
    StrategicInterventionResult,
    assess_strategic_intervention,
)


@dataclass(frozen=True)
class GovernedStrategicAssessmentResult:
    authorised: bool
    status: str
    verification: StrategicEvidenceVerificationResult
    sufficiency: StrategicEvidenceSufficiencyResult
    intervention: StrategicInterventionResult | None
    rationale: str


def evaluate_governed_strategic_assessment(
    assessments: tuple[StrategicDimensionAssessment, ...],
    sources: tuple[StrategicSourceDocument, ...],
    confidence: str,
) -> GovernedStrategicAssessmentResult:
    """Evaluate strategic evidence before permitting classification."""

    if confidence not in ("LOW", "MEDIUM", "HIGH"):
        raise ValueError("Invalid assessment confidence.")

    assessments = tuple(assessments)
    sources = tuple(sources)

    verification = verify_strategic_evidence_sources(
        assessments,
        sources,
    )

    sufficiency = assess_strategic_evidence_sufficiency(
        assessments
    )

    if not verification.verified:
        return GovernedStrategicAssessmentResult(
            authorised=False,
            status="EVIDENCE_VERIFICATION_FAILED",
            verification=verification,
            sufficiency=sufficiency,
            intervention=None,
            rationale=(
                "Strategic intervention classification blocked. "
                "One or more evidence references failed "
                "source verification."
            ),
        )

    if not sufficiency.sufficient:
        return GovernedStrategicAssessmentResult(
            authorised=False,
            status="INSUFFICIENT_EVIDENCE",
            verification=verification,
            sufficiency=sufficiency,
            intervention=None,
            rationale=sufficiency.rationale,
        )

    governed_assessment = (
        build_governed_intervention_assessment(
            assessments,
            confidence=confidence,
        )
    )

    intervention = assess_strategic_intervention(
        governed_assessment
    )

    return GovernedStrategicAssessmentResult(
        authorised=True,
        status="ASSESSMENT_COMPLETED",
        verification=verification,
        sufficiency=sufficiency,
        intervention=intervention,
        rationale=(
            "Source verification and structural sufficiency "
            "controls passed. Strategic intervention "
            "classification completed."
        ),
    )
