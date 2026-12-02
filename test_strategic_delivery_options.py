"""Exhaustive delivery option viability tests."""

from itertools import product

import pytest

from strategic_delivery_options import (
    DELIVERY_CRITERIA,
    DeliveryArchitecture,
    DeliveryOptionStatus,
    StrategicDeliveryOption,
    evaluate_delivery_option,
)


@pytest.mark.parametrize(
    "architecture",
    list(DeliveryArchitecture),
)
@pytest.mark.parametrize(
    "values",
    list(product((True, False, None), repeat=6)),
)
def test_complete_viability_matrix(architecture, values):

    criteria = dict(zip(DELIVERY_CRITERIA, values))

    option = StrategicDeliveryOption(
        architecture=architecture,
        **criteria,
    )

    result = evaluate_delivery_option(option)

    assert result.architecture == architecture

    assert result.failed_criteria == tuple(
        name for name, value in criteria.items()
        if value is False
    )

    assert result.unresolved_criteria == tuple(
        name for name, value in criteria.items()
        if value is None
    )

    if any(value is False for value in values):
        assert result.status == DeliveryOptionStatus.NOT_VIABLE

    elif any(value is None for value in values):
        assert (
            result.status
            == DeliveryOptionStatus.INSUFFICIENT_EVIDENCE
        )

    else:
        assert result.status == DeliveryOptionStatus.VIABLE
        assert "superiority remains unproven" in result.rationale


@pytest.mark.parametrize(
    "invalid",
    ["TRUE", 1, 0, [], "UNKNOWN"],
)
def test_invalid_criterion_rejected(invalid):

    criteria = dict.fromkeys(DELIVERY_CRITERIA, True)
    criteria["economic_viability"] = invalid

    with pytest.raises(ValueError):
        StrategicDeliveryOption(
            architecture=DeliveryArchitecture.TRANSFORM,
            **criteria,
        )


def test_invalid_architecture_rejected():

    with pytest.raises(ValueError):
        StrategicDeliveryOption(
            architecture="REFOUND",
            **dict.fromkeys(DELIVERY_CRITERIA, True),
        )


def test_invalid_option_rejected():

    with pytest.raises(ValueError):
        evaluate_delivery_option("invalid")
