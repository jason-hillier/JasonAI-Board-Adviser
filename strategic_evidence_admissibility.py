"""Strategic evidence admissibility policy."""

from dataclasses import dataclass
from enum import Enum

from strategic_evidence_assessment import (
    STRATEGIC_DIMENSIONS,
    StrategicEvidenceReference,
)


class EvidenceCategory(str, Enum):
    DOCUMENTED_FACT = "DOCUMENTED_FACT"
    INDEPENDENT_CORROBORATION = "INDEPENDENT_CORROBORATION"
    ANALYTICAL_INFERENCE = "ANALYTICAL_INFERENCE"
    MANAGEMENT_ASSERTION = "MANAGEMENT_ASSERTION"
    UNSUBSTANTIATED_ASSUMPTION = "UNSUBSTANTIATED_ASSUMPTION"


class EvidenceDirection(str, Enum):
    SUPPORTING = "SUPPORTING"
    CONTRADICTING = "CONTRADICTING"
    NEUTRAL = "NEUTRAL"


class AdmissibilityStatus(str, Enum):
    ELIGIBLE = "ELIGIBLE"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    INADMISSIBLE = "INADMISSIBLE"


@dataclass(frozen=True)
class StrategicEvidenceCandidate:
    dimension: str
    reference: StrategicEvidenceReference
    category: EvidenceCategory
    direction: EvidenceDirection
    materially_relevant: bool
    rationale: str

    def __post_init__(self):
        if self.dimension not in STRATEGIC_DIMENSIONS:
            raise ValueError("Unknown strategic dimension.")

        if not isinstance(
            self.reference, StrategicEvidenceReference
        ):
            raise ValueError("Invalid evidence reference.")

        if not isinstance(self.category, EvidenceCategory):
            raise ValueError("Invalid evidence category.")

        if not isinstance(self.direction, EvidenceDirection):
            raise ValueError("Invalid evidence direction.")

        if type(self.materially_relevant) is not bool:
            raise ValueError("Invalid relevance assessment.")

        if (
            not isinstance(self.rationale, str)
            or not self.rationale.strip()
        ):
            raise ValueError("Evidence rationale is required.")


@dataclass(frozen=True)
class EvidenceAdmissibilityResult:
    status: AdmissibilityStatus
    rationale: str


def evaluate_evidence_admissibility(
    candidate: StrategicEvidenceCandidate,
) -> EvidenceAdmissibilityResult:
    """Apply policy to candidate evidence metadata."""

    if not isinstance(candidate, StrategicEvidenceCandidate):
        raise ValueError("Invalid strategic evidence candidate.")

    if not candidate.materially_relevant:
        return EvidenceAdmissibilityResult(
            status=AdmissibilityStatus.INADMISSIBLE,
            rationale="Evidence is not materially relevant.",
        )

    if candidate.direction == EvidenceDirection.NEUTRAL:
        return EvidenceAdmissibilityResult(
            status=AdmissibilityStatus.INADMISSIBLE,
            rationale="Evidence establishes neither direction.",
        )

    if candidate.category in (
        EvidenceCategory.MANAGEMENT_ASSERTION,
        EvidenceCategory.UNSUBSTANTIATED_ASSUMPTION,
    ):
        return EvidenceAdmissibilityResult(
            status=AdmissibilityStatus.INADMISSIBLE,
            rationale=(
                "Unsubstantiated assertions or assumptions "
                "cannot independently establish a proposition."
            ),
        )

    if candidate.category == EvidenceCategory.ANALYTICAL_INFERENCE:
        return EvidenceAdmissibilityResult(
            status=AdmissibilityStatus.REVIEW_REQUIRED,
            rationale="Analytical inference requires review.",
        )

    return EvidenceAdmissibilityResult(
        status=AdmissibilityStatus.ELIGIBLE,
        rationale=(
            "Candidate meets preliminary admissibility policy. "
            "Independent evidential validation remains required."
        ),
    )
