"""Comparative strategic delivery selection tests."""

from itertools import product

import pytest

from strategic_delivery_options import (
    DELIVERY_CRITERIA,
    DeliveryArchitecture,
    DeliveryOptionStatus,
    DeliverySelectionStatus,
    StrategicDeliveryOption,
    compare_delivery_options,
)


def make_option(architecture, status):

    criteria = dict.fromkeys(DELIVERY_CRITERIA, True)

    if status == DeliveryOptionStatus.NOT_VIABLE:
        criteria["economic_viability"] = False

    elif status == DeliveryOptionStatus.INSUFFICIENT_EVIDENCE:
        criteria["economic_viability"] = None

    return StrategicDeliveryOption(
        architecture=architecture,
        **criteria,
    )


@pytest.mark.parametrize(
    "statuses",
    list(product(list(DeliveryOptionStatus), repeat=3)),
)
def test_complete_selection_matrix(statuses):

    options = tuple(
        make_option(architecture, status)
        for architecture, status in zip(
            DeliveryArchitecture, statuses
        )
    )

    result = compare_delivery_options(options)

    viable = statuses.count(DeliveryOptionStatus.VIABLE)

    unresolved = statuses.count(
        DeliveryOptionStatus.INSUFFICIENT_EVIDENCE
    )

    assert len(result.viable_architectures) == viable
    assert len(result.unresolved_architectures) == unresolved
    assert len(result.option_results) == 3

    if viable > 1:
        expected = (
            DeliverySelectionStatus
            .COMPARATIVE_ASSESSMENT_REQUIRED
        )

    elif viable == 1 and unresolved:
        expected = (
            DeliverySelectionStatus.PROVISIONAL_VIABLE_OPTION
        )

    elif viable == 1:
        expected = DeliverySelectionStatus.SINGLE_VIABLE_OPTION

    elif unresolved:
        expected = DeliverySelectionStatus.INSUFFICIENT_EVIDENCE

    else:
        expected = DeliverySelectionStatus.NO_VIABLE_OPTION

    assert result.status == expected

    if expected == DeliverySelectionStatus.SINGLE_VIABLE_OPTION:
        assert (
            result.preferred_architecture
            == result.viable_architectures[0]
        )
    else:
        assert result.preferred_architecture is None


def test_missing_architectures_rejected():

    with pytest.raises(ValueError, match="All delivery"):
        compare_delivery_options(())


def test_duplicate_architecture_rejected():

    option = make_option(
        DeliveryArchitecture.TRANSFORM,
        DeliveryOptionStatus.VIABLE,
    )

    with pytest.raises(ValueError, match="Duplicate"):
        compare_delivery_options((option, option))


def test_invalid_option_rejected():

    with pytest.raises(ValueError):
        compare_delivery_options(("invalid",))


def test_selection_independent_of_input_order():

    options = tuple(
        make_option(
            architecture,
            DeliveryOptionStatus.VIABLE,
        )
        for architecture in DeliveryArchitecture
    )

    assert (
        compare_delivery_options(options)
        == compare_delivery_options(tuple(reversed(options)))
    )


def test_refounding_can_be_sole_viable_option():

    options = tuple(
        make_option(
            architecture,
            DeliveryOptionStatus.VIABLE
            if architecture == DeliveryArchitecture.REFOUND
            else DeliveryOptionStatus.NOT_VIABLE,
        )
        for architecture in DeliveryArchitecture
    )

    result = compare_delivery_options(options)

    assert (
        result.preferred_architecture
        == DeliveryArchitecture.REFOUND
    )


def test_no_automatic_transformation_preference():

    options = tuple(
        make_option(
            architecture,
            DeliveryOptionStatus.VIABLE,
        )
        for architecture in DeliveryArchitecture
    )

    result = compare_delivery_options(options)

    assert result.preferred_architecture is None

    assert (
        result.status
        == DeliverySelectionStatus.COMPARATIVE_ASSESSMENT_REQUIRED
    )
