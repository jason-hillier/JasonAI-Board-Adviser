"""Assessment of incumbent strategic delivery feasibility."""

from dataclasses import dataclass
from enum import Enum


class DeliveryFeasibility(str, Enum):
    INCUMBENT_VIABLE = "INCUMBENT_VIABLE"
    ALTERNATIVE_ASSESSMENT_REQUIRED = (
        "ALTERNATIVE_ASSESSMENT_REQUIRED"
    )


@dataclass(frozen=True)
class StrategicDeliveryAssessment:
    incumbent_changeable: bool
    transformation_economics_viable: bool
    time_to_value_acceptable: bool

    def __post_init__(self):
        for value in (
            self.incumbent_changeable,
            self.transformation_economics_viable,
            self.time_to_value_acceptable,
        ):
            if type(value) is not bool:
                raise ValueError(
                    "Delivery assessment requires resolved "
                    "boolean evidence states."
                )


@dataclass(frozen=True)
class StrategicDeliveryResult:
    feasibility: DeliveryFeasibility
    constraints: tuple[str, ...]
    alternative_assessment_required: bool
    rationale: str


def assess_strategic_delivery(
    assessment: StrategicDeliveryAssessment,
) -> StrategicDeliveryResult:
    """Identify constraints on incumbent transformation."""

    if not isinstance(
        assessment, StrategicDeliveryAssessment
    ):
        raise ValueError("Invalid strategic delivery assessment.")

    constraints = []

    if not assessment.incumbent_changeable:
        constraints.append("INCUMBENT_CHANGEABILITY")

    if not assessment.transformation_economics_viable:
        constraints.append("TRANSFORMATION_ECONOMICS")

    if not assessment.time_to_value_acceptable:
        constraints.append("TIME_TO_VALUE")

    if not constraints:
        return StrategicDeliveryResult(
            feasibility=DeliveryFeasibility.INCUMBENT_VIABLE,
            constraints=(),
            alternative_assessment_required=False,
            rationale=(
                "No blocking constraint has been identified "
                "within the assessed incumbent delivery dimensions. "
                "Comparative superiority has not been established."
            ),
        )

    return StrategicDeliveryResult(
        feasibility=(
            DeliveryFeasibility.ALTERNATIVE_ASSESSMENT_REQUIRED
        ),
        constraints=tuple(constraints),
        alternative_assessment_required=True,
        rationale=(
            "One or more material constraints challenge "
            "incumbent transformation. Alternative delivery "
            "architectures should be evaluated. "
            "Refounding superiority has not been established."
        ),
    )
