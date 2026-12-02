"""Tests for strategic evidence admissibility policy."""

import pytest

from strategic_evidence_assessment import (
    STRATEGIC_DIMENSIONS,
    StrategicEvidenceReference,
)

from strategic_evidence_admissibility import (
    EvidenceCategory,
    EvidenceDirection,
    AdmissibilityStatus,
    StrategicEvidenceCandidate,
    evaluate_evidence_admissibility,
)


REFERENCE = StrategicEvidenceReference(
    source_id="SOURCE-001",
    excerpt="Strategic business evidence.",
)


def make_candidate(**overrides):
    values = {
        "dimension": "strategic_thesis_valid",
        "reference": REFERENCE,
        "category": EvidenceCategory.DOCUMENTED_FACT,
        "direction": EvidenceDirection.SUPPORTING,
        "materially_relevant": True,
        "rationale": "Evidence assessment.",
    }

    values.update(overrides)

    return StrategicEvidenceCandidate(**values)


EXPECTED_POLICY = {
    EvidenceCategory.DOCUMENTED_FACT:
        AdmissibilityStatus.ELIGIBLE,

    EvidenceCategory.INDEPENDENT_CORROBORATION:
        AdmissibilityStatus.ELIGIBLE,

    EvidenceCategory.ANALYTICAL_INFERENCE:
        AdmissibilityStatus.REVIEW_REQUIRED,

    EvidenceCategory.MANAGEMENT_ASSERTION:
        AdmissibilityStatus.INADMISSIBLE,

    EvidenceCategory.UNSUBSTANTIATED_ASSUMPTION:
        AdmissibilityStatus.INADMISSIBLE,
}


@pytest.mark.parametrize("category", list(EvidenceCategory))
@pytest.mark.parametrize("direction", list(EvidenceDirection))
@pytest.mark.parametrize("relevant", [True, False])
def test_complete_admissibility_matrix(
    category, direction, relevant
):
    candidate = make_candidate(
        category=category,
        direction=direction,
        materially_relevant=relevant,
    )

    result = evaluate_evidence_admissibility(candidate)

    if not relevant or direction == EvidenceDirection.NEUTRAL:
        expected = AdmissibilityStatus.INADMISSIBLE
    else:
        expected = EXPECTED_POLICY[category]

    assert result.status == expected
    assert result.rationale.strip()


@pytest.mark.parametrize("dimension", STRATEGIC_DIMENSIONS)
def test_all_strategic_dimensions_supported(dimension):
    candidate = make_candidate(dimension=dimension)

    result = evaluate_evidence_admissibility(candidate)

    assert result.status == AdmissibilityStatus.ELIGIBLE


@pytest.mark.parametrize(
    "overrides",
    [
        {"dimension": "invalid"},
        {"reference": "invalid"},
        {"category": "DOCUMENTED_FACT"},
        {"direction": "SUPPORTING"},
        {"materially_relevant": "True"},
        {"materially_relevant": 1},
        {"materially_relevant": None},
        {"rationale": ""},
        {"rationale": " "},
        {"rationale": None},
    ],
)
def test_invalid_candidate_rejected(overrides):
    with pytest.raises(ValueError):
        make_candidate(**overrides)


def test_invalid_candidate_object_rejected():
    with pytest.raises(ValueError):
        evaluate_evidence_admissibility("invalid")


def test_management_ambition_not_changeability_evidence():
    candidate = make_candidate(
        dimension="incumbent_changeable",
        reference=StrategicEvidenceReference(
            source_id="BOARD-PROPOSAL-001",
            excerpt=(
                "Management believes the investment "
                "will improve competitiveness."
            ),
        ),
        category=EvidenceCategory.MANAGEMENT_ASSERTION,
        direction=EvidenceDirection.SUPPORTING,
        materially_relevant=False,
    )

    result = evaluate_evidence_admissibility(candidate)

    assert result.status == AdmissibilityStatus.INADMISSIBLE


def test_missing_roi_not_negative_economic_evidence():
    candidate = make_candidate(
        dimension="transformation_economics_viable",
        reference=StrategicEvidenceReference(
            source_id="BOARD-PROPOSAL-001",
            excerpt="No ROI analysis has been completed.",
        ),
        category=EvidenceCategory.DOCUMENTED_FACT,
        direction=EvidenceDirection.NEUTRAL,
    )

    result = evaluate_evidence_admissibility(candidate)

    assert result.status == AdmissibilityStatus.INADMISSIBLE


def test_eligible_evidence_requires_independent_validation():
    result = evaluate_evidence_admissibility(
        make_candidate()
    )

    assert result.status == AdmissibilityStatus.ELIGIBLE
    assert "validation remains required" in result.rationale
