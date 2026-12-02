"""Strategic investment appraisal tests."""

import pytest

from strategic_delivery_options import DeliveryArchitecture

from strategic_delivery_economics import (
    StrategicInvestmentCase,
    evaluate_strategic_investment,
)


def make_case(**overrides):

    values = {
        "architecture": DeliveryArchitecture.TRANSFORM,
        "initial_investment": 100,
        "annual_cash_flows": (60, 60),
        "discount_rate": 0.0,
    }

    values.update(overrides)

    return StrategicInvestmentCase(**values)


def test_zero_discount_npv():
    result = evaluate_strategic_investment(make_case())
    assert result.net_present_value == pytest.approx(20)
    assert result.positive_npv


def test_discounted_npv():
    result = evaluate_strategic_investment(
        make_case(discount_rate=0.1)
    )

    assert result.net_present_value == pytest.approx(
        60 / 1.1 + 60 / 1.1**2 - 100
    )


def test_negative_npv():
    result = evaluate_strategic_investment(
        make_case(annual_cash_flows=(20, 20))
    )

    assert result.net_present_value == -60
    assert not result.positive_npv
    assert result.discounted_payback_years is None


def test_zero_npv():
    result = evaluate_strategic_investment(
        make_case(annual_cash_flows=(50, 50))
    )

    assert result.net_present_value == 0
    assert not result.positive_npv


def test_fractional_payback():
    result = evaluate_strategic_investment(make_case())

    assert result.discounted_payback_years == pytest.approx(
        1 + 40 / 60
    )


def test_discounted_payback():
    result = evaluate_strategic_investment(
        make_case(discount_rate=0.1)
    )

    assert result.discounted_payback_years == pytest.approx(
        1 + (100 - 60 / 1.1) / (60 / 1.1**2)
    )


def test_negative_cash_flows_allowed():
    result = evaluate_strategic_investment(
        make_case(annual_cash_flows=(-20, 150))
    )

    assert result.net_present_value == 30


def test_payback_reversed_by_later_losses():
    result = evaluate_strategic_investment(
        make_case(annual_cash_flows=(120, -50))
    )

    assert result.discounted_payback_years is None


def test_payback_reestablished():
    result = evaluate_strategic_investment(
        make_case(annual_cash_flows=(120, -50, 60))
    )

    assert result.discounted_payback_years == pytest.approx(
        2.5
    )


@pytest.mark.parametrize(
    "architecture",
    list(DeliveryArchitecture),
)
def test_all_architectures_supported(architecture):

    result = evaluate_strategic_investment(
        make_case(architecture=architecture)
    )

    assert result.architecture == architecture
    assert result.assessment_horizon_years == 2


@pytest.mark.parametrize(
    "invalid",
    [0, -100, True, float("nan"), float("inf"), "100"],
)
def test_invalid_investment_rejected(invalid):

    with pytest.raises(ValueError):
        make_case(initial_investment=invalid)


@pytest.mark.parametrize(
    "invalid",
    [-0.1, 1.1, True, float("nan"), "0.1"],
)
def test_invalid_discount_rate_rejected(invalid):

    with pytest.raises(ValueError):
        make_case(discount_rate=invalid)


@pytest.mark.parametrize(
    "invalid",
    [(), [100], (True,), (float("inf"),), ("100",)],
)
def test_invalid_cash_flows_rejected(invalid):

    with pytest.raises(ValueError):
        make_case(annual_cash_flows=invalid)


def test_invalid_architecture_rejected():

    with pytest.raises(ValueError):
        make_case(architecture="REFOUND")


def test_invalid_case_rejected():

    with pytest.raises(ValueError):
        evaluate_strategic_investment("invalid")
