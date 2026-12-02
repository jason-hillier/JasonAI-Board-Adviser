"""Tests for the strategic evidence assessment contract."""

import pytest

from strategic_evidence_assessment import (
    STRATEGIC_DIMENSIONS,
    EvidenceState,
    StrategicEvidenceReference,
    StrategicDimensionAssessment,
)


SUPPORT = StrategicEvidenceReference(
    source_id="STRATEGY-001",
    excerpt="Independent market analysis validates the strategy.",
)

CONTRADICTION = StrategicEvidenceReference(
    source_id="REVIEW-001",
    excerpt="Market demand assumptions are no longer valid.",
)


def make_assessment(
    state,
    supporting=(),
    contradicting=(),
    dimension="strategic_thesis_valid",
    rationale="Strategic evidence assessment.",
):
    return StrategicDimensionAssessment(
        dimension=dimension,
        state=state,
        rationale=rationale,
        supporting_evidence=supporting,
        contradicting_evidence=contradicting,
    )


def test_eight_unique_strategic_dimensions():
    assert len(STRATEGIC_DIMENSIONS) == 8
    assert len(set(STRATEGIC_DIMENSIONS)) == 8


@pytest.mark.parametrize("dimension", STRATEGIC_DIMENSIONS)
def test_all_strategic_dimensions_supported(dimension):
    result = make_assessment(
        EvidenceState.SUPPORTED,
        supporting=(SUPPORT,),
        dimension=dimension,
    )
    assert result.resolved
    assert result.boolean_value is True


def test_contradicted_assessment():
    result = make_assessment(
        EvidenceState.CONTRADICTED,
        contradicting=(CONTRADICTION,),
    )
    assert result.resolved
    assert result.boolean_value is False


def test_unknown_is_not_false():
    result = make_assessment(EvidenceState.UNKNOWN)
    assert not result.resolved
    assert result.boolean_value is None


def test_conflicted_is_not_resolved():
    result = make_assessment(
        EvidenceState.CONFLICTED,
        supporting=(SUPPORT,),
        contradicting=(CONTRADICTION,),
    )
    assert not result.resolved
    assert result.boolean_value is None


@pytest.mark.parametrize(
    "state",
    [
        EvidenceState.SUPPORTED,
        EvidenceState.CONTRADICTED,
        EvidenceState.CONFLICTED,
    ],
)
def test_definitive_or_conflicted_state_requires_evidence(state):
    with pytest.raises(ValueError):
        make_assessment(state)


@pytest.mark.parametrize(
    "state",
    [
        EvidenceState.SUPPORTED,
        EvidenceState.CONTRADICTED,
    ],
)
def test_opposing_evidence_prevents_definitive_conclusion(state):
    with pytest.raises(ValueError):
        make_assessment(
            state,
            supporting=(SUPPORT,),
            contradicting=(CONTRADICTION,),
        )


@pytest.mark.parametrize(
    "supporting,contradicting",
    [
        ((SUPPORT,), ()),
        ((), (CONTRADICTION,)),
    ],
)
def test_conflicted_requires_both_evidence_directions(
    supporting, contradicting
):
    with pytest.raises(ValueError):
        make_assessment(
            EvidenceState.CONFLICTED,
            supporting=supporting,
            contradicting=contradicting,
        )


def test_invalid_dimension_rejected():
    with pytest.raises(ValueError):
        make_assessment(
            EvidenceState.UNKNOWN,
            dimension="invalid_dimension",
        )


def test_invalid_state_rejected():
    with pytest.raises(ValueError):
        make_assessment("SUPPORTED")


def test_empty_rationale_rejected():
    with pytest.raises(ValueError):
        make_assessment(
            EvidenceState.UNKNOWN,
            rationale=" ",
        )


