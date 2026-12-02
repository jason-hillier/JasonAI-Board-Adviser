"""End-to-end governed strategic Board decision tests."""

from dataclasses import replace

import pytest

from strategic_board_decision import (
    evaluate_strategic_board_decision,
)

from strategic_evidence_reconciliation import (
    reconcile_strategic_evidence,
)

from strategic_delivery_options import (
    DeliveryArchitecture,
    StrategicDeliveryOption,
)

from strategic_delivery_economics import (
    StrategicInvestmentCase,
)

from test_strategic_evidence_reconciliation import (
    MockExtractor,
)

from test_strategic_intervention_benchmark import (
    build_scenario,
)


TRANSFORM = DeliveryArchitecture.TRANSFORM
HYBRID = DeliveryArchitecture.HYBRID
REFOUND = DeliveryArchitecture.REFOUND


REFOUND_DIMENSIONS = (
    "operating_model_fit",
    "technology_data_fit",
    "incumbent_changeable",
    "transformation_economics_viable",
    "time_to_value_acceptable",
)


def option(architecture, **changes):

    values = {
        "architecture": architecture,
        "strategic_alignment": True,
        "economic_viability": True,
        "execution_feasibility": True,
        "time_to_value": True,
        "risk_acceptability": True,
        "business_continuity": True,
    }

    values.update(changes)

    return StrategicDeliveryOption(**values)


def investment(architecture, annual_cash_flow):

    return StrategicInvestmentCase(
        architecture=architecture,
        initial_investment=10_000_000,
        annual_cash_flows=(annual_cash_flow,) * 5,
        discount_rate=0.10,
    )


def refounding_options():

    return (
        option(
            TRANSFORM,
            economic_viability=False,
            execution_feasibility=False,
            time_to_value=False,
        ),
        option(HYBRID),
        option(REFOUND),
    )


def evaluate(
    options,
    investments,
    failed_dimensions=REFOUND_DIMENSIONS,
    incomplete_reviews=False,
):

    candidates, reviews, sources = build_scenario(
        failed_dimensions
    )

    reconciliation = reconcile_strategic_evidence(
        sources,
        extractor=MockExtractor(candidates),
    )

    if incomplete_reviews:
        reviews = tuple(reviews)[:-1]

    return evaluate_strategic_board_decision(
        reconciliation,
        reviews,
        sources,
        options,
        investments,
        confidence="MEDIUM",
    )


def test_refounding_indication_hybrid_preferred():

    result = evaluate(
        refounding_options(),
        (
            investment(HYBRID, 5_000_000),
            investment(REFOUND, 4_000_000),
        ),
    )

    assert result.evidence_authorisation.authorised
    assert result.strategic_indication == "REFOUND"
    assert result.preferred_architecture == HYBRID
    assert result.status == "CONDITIONAL_DELIVERY_PREFERENCE"
    assert result.board_approval_required
    assert not result.investment_approved


def test_refounding_indication_refounding_preferred():

    result = evaluate(
        refounding_options(),
        (
            investment(HYBRID, 4_000_000),
            investment(REFOUND, 5_000_000),
        ),
    )

    assert result.strategic_indication == "REFOUND"
    assert result.preferred_architecture == REFOUND
    assert result.status == "CONDITIONAL_DELIVERY_PREFERENCE"
    assert not result.investment_approved


def test_unresolved_alternative_blocks_preference():

    transform, hybrid, refound = refounding_options()

    refound = replace(
        refound,
        execution_feasibility=None,
    )

    result = evaluate(
        (transform, hybrid, refound),
        (
            investment(HYBRID, 5_000_000),
            investment(REFOUND, 4_000_000),
        ),
    )

    assert result.status == "FURTHER_EVIDENCE_REQUIRED"
    assert result.preferred_architecture is None


