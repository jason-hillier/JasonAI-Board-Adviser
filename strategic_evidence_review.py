"""Independent semantic review contract for strategic evidence."""

from dataclasses import dataclass
from enum import Enum

from strategic_evidence_admissibility import (
    StrategicEvidenceCandidate,
    AdmissibilityStatus,
    evaluate_evidence_admissibility,
)


class EvidenceReviewDecision(str, Enum):
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    FURTHER_EVIDENCE_REQUIRED = "FURTHER_EVIDENCE_REQUIRED"


@dataclass(frozen=True)
class StrategicEvidenceReview:
    candidate: StrategicEvidenceCandidate
    reviewer_id: str
    decision: EvidenceReviewDecision
    relevance_confirmed: bool
    credibility_confirmed: bool
    direction_confirmed: bool
    rationale: str

    def __post_init__(self):
        if not isinstance(
            self.candidate, StrategicEvidenceCandidate
        ):
            raise ValueError("Invalid evidence candidate.")

        if (
            not isinstance(self.reviewer_id, str)
            or not self.reviewer_id.strip()
        ):
            raise ValueError("Reviewer identifier is required.")

        if not isinstance(
            self.decision, EvidenceReviewDecision
        ):
            raise ValueError("Invalid review decision.")

        for value in (
            self.relevance_confirmed,
            self.credibility_confirmed,
            self.direction_confirmed,
        ):
            if type(value) is not bool:
                raise ValueError(
                    "Review confirmations must be boolean."
                )

        if (
            not isinstance(self.rationale, str)
            or not self.rationale.strip()
        ):
            raise ValueError("Review rationale is required.")

        if self.decision == EvidenceReviewDecision.ACCEPTED:

            policy = evaluate_evidence_admissibility(
                self.candidate
            )

            if policy.status == AdmissibilityStatus.INADMISSIBLE:
                raise ValueError(
                    "Inadmissible evidence cannot be accepted."
                )

            if not all((
                self.relevance_confirmed,
                self.credibility_confirmed,
                self.direction_confirmed,
            )):
                raise ValueError(
                    "Accepted evidence requires all "
                    "semantic confirmations."
                )

    @property
    def accepted(self) -> bool:
        return self.decision == EvidenceReviewDecision.ACCEPTED