@pytest.mark.parametrize(
    "source_id,excerpt",
    [
        ("", "Valid excerpt"),
        ("SOURCE-001", ""),
        (" ", "Valid excerpt"),
        ("SOURCE-001", " "),
    ],
)
def test_invalid_evidence_reference_rejected(source_id, excerpt):
    with pytest.raises(ValueError):
        StrategicEvidenceReference(
            source_id=source_id,
            excerpt=excerpt,
        )


from strategic_evidence_assessment import (
    assess_strategic_evidence_sufficiency,
)


def complete_assessment():
    return tuple(
        make_assessment(
            EvidenceState.SUPPORTED,
            supporting=(SUPPORT,),
            dimension=dimension,
        )
        for dimension in STRATEGIC_DIMENSIONS
    )


def test_complete_assessment_passes_gate():
    result = assess_strategic_evidence_sufficiency(
        complete_assessment()
    )

    assert result.sufficient is True
    assert result.coverage_percentage == 100.0
    assert len(result.resolved_dimensions) == 8
    assert result.missing_dimensions == ()
    assert result.unknown_dimensions == ()
    assert result.conflicted_dimensions == ()


def test_empty_assessment_blocks_gate():
    result = assess_strategic_evidence_sufficiency(())

    assert result.sufficient is False
    assert result.coverage_percentage == 0.0
    assert result.missing_dimensions == STRATEGIC_DIMENSIONS


@pytest.mark.parametrize("dimension", STRATEGIC_DIMENSIONS)
def test_missing_dimension_blocks_gate(dimension):
    assessments = tuple(
        item for item in complete_assessment()
        if item.dimension != dimension
    )

    result = assess_strategic_evidence_sufficiency(assessments)

    assert result.sufficient is False
    assert result.missing_dimensions == (dimension,)
    assert result.coverage_percentage == 87.5


@pytest.mark.parametrize("dimension", STRATEGIC_DIMENSIONS)
def test_unknown_dimension_blocks_gate(dimension):
    assessments = tuple(
        make_assessment(
            EvidenceState.UNKNOWN,
            dimension=dimension,
        )
        if item.dimension == dimension else item
        for item in complete_assessment()
    )

    result = assess_strategic_evidence_sufficiency(assessments)

    assert result.sufficient is False
    assert result.unknown_dimensions == (dimension,)
    assert result.coverage_percentage == 87.5


@pytest.mark.parametrize("dimension", STRATEGIC_DIMENSIONS)
def test_conflicted_dimension_blocks_gate(dimension):
    assessments = tuple(
        make_assessment(
            EvidenceState.CONFLICTED,
            supporting=(SUPPORT,),
            contradicting=(CONTRADICTION,),
            dimension=dimension,
        )
        if item.dimension == dimension else item
        for item in complete_assessment()
    )

    result = assess_strategic_evidence_sufficiency(assessments)

    assert result.sufficient is False
    assert result.conflicted_dimensions == (dimension,)
    assert result.coverage_percentage == 87.5


def test_contradicted_dimension_is_resolved():
    assessments = tuple(
        make_assessment(
            EvidenceState.CONTRADICTED,
            contradicting=(CONTRADICTION,),
            dimension=item.dimension,
        )
        for item in complete_assessment()
    )

    result = assess_strategic_evidence_sufficiency(assessments)

    assert result.sufficient is True
    assert result.coverage_percentage == 100.0


def test_duplicate_dimension_rejected():
    assessments = complete_assessment()

    with pytest.raises(ValueError, match="Duplicate"):
        assess_strategic_evidence_sufficiency(
            assessments + (assessments[0],)
        )


def test_invalid_assessment_rejected():
    with pytest.raises(ValueError, match="Invalid"):
        assess_strategic_evidence_sufficiency(
            ("invalid",)
        )


