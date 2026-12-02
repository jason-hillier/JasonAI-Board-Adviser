"""Deterministic classification of evaluated strategic evidence."""

from strategic_evidence_assessment import (
    EvidenceState,
    StrategicEvidenceReference,
    StrategicDimensionAssessment,
)


def derive_evidence_state(
    supporting_evidence: tuple[StrategicEvidenceReference, ...],
    contradicting_evidence: tuple[StrategicEvidenceReference, ...],
) -> EvidenceState:
    """Derive an evidence state from evaluated references."""

    supporting = tuple(supporting_evidence)
    contradicting = tuple(contradicting_evidence)

    for reference in supporting + contradicting:
        if not isinstance(
            reference, StrategicEvidenceReference
        ):
            raise ValueError("Invalid evidence reference.")

    if len(set(supporting)) != len(supporting):
        raise ValueError("Duplicate supporting evidence.")

    if len(set(contradicting)) != len(contradicting):
        raise ValueError("Duplicate contradicting evidence.")

    if set(supporting).intersection(contradicting):
        raise ValueError(
            "Identical evidence cannot support both directions."
        )

    if supporting and contradicting:
        return EvidenceState.CONFLICTED

    if supporting:
        return EvidenceState.SUPPORTED

    if contradicting:
        return EvidenceState.CONTRADICTED

    return EvidenceState.UNKNOWN


def classify_evaluated_evidence(
    dimension: str,
    rationale: str,
    supporting_evidence: tuple[StrategicEvidenceReference, ...] = (),
    contradicting_evidence: tuple[StrategicEvidenceReference, ...] = (),
) -> StrategicDimensionAssessment:
    """Construct an assessment without a model-supplied state."""

    supporting = tuple(supporting_evidence)
    contradicting = tuple(contradicting_evidence)

    state = derive_evidence_state(
        supporting,
        contradicting,
    )

    return StrategicDimensionAssessment(
        dimension=dimension,
        state=state,
        rationale=rationale,
        supporting_evidence=supporting,
        contradicting_evidence=contradicting,
    )
