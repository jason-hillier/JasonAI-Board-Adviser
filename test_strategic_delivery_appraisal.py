"""Integrated strategic delivery appraisal tests."""

import pytest

from strategic_delivery_options import (
    DELIVERY_CRITERIA,
    DeliveryArchitecture,
    StrategicDeliveryOption,
)

from strategic_delivery_economics import (
    StrategicInvestmentCase,
)

from strategic_delivery_appraisal import (
    AppraisalStatus,
    appraise_strategic_delivery,
)


T = DeliveryArchitecture.TRANSFORM
H = DeliveryArchitecture.HYBRID
R = DeliveryArchitecture.REFOUND


def options(transform=True, hybrid=True, refound=True):

    result = []

    for architecture, viability in zip(
        (T, H, R),
        (transform, hybrid, refound),
    ):

        criteria = dict.fromkeys(DELIVERY_CRITERIA, True)
        criteria["risk_acceptability"] = viability

        result.append(
            StrategicDeliveryOption(
                architecture=architecture,
                **criteria,
            )
        )

    return tuple(result)


def investment(architecture, cash_flow, rate=0.0):

    return StrategicInvestmentCase(
        architecture=architecture,
        initial_investment=100,
        annual_cash_flows=(cash_flow, cash_flow),
        discount_rate=rate,
    )


def investments(transform=60, hybrid=70, refound=80):

    return (
        investment(T, transform),
        investment(H, hybrid),
        investment(R, refound),
    )


@pytest.mark.parametrize(
    "flows,expected",
    [
        ((90, 70, 80), T),
        ((60, 90, 80), H),
        ((60, 70, 90), R),
    ],
)
def test_highest_viable_npv_selected(flows, expected):

    result = appraise_strategic_delivery(
        options(),
        investments(*flows),
    )

    assert result.preferred_architecture == expected
    assert (
        result.status
        == AppraisalStatus.ECONOMIC_PREFERENCE_ESTABLISHED
    )


def test_highest_npv_cannot_override_failed_gate():

    result = appraise_strategic_delivery(
        options(refound=False),
        investments(),
    )

    assert result.preferred_architecture == H
    assert R in result.excluded_architectures


def test_unresolved_alternative_blocks_selection():

    result = appraise_strategic_delivery(
        options(refound=None),
        investments(),
    )

    assert result.preferred_architecture is None
    assert R in result.unresolved_architectures
    assert (
        result.status
        == AppraisalStatus.FURTHER_EVIDENCE_REQUIRED
    )


def test_missing_investment_blocks_selection():

    result = appraise_strategic_delivery(
        options(),
        investments()[:2],
    )

    assert result.preferred_architecture is None
    assert R in result.unresolved_architectures


def test_missing_rejected_investment_does_not_block():

    result = appraise_strategic_delivery(
        options(refound=False),
        investments()[:2],
    )

    assert result.preferred_architecture == H


def test_all_negative_npv():

    result = appraise_strategic_delivery(
        options(),
        investments(20, 30, 40),
    )

    assert result.preferred_architecture is None
    assert result.status == AppraisalStatus.NO_VIABLE_INVESTMENT


def test_all_options_rejected():

    result = appraise_strategic_delivery(
        options(False, False, False),
        investments(),
    )

    assert result.status == AppraisalStatus.NO_VIABLE_INVESTMENT
    assert result.preferred_architecture is None


def test_economic_tie():

    result = appraise_strategic_delivery(
        options(),
        investments(60, 80, 80),
    )

    assert result.status == AppraisalStatus.ECONOMIC_TIE
    assert result.preferred_architecture is None


def test_zero_npv_excluded():

    result = appraise_strategic_delivery(
        options(),
        investments(50, 40, 80),
    )

    assert result.preferred_architecture == R
    assert T in result.excluded_architectures


def test_duplicate_investment_rejected():

    with pytest.raises(ValueError, match="Duplicate"):
        appraise_strategic_delivery(
            options(),
            (investment(T, 60), investment(T, 70)),
        )


def test_inconsistent_discount_rates_rejected():

    with pytest.raises(ValueError, match="Discount rates"):
        appraise_strategic_delivery(
            options(),
            (investment(T, 60), investment(H, 70, 0.1)),
        )


def test_inconsistent_horizons_rejected():

    different = StrategicInvestmentCase(
        architecture=H,
        initial_investment=100,
        annual_cash_flows=(70, 70, 70),
        discount_rate=0.0,
    )

    with pytest.raises(ValueError, match="horizons"):
        appraise_strategic_delivery(
            options(),
            (investment(T, 60), different),
        )


def test_invalid_investment_rejected():

    with pytest.raises(ValueError):
        appraise_strategic_delivery(options(), ("invalid",))


def test_input_order_does_not_change_result():

    assert appraise_strategic_delivery(
        options(),
        investments(),
    ) == appraise_strategic_delivery(
        tuple(reversed(options())),
        tuple(reversed(investments())),
    )