def test_multiple_evidence_gaps():
    assessments = list(complete_assessment())

    missing = assessments.pop(0).dimension

    unknown = assessments[0].dimension
    assessments[0] = make_assessment(
        EvidenceState.UNKNOWN,
        dimension=unknown,
    )

    conflicted = assessments[1].dimension
    assessments[1] = make_assessment(
        EvidenceState.CONFLICTED,
        supporting=(SUPPORT,),
        contradicting=(CONTRADICTION,),
        dimension=conflicted,
    )

    result = assess_strategic_evidence_sufficiency(
        tuple(assessments)
    )

    assert result.sufficient is False
    assert result.coverage_percentage == 62.5
    assert result.missing_dimensions == (missing,)
    assert result.unknown_dimensions == (unknown,)
    assert result.conflicted_dimensions == (conflicted,)


from strategic_evidence_assessment import (
    build_governed_intervention_assessment,
)

from strategic_intervention import (
    StrategicInterventionAssessment,
    assess_strategic_intervention,
)


def test_governed_bridge_creates_intervention_assessment():
    result = build_governed_intervention_assessment(
        complete_assessment(),
        confidence="HIGH",
    )

    assert isinstance(result, StrategicInterventionAssessment)
    assert result.confidence == "HIGH"

    for dimension in STRATEGIC_DIMENSIONS:
        assert getattr(result, dimension) is True


def test_governed_bridge_supports_modernisation():
    assessments = tuple(
        make_assessment(
            EvidenceState.CONTRADICTED,
            contradicting=(CONTRADICTION,),
            dimension=item.dimension,
        )
        if item.dimension == "technology_data_fit"
        else item
        for item in complete_assessment()
    )

    governed = build_governed_intervention_assessment(
        assessments,
        confidence="HIGH",
    )

    assert governed.technology_data_fit is False

    result = assess_strategic_intervention(governed)

    assert result.primary_intervention == "MODERNISE"


def test_governed_bridge_blocks_missing_evidence():
    with pytest.raises(ValueError, match="insufficient"):
        build_governed_intervention_assessment(
            complete_assessment()[:-1],
            confidence="HIGH",
        )


@pytest.mark.parametrize(
    "state",
    [EvidenceState.UNKNOWN, EvidenceState.CONFLICTED],
)
def test_governed_bridge_blocks_unresolved_evidence(state):
    assessments = list(complete_assessment())

    assessments[0] = make_assessment(
        state,
        supporting=(SUPPORT,)
        if state == EvidenceState.CONFLICTED else (),
        contradicting=(CONTRADICTION,)
        if state == EvidenceState.CONFLICTED else (),
    )

    with pytest.raises(ValueError, match="insufficient"):
        build_governed_intervention_assessment(
            tuple(assessments),
            confidence="HIGH",
        )


@pytest.mark.parametrize(
    "confidence",
    ["", "CERTAIN", "UNVERIFIED", None],
)
def test_governed_bridge_rejects_invalid_confidence(confidence):
    with pytest.raises(ValueError, match="confidence"):
        build_governed_intervention_assessment(
            complete_assessment(),
            confidence=confidence,
        )


from strategic_evidence_assessment import (
    StrategicSourceDocument,
    verify_strategic_evidence_sources,
)


SOURCE = StrategicSourceDocument(
    source_id=SUPPORT.source_id,
    content=f"Executive summary. {SUPPORT.excerpt} Conclusion.",
)

REVIEW_SOURCE = StrategicSourceDocument(
    source_id=CONTRADICTION.source_id,
    content=CONTRADICTION.excerpt,
)


def test_genuine_evidence_verified():
    result = verify_strategic_evidence_sources(
        complete_assessment(),
        (SOURCE,),
    )

    assert result.verified is True
    assert result.verified_references == 8
    assert result.failures == ()


def test_fabricated_excerpt_rejected():
    fabricated = StrategicEvidenceReference(
        source_id=SOURCE.source_id,
        excerpt="Fabricated strategic conclusion.",
    )

    assessment = make_assessment(
        EvidenceState.SUPPORTED,
        supporting=(fabricated,),
    )

    result = verify_strategic_evidence_sources(
        (assessment,),
        (SOURCE,),
    )

    assert result.verified is False
    assert result.verified_references == 0
    assert "excerpt not found" in result.failures[0]


