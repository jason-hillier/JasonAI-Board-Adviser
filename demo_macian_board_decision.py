"""Macian integrated Board decision demonstration.

All evidence reviews and financial assumptions are synthetic.
This demonstration does not constitute investment approval.
"""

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

from test_strategic_intervention_benchmark import (
    build_scenario,
)

from test_strategic_evidence_reconciliation import (
    MockExtractor,
)


TRANSFORM = DeliveryArchitecture.TRANSFORM
HYBRID = DeliveryArchitecture.HYBRID
REFOUND = DeliveryArchitecture.REFOUND


FAILED_DIMENSIONS = (
    "operating_model_fit",
    "technology_data_fit",
    "incumbent_changeable",
    "transformation_economics_viable",
    "time_to_value_acceptable",
)


def option(architecture, viability):

    return StrategicDeliveryOption(
        architecture=architecture,
        strategic_alignment=True,
        economic_viability=viability,
        execution_feasibility=viability,
        time_to_value=viability,
        risk_acceptability=(
            None if viability is None else True
        ),
        business_continuity=(
            None if viability is None else True
        ),
    )


def investment(architecture, initial, annual):

    return StrategicInvestmentCase(
        architecture=architecture,
        initial_investment=initial,
        annual_cash_flows=(annual,) * 5,
        discount_rate=0.10,
    )


candidates, reviews, sources = build_scenario(
    FAILED_DIMENSIONS
)

reconciliation = reconcile_strategic_evidence(
    sources,
    extractor=MockExtractor(candidates),
)


def demonstrate(title, options, investments):

    result = evaluate_strategic_board_decision(
        reconciliation,
        reviews,
        sources,
        options,
        investments,
        confidence="MEDIUM",
    )

    print("\n" + "=" * 65)
    print(title)
    print("=" * 65)

    print(
        "Evidence authorised:",
        result.evidence_authorisation.authorised,
    )

    print(
        "Passage coverage:",
        f"{result.evidence_authorisation.coverage_percentage:.1f}%",
    )

    print(
        "Strategic indication:",
        result.strategic_indication,
    )

    print(
        "Incumbent feasibility:",
        result.delivery_feasibility.feasibility.value,
    )

    print(
        "Incumbent constraints:",
        ", ".join(
            result.delivery_feasibility.constraints
        ),
    )

    print("\nDELIVERY INVESTMENT APPRAISAL")

    appraisal = result.delivery_appraisal

    if appraisal is not None:

        for item in appraisal.investment_results:

            print(f"\nArchitecture: {item.architecture.value}")

            print(
                f"Initial investment: "
                f"£{item.initial_investment:,.0f}"
            )

            print(
                f"Net present value: "
                f"£{item.net_present_value:,.0f}"
            )

            payback = item.discounted_payback_years

            print(
                "Discounted payback:",
                f"{payback:.2f} years"
                if payback is not None
                else "Not achieved",
            )

        print(
            "\nUnresolved architectures:",
            ", ".join(
                item.value
                for item in appraisal.unresolved_architectures
            ) or "None",
        )

        print(
            "Excluded architectures:",
            ", ".join(
                item.value
                for item in appraisal.excluded_architectures
            ) or "None",
        )

    print("\nBOARD DECISION POSITION")

    print("Status:", result.status)

    print(
        "Preferred architecture:",
        result.preferred_architecture.value
        if result.preferred_architecture is not None
        else "WITHHELD",
    )

    print(
        "Board approval required:",
        result.board_approval_required,
    )

    print(
        "Investment approved:",
        result.investment_approved,
    )

    print("Rationale:", result.rationale)

    return result


print("=" * 65)
print("MACIAN | STRATEGIC BOARD INTELLIGENCE")
print("Transforming versus Refounding")
print("CONTROLLED SYNTHETIC DEMONSTRATION")
print("=" * 65)

initial = demonstrate(
    "SUBMISSION 1: ALTERNATIVE EVIDENCE INCOMPLETE",
    (
        option(TRANSFORM, False),
        option(HYBRID, None),
        option(REFOUND, None),
    ),
    (),
)

hybrid = demonstrate(
    "SUBMISSION 2: HYBRID ECONOMICALLY SUPERIOR",
    (
        option(TRANSFORM, False),
        option(HYBRID, True),
        option(REFOUND, True),
    ),
    (
        investment(HYBRID, 15_000_000, 7_000_000),
        investment(REFOUND, 20_000_000, 8_000_000),
    ),
)

refound = demonstrate(
    "SUBMISSION 3: REFOUNDING ECONOMICALLY SUPERIOR",
    (
        option(TRANSFORM, False),
        option(HYBRID, True),
        option(REFOUND, True),
    ),
    (
        investment(HYBRID, 15_000_000, 7_000_000),
        investment(REFOUND, 20_000_000, 10_000_000),
    ),
)

assert initial.preferred_architecture is None
assert initial.status == "FURTHER_EVIDENCE_REQUIRED"
assert hybrid.preferred_architecture == HYBRID
assert refound.preferred_architecture == REFOUND

assert all(
    not result.investment_approved
    and result.board_approval_required
    for result in (initial, hybrid, refound)
)

print("\n" + "=" * 65)
print("INTEGRATED BOARD DEMONSTRATION: PASS")
print("Investment approval remains reserved for the Board.")
print("Evidence reviews: SYNTHETIC")
print("Financial assumptions: SYNTHETIC")
print("=" * 65)
