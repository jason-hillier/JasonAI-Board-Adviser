"""Coverage-gated strategic authorisation tests."""

from dataclasses import replace

import pytest

from strategic_evidence_assessment import (
    StrategicSourceDocument,
)

from strategic_evidence_reconciliation import (
    reconcile_strategic_evidence,
)

from strategic_evidence_authorisation import (
    authorise_reconciled_evidence,
)

from test_strategic_evidence_reconciliation import (
    SOURCES,
    FIRST,
    SECOND,
    THIRD,
    MockExtractor,
)

from test_strategic_intervention_benchmark import (
    build_scenario,
)


def complete_reconciliation():

    return reconcile_strategic_evidence(
        SOURCES,
        extractor=MockExtractor(
            (FIRST, SECOND, THIRD),
        ),
    )


def incomplete_reconciliation():

    return reconcile_strategic_evidence(
        SOURCES,
        extractor=MockExtractor(
            (FIRST, THIRD),
            (),
        ),
    )


def test_incomplete_coverage_blocks_authorisation():

    result = authorise_reconciled_evidence(
        incomplete_reconciliation(),
        (),
        SOURCES,
    )

    assert not result.authorised
    assert result.status == "INCOMPLETE_PASSAGE_COVERAGE"
    assert result.pipeline is None
    assert result.coverage_percentage == 66.67


def test_complete_coverage_requires_reviews():

    result = authorise_reconciled_evidence(
        complete_reconciliation(),
        (),
        SOURCES,
    )

    assert not result.authorised
    assert result.status == "INCOMPLETE_EVIDENCE_REVIEW"
    assert result.coverage_percentage == 100.0


def test_fabricated_coverage_rejected():

    reconciliation = replace(
        incomplete_reconciliation(),
        covered_passages=(
            "P0001",
            "P0002",
            "P0003",
        ),
        unresolved_passages=(),
    )

    result = authorise_reconciled_evidence(
        reconciliation,
        (),
        SOURCES,
    )

    assert not result.authorised
    assert result.status == "COVERAGE_VERIFICATION_FAILED"
    assert result.coverage_percentage == 66.67


def test_incorrect_passage_count_rejected():

    reconciliation = replace(
        complete_reconciliation(),
        registered_passage_count=2,
    )

    result = authorise_reconciled_evidence(
        reconciliation,
        (),
        SOURCES,
    )

    assert not result.authorised
    assert result.status == "COVERAGE_VERIFICATION_FAILED"


def test_removed_candidate_detected():

    reconciliation = replace(
        complete_reconciliation(),
        candidates=(FIRST, THIRD),
    )

    result = authorise_reconciled_evidence(
        reconciliation,
        (),
        SOURCES,
    )

    assert not result.authorised
    assert result.status == "COVERAGE_VERIFICATION_FAILED"


def test_changed_source_passage_rejected():

    changed = (
        StrategicSourceDocument(
            source_id="A",
            content=(
                "Market demand is weak. "
                "Management is confident."
            ),
        ),
        SOURCES[1],
    )

    with pytest.raises(ValueError, match="unregistered"):

        authorise_reconciled_evidence(
            complete_reconciliation(),
            (),
            changed,
        )


def test_invalid_reconciliation_rejected():

    with pytest.raises(ValueError, match="reconciliation"):

        authorise_reconciled_evidence(
            None,
            (),
            SOURCES,
        )


def test_invalid_confidence_rejected():

    with pytest.raises(ValueError, match="confidence"):

        authorise_reconciled_evidence(
            complete_reconciliation(),
            (),
            SOURCES,
            confidence="INVALID",
        )


def test_complete_governed_assessment():

    candidates, reviews, sources = build_scenario(())

    reconciliation = reconcile_strategic_evidence(
        sources,
        extractor=MockExtractor(candidates),
    )

    assert reconciliation.complete

    result = authorise_reconciled_evidence(
        reconciliation,
        reviews,
        sources,
        confidence="MEDIUM",
    )

    assert result.authorised
    assert result.status == "ASSESSMENT_COMPLETED"
    assert result.coverage_percentage == 100.0
    assert result.pipeline is not None

    assert (
        result.pipeline.assessment.intervention
        .primary_intervention == "OPTIMISE"
    )


def test_resolved_dimensions_cannot_bypass_coverage():

    candidates, reviews, sources = build_scenario(())

    additional = StrategicSourceDocument(
        source_id="ADDITIONAL-001",
        content="Management expects superior returns.",
    )

    sources = tuple(sources) + (additional,)

    reconciliation = reconcile_strategic_evidence(
        sources,
        extractor=MockExtractor(
            candidates,
            (),
        ),
    )

    result = authorise_reconciled_evidence(
        reconciliation,
        reviews,
        sources,
    )

    assert not result.authorised
    assert result.status == "INCOMPLETE_PASSAGE_COVERAGE"
    assert result.pipeline is None