def test_unknown_source_rejected():
    result = verify_strategic_evidence_sources(
        complete_assessment(),
        (),
    )

    assert result.verified is False
    assert result.verified_references == 0
    assert len(result.failures) == 8
    assert "unknown source" in result.failures[0]


def test_duplicate_source_rejected():
    with pytest.raises(ValueError, match="Duplicate"):
        verify_strategic_evidence_sources(
            complete_assessment(),
            (SOURCE, SOURCE),
        )


def test_invalid_source_rejected():
    with pytest.raises(ValueError, match="Invalid"):
        verify_strategic_evidence_sources(
            complete_assessment(),
            ("invalid",),
        )


def test_contradicting_evidence_verified():
    assessment = make_assessment(
        EvidenceState.CONTRADICTED,
        contradicting=(CONTRADICTION,),
    )

    result = verify_strategic_evidence_sources(
        (assessment,),
        (REVIEW_SOURCE,),
    )

    assert result.verified is True
    assert result.verified_references == 1


def test_conflicting_evidence_can_be_genuine():
    assessment = make_assessment(
        EvidenceState.CONFLICTED,
        supporting=(SUPPORT,),
        contradicting=(CONTRADICTION,),
    )

    result = verify_strategic_evidence_sources(
        (assessment,),
        (SOURCE, REVIEW_SOURCE),
    )

    assert result.verified is True
    assert result.verified_references == 2

    sufficiency = assess_strategic_evidence_sufficiency(
        (assessment,)
    )

    assert sufficiency.sufficient is False


def test_partially_valid_evidence_fails_verification():
    fabricated = StrategicEvidenceReference(
        source_id=SOURCE.source_id,
        excerpt="Unsupported financial forecast.",
    )

    assessment = make_assessment(
        EvidenceState.SUPPORTED,
        supporting=(SUPPORT, fabricated),
    )

    result = verify_strategic_evidence_sources(
        (assessment,),
        (SOURCE,),
    )

    assert result.verified is False
    assert result.verified_references == 1
    assert len(result.failures) == 1


def test_invalid_reference_rejected():
    assessment = make_assessment(
        EvidenceState.SUPPORTED,
        supporting=("invalid reference",),
    )

    result = verify_strategic_evidence_sources(
        (assessment,),
        (SOURCE,),
    )

    assert result.verified is False
    assert "invalid evidence reference" in result.failures[0]


@pytest.mark.parametrize(
    "source_id,content",
    [
        ("", "Valid content"),
        ("SOURCE-001", ""),
        (" ", "Valid content"),
        ("SOURCE-001", " "),
        (None, "Valid content"),
        ("SOURCE-001", None),
    ],
)
def test_invalid_source_document_rejected(source_id, content):
    with pytest.raises(ValueError):
        StrategicSourceDocument(
            source_id=source_id,
            content=content,
        )


def test_empty_verification_does_not_establish_sufficiency():
    verification = verify_strategic_evidence_sources((), ())
    sufficiency = assess_strategic_evidence_sufficiency(())

    assert verification.verified is True
    assert verification.verified_references == 0
    assert sufficiency.sufficient is False


from unittest.mock import patch

from strategic_evidence_assessment import (
    evaluate_governed_strategic_assessment,
)


def test_governed_pipeline_completes():
    result = evaluate_governed_strategic_assessment(
        complete_assessment(),
        (SOURCE,),
        confidence="HIGH",
    )

    assert result.authorised is True
    assert result.status == "ASSESSMENT_COMPLETED"
    assert result.verification.verified is True
    assert result.sufficiency.sufficient is True
    assert result.intervention is not None