@pytest.mark.parametrize(
    "criterion",
    (
        "execution_feasibility",
        "economic_viability",
        "time_to_value",
    ),
)
@pytest.mark.parametrize("value", (True, None))
def test_incumbent_evidence_contradiction_blocks_appraisal(
    criterion,
    value,
):

    transform, hybrid, refound = refounding_options()

    transform = replace(
        transform,
        **{criterion: value},
    )

    result = evaluate(
        (transform, hybrid, refound),
        (
            investment(HYBRID, 5_000_000),
            investment(REFOUND, 4_000_000),
        ),
    )

    assert result.status == "DELIVERY_EVIDENCE_INCONSISTENT"
    assert result.delivery_appraisal is None
    assert result.preferred_architecture is None


def test_no_viable_delivery_architecture():

    transform, hybrid, refound = refounding_options()

    hybrid = replace(
        hybrid,
        risk_acceptability=False,
    )

    refound = replace(
        refound,
        business_continuity=False,
    )

    result = evaluate(
        (transform, hybrid, refound),
        (),
    )

    assert result.status == "NO_VIABLE_INVESTMENT"
    assert result.preferred_architecture is None


def test_economic_tie_withholds_preference():

    result = evaluate(
        refounding_options(),
        (
            investment(HYBRID, 5_000_000),
            investment(REFOUND, 5_000_000),
        ),
    )

    assert result.status == "ECONOMIC_TIE"
    assert result.preferred_architecture is None


def test_incomplete_review_blocks_board_decision():

    result = evaluate(
        refounding_options(),
        (
            investment(HYBRID, 5_000_000),
            investment(REFOUND, 4_000_000),
        ),
        incomplete_reviews=True,
    )

    assert result.status == "STRATEGIC_EVIDENCE_NOT_AUTHORISED"
    assert result.strategic_indication is None
    assert result.delivery_appraisal is None
    assert result.preferred_architecture is None


def test_optimisation_incumbent_preferred():

    result = evaluate(
        (
            option(TRANSFORM),
            option(HYBRID),
            option(REFOUND),
        ),
        (
            investment(TRANSFORM, 6_000_000),
            investment(HYBRID, 5_000_000),
            investment(REFOUND, 4_000_000),
        ),
        failed_dimensions=(),
    )

    assert result.strategic_indication == "OPTIMISE"
    assert result.preferred_architecture == TRANSFORM
    assert result.status == "CONDITIONAL_DELIVERY_PREFERENCE"


def test_missing_investment_case_blocks_preference():

    result = evaluate(
        refounding_options(),
        (
            investment(HYBRID, 5_000_000),
        ),
    )

    assert result.status == "FURTHER_EVIDENCE_REQUIRED"
    assert result.preferred_architecture is None


def test_negative_npv_options_rejected():

    result = evaluate(
        refounding_options(),
        (
            investment(HYBRID, 1_000_000),
            investment(REFOUND, 1_000_000),
        ),
    )

    assert result.status == "NO_VIABLE_INVESTMENT"
    assert result.preferred_architecture is None


def test_unresolved_intervention_blocks_appraisal():

    result = evaluate(
        refounding_options(),
        (),
        failed_dimensions=("incumbent_changeable",),
    )

    assert result.evidence_authorisation.authorised
    assert result.status == "STRATEGIC_INTERVENTION_UNRESOLVED"
    assert result.delivery_appraisal is None
    assert result.preferred_architecture is None


@pytest.mark.parametrize(
    "hybrid_flow,refound_flow",
    (
        (5_000_000, 4_000_000),
        (4_000_000, 5_000_000),
        (5_000_000, 5_000_000),
        (1_000_000, 1_000_000),
    ),
)
def test_no_scenario_grants_investment_approval(
    hybrid_flow,
    refound_flow,
):

    result = evaluate(
        refounding_options(),
        (
            investment(HYBRID, hybrid_flow),
            investment(REFOUND, refound_flow),
        ),
    )

    assert result.board_approval_required
    assert not result.investment_approved
