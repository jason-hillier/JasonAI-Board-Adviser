"""Tests for strategic delivery feasibility."""

from itertools import product

import pytest

from strategic_delivery_feasibility import (
    DeliveryFeasibility,
    StrategicDeliveryAssessment,
    assess_strategic_delivery,
)


@pytest.mark.parametrize(
    "changeable,economics,time",
    list(product((True, False), repeat=3)),
)
def test_complete_delivery_constraint_matrix(
    changeable, economics, time
):
    result = assess_strategic_delivery(
        StrategicDeliveryAssessment(
            incumbent_changeable=changeable,
            transformation_economics_viable=economics,
            time_to_value_acceptable=time,
        )
    )

    expected_constraints = tuple(
        name
        for name, value in (
            ("INCUMBENT_CHANGEABILITY", changeable),
            ("TRANSFORMATION_ECONOMICS", economics),
            ("TIME_TO_VALUE", time),
        )
        if not value
    )

    assert result.constraints == expected_constraints

    if all((changeable, economics, time)):
        assert (
            result.feasibility
            == DeliveryFeasibility.INCUMBENT_VIABLE
        )
        assert not result.alternative_assessment_required
    else:
        assert (
            result.feasibility
            == DeliveryFeasibility.ALTERNATIVE_ASSESSMENT_REQUIRED
        )
        assert result.alternative_assessment_required


@pytest.mark.parametrize(
    "invalid",
    [None, "UNKNOWN", 1, 0, "True"],
)
def test_unresolved_delivery_evidence_rejected(invalid):
    with pytest.raises(ValueError):
        StrategicDeliveryAssessment(
            incumbent_changeable=invalid,
            transformation_economics_viable=True,
            time_to_value_acceptable=True,
        )


def test_invalid_assessment_rejected():
    with pytest.raises(ValueError):
        assess_strategic_delivery("invalid")


def test_constraints_do_not_establish_refounding_superiority():
    result = assess_strategic_delivery(
        StrategicDeliveryAssessment(
            incumbent_changeable=False,
            transformation_economics_viable=False,
            time_to_value_acceptable=False,
        )
    )

    assert result.alternative_assessment_required
    assert (
        "Refounding superiority has not been established"
        in result.rationale
    )
