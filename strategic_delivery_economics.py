"""Deterministic strategic delivery investment appraisal."""

from dataclasses import dataclass
from math import isfinite

from strategic_delivery_options import DeliveryArchitecture


def validate_number(value, label):
    if type(value) not in (int, float) or not isfinite(value):
        raise ValueError(f"Invalid financial input: {label}")


@dataclass(frozen=True)
class StrategicInvestmentCase:
    architecture: DeliveryArchitecture
    initial_investment: float
    annual_cash_flows: tuple[float, ...]
    discount_rate: float

    def __post_init__(self):

        if not isinstance(
            self.architecture, DeliveryArchitecture
        ):
            raise ValueError("Invalid delivery architecture.")

        validate_number(
            self.initial_investment,
            "initial investment",
        )

        validate_number(
            self.discount_rate,
            "discount rate",
        )

        if self.initial_investment <= 0:
            raise ValueError(
                "Initial investment must be positive."
            )

        if not 0 <= self.discount_rate <= 1:
            raise ValueError(
                "Discount rate must be between 0 and 1."
            )

        if not isinstance(self.annual_cash_flows, tuple):
            raise ValueError("Cash flows must be a tuple.")

        if not self.annual_cash_flows:
            raise ValueError("Annual cash flows are required.")

        for value in self.annual_cash_flows:
            validate_number(value, "annual cash flow")


@dataclass(frozen=True)
class StrategicInvestmentResult:
    architecture: DeliveryArchitecture
    initial_investment: float
    assessment_horizon_years: int
    discount_rate: float
    present_value_of_cash_flows: float
    net_present_value: float
    discounted_payback_years: float | None
    positive_npv: bool


def evaluate_strategic_investment(
    case: StrategicInvestmentCase,
) -> StrategicInvestmentResult:

    if not isinstance(case, StrategicInvestmentCase):
        raise ValueError("Invalid strategic investment case.")

    discounted_flows = tuple(
        cash_flow / (1 + case.discount_rate) ** year
        for year, cash_flow in enumerate(
            case.annual_cash_flows,
            start=1,
        )
    )

    present_value = sum(discounted_flows)
    npv = present_value - case.initial_investment

    cumulative = -case.initial_investment
    payback = None

    for year, cash_flow in enumerate(
        discounted_flows,
        start=1,
    ):

        previous = cumulative
        cumulative += cash_flow

        if previous < 0 <= cumulative:
            payback = year - 1 + (-previous / cash_flow)

        elif cumulative < 0:
            payback = None

    return StrategicInvestmentResult(
        architecture=case.architecture,
        initial_investment=case.initial_investment,
        assessment_horizon_years=len(case.annual_cash_flows),
        discount_rate=case.discount_rate,
        present_value_of_cash_flows=present_value,
        net_present_value=npv,
        discounted_payback_years=payback,
        positive_npv=npv > 0,
    )