def test_governed_pipeline_classifies_modernisation():
    assessments = tuple(
        make_assessment(
            EvidenceState.CONTRADICTED,
            contradicting=(CONTRADICTION,),
            dimension=item.dimension,
        )
        if item.dimension == "technology_data_fit"
        else item
        for item in complete_assessment()
    )

    result = evaluate_governed_strategic_assessment(
        assessments,
        (SOURCE, REVIEW_SOURCE),
        confidence="HIGH",
    )

    assert result.authorised is True
    assert result.intervention.primary_intervention == "MODERNISE"


def test_pipeline_blocks_unverified_sources():
    with patch(
        "strategic_evidence_assessment.assess_strategic_intervention"
    ) as engine:
        result = evaluate_governed_strategic_assessment(
            complete_assessment(),
            (),
            confidence="HIGH",
        )

        assert result.authorised is False
        assert result.status == "EVIDENCE_VERIFICATION_FAILED"
        assert result.intervention is None
        engine.assert_not_called()


def test_pipeline_blocks_missing_dimensions():
    with patch(
        "strategic_evidence_assessment.assess_strategic_intervention"
    ) as engine:
        result = evaluate_governed_strategic_assessment(
            complete_assessment()[:-1],
            (SOURCE,),
            confidence="HIGH",
        )

        assert result.authorised is False
        assert result.status == "INSUFFICIENT_EVIDENCE"
        assert result.intervention is None
        engine.assert_not_called()


@pytest.mark.parametrize(
    "state",
    [EvidenceState.UNKNOWN, EvidenceState.CONFLICTED],
)
def test_pipeline_blocks_unresolved_dimensions(state):
    assessments = list(complete_assessment())

    assessments[0] = make_assessment(
        state,
        supporting=(SUPPORT,)
        if state == EvidenceState.CONFLICTED else (),
        contradicting=(CONTRADICTION,)
        if state == EvidenceState.CONFLICTED else (),
    )

    with patch(
        "strategic_evidence_assessment.assess_strategic_intervention"
    ) as engine:
        result = evaluate_governed_strategic_assessment(
            tuple(assessments),
            (SOURCE, REVIEW_SOURCE),
            confidence="HIGH",
        )

        assert result.authorised is False
        assert result.status == "INSUFFICIENT_EVIDENCE"
        assert result.intervention is None
        engine.assert_not_called()


def test_pipeline_prioritises_verification_failure():
    with patch(
        "strategic_evidence_assessment.assess_strategic_intervention"
    ) as engine:
        result = evaluate_governed_strategic_assessment(
            complete_assessment()[:-1],
            (),
            confidence="HIGH",
        )

        assert result.status == "EVIDENCE_VERIFICATION_FAILED"
        assert result.authorised is False
        assert result.intervention is None
        engine.assert_not_called()


def test_pipeline_blocks_empty_assessment():
    with patch(
        "strategic_evidence_assessment.assess_strategic_intervention"
    ) as engine:
        result = evaluate_governed_strategic_assessment(
            (),
            (),
            confidence="HIGH",
        )

        assert result.authorised is False
        assert result.status == "INSUFFICIENT_EVIDENCE"
        assert result.intervention is None
        engine.assert_not_called()


def test_pipeline_rejects_invalid_confidence():
    with patch(
        "strategic_evidence_assessment.assess_strategic_intervention"
    ) as engine:
        with pytest.raises(ValueError, match="confidence"):
            evaluate_governed_strategic_assessment(
                complete_assessment(),
                (SOURCE,),
                confidence="CERTAIN",
            )

        engine.assert_not_called()


def test_pipeline_invokes_engine_once():
    with patch(
        "strategic_evidence_assessment.assess_strategic_intervention",
        wraps=assess_strategic_intervention,
    ) as engine:
        result = evaluate_governed_strategic_assessment(
            complete_assessment(),
            (SOURCE,),
            confidence="HIGH",
        )

        assert result.authorised is True
        engine.assert_called_once()
