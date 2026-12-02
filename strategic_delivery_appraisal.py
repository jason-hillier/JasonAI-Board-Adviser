"""Integrated strategic delivery and investment appraisal."""

from dataclasses import dataclass
from enum import Enum

from strategic_delivery_options import (
    DeliveryArchitecture,
    DeliveryOptionStatus,
    StrategicDeliveryOption,
    compare_delivery_options,
)

from strategic_delivery_economics import (
    StrategicInvestmentCase,
    StrategicInvestmentResult,
    evaluate_strategic_investment,
)


class AppraisalStatus(str, Enum):
    ECONOMIC_PREFERENCE_ESTABLISHED = (
        "ECONOMIC_PREFERENCE_ESTABLISHED"
    )
    FURTHER_EVIDENCE_REQUIRED = "FURTHER_EVIDENCE_REQUIRED"
    NO_VIABLE_INVESTMENT = "NO_VIABLE_INVESTMENT"
    ECONOMIC_TIE = "ECONOMIC_TIE"


@dataclass(frozen=True)
class StrategicDeliveryAppraisal:
    status: AppraisalStatus
    preferred_architecture: DeliveryArchitecture | None
    investment_results: tuple[StrategicInvestmentResult, ...]
    unresolved_architectures: tuple[DeliveryArchitecture, ...]
    excluded_architectures: tuple[DeliveryArchitecture, ...]
    rationale: str


def appraise_strategic_delivery(
    options: tuple[StrategicDeliveryOption, ...],
    investments: tuple[StrategicInvestmentCase, ...],
) -> StrategicDeliveryAppraisal:

    selection = compare_delivery_options(options)

    indexed = {}

    for case in investments:

        if not isinstance(case, StrategicInvestmentCase):
            raise ValueError("Invalid investment case.")

        if case.architecture in indexed:
            raise ValueError("Duplicate investment architecture.")

        indexed[case.architecture] = case

    if len({
        len(case.annual_cash_flows)
        for case in indexed.values()
    }) > 1:
        raise ValueError("Investment horizons must be consistent.")

    if len({
        case.discount_rate
        for case in indexed.values()
    }) > 1:
        raise ValueError("Discount rates must be consistent.")

    unresolved = list(selection.unresolved_architectures)
    excluded = list(selection.rejected_architectures)

    results = []

    for option in selection.option_results:

        if option.status != DeliveryOptionStatus.VIABLE:
            continue

        architecture = option.architecture

        if architecture not in indexed:
            unresolved.append(architecture)
            continue

        result = evaluate_strategic_investment(
            indexed[architecture]
        )

        results.append(result)

        if not result.positive_npv:
            excluded.append(architecture)

    eligible = sorted(
        (
            result for result in results
            if result.positive_npv
        ),
        key=lambda result: result.net_present_value,
        reverse=True,
    )

    preferred = None

    if unresolved:
        status = AppraisalStatus.FURTHER_EVIDENCE_REQUIRED
        rationale = (
            "Unresolved strategic or financial evidence "
            "prevents definitive economic preference."
        )

    elif not eligible:
        status = AppraisalStatus.NO_VIABLE_INVESTMENT
        rationale = (
            "No assessed delivery architecture satisfies "
            "both mandatory viability and positive NPV."
        )

    elif (
        len(eligible) > 1
        and abs(
            eligible[0].net_present_value
            - eligible[1].net_present_value
        ) <= 0.01
    ):
        status = AppraisalStatus.ECONOMIC_TIE
        rationale = (
            "Leading viable options have equivalent "
            "modelled economic value within tolerance."
        )

    else:
        status = (
            AppraisalStatus.ECONOMIC_PREFERENCE_ESTABLISHED
        )
        preferred = eligible[0].architecture
        rationale = (
            "The preferred architecture passes mandatory "
            "viability gates and has the highest positive "
            "modelled NPV. Preference remains conditional "
            "on financial assumptions and Board approval."
        )

    return StrategicDeliveryAppraisal(
        status=status,
        preferred_architecture=preferred,
        investment_results=tuple(results),
        unresolved_architectures=tuple(unresolved),
        excluded_architectures=tuple(excluded),
        rationale=rationale,
    )
