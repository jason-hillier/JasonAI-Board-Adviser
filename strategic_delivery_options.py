"""Comparative strategic delivery option viability."""

from dataclasses import dataclass
from enum import Enum


class DeliveryArchitecture(str, Enum):
    TRANSFORM = "TRANSFORM"
    HYBRID = "HYBRID"
    REFOUND = "REFOUND"


class DeliveryOptionStatus(str, Enum):
    VIABLE = "VIABLE"
    NOT_VIABLE = "NOT_VIABLE"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"


DELIVERY_CRITERIA = (
    "strategic_alignment",
    "economic_viability",
    "execution_feasibility",
    "time_to_value",
    "risk_acceptability",
    "business_continuity",
)


@dataclass(frozen=True)
class StrategicDeliveryOption:
    architecture: DeliveryArchitecture
    strategic_alignment: bool | None
    economic_viability: bool | None
    execution_feasibility: bool | None
    time_to_value: bool | None
    risk_acceptability: bool | None
    business_continuity: bool | None

    def __post_init__(self):
        if not isinstance(
            self.architecture, DeliveryArchitecture
        ):
            raise ValueError("Invalid delivery architecture.")

        for criterion in DELIVERY_CRITERIA:
            value = getattr(self, criterion)

            if value is not None and type(value) is not bool:
                raise ValueError(
                    f"Invalid delivery criterion: {criterion}"
                )


@dataclass(frozen=True)
class StrategicDeliveryOptionResult:
    architecture: DeliveryArchitecture
    status: DeliveryOptionStatus
    failed_criteria: tuple[str, ...]
    unresolved_criteria: tuple[str, ...]
    rationale: str


def evaluate_delivery_option(
    option: StrategicDeliveryOption,
) -> StrategicDeliveryOptionResult:
    """Evaluate mandatory delivery viability gates."""

    if not isinstance(option, StrategicDeliveryOption):
        raise ValueError("Invalid strategic delivery option.")

    failed = tuple(
        criterion
        for criterion in DELIVERY_CRITERIA
        if getattr(option, criterion) is False
    )

    unresolved = tuple(
        criterion
        for criterion in DELIVERY_CRITERIA
        if getattr(option, criterion) is None
    )

    if failed:
        status = DeliveryOptionStatus.NOT_VIABLE
        rationale = (
            "One or more mandatory viability gates failed. "
            "The option is not viable as currently assessed."
        )

    elif unresolved:
        status = DeliveryOptionStatus.INSUFFICIENT_EVIDENCE
        rationale = (
            "One or more mandatory viability gates remain "
            "unresolved. Option viability cannot be established."
        )

    else:
        status = DeliveryOptionStatus.VIABLE
        rationale = (
            "All assessed mandatory viability gates passed. "
            "Comparative strategic superiority remains unproven."
        )

    return StrategicDeliveryOptionResult(
        architecture=option.architecture,
        status=status,
        failed_criteria=failed,
        unresolved_criteria=unresolved,
        rationale=rationale,
    )


class DeliverySelectionStatus(str, Enum):
    SINGLE_VIABLE_OPTION = "SINGLE_VIABLE_OPTION"
    COMPARATIVE_ASSESSMENT_REQUIRED = (
        "COMPARATIVE_ASSESSMENT_REQUIRED"
    )
    PROVISIONAL_VIABLE_OPTION = "PROVISIONAL_VIABLE_OPTION"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    NO_VIABLE_OPTION = "NO_VIABLE_OPTION"


@dataclass(frozen=True)
class StrategicDeliverySelection:
    status: DeliverySelectionStatus
    preferred_architecture: DeliveryArchitecture | None
    viable_architectures: tuple[DeliveryArchitecture, ...]
    unresolved_architectures: tuple[DeliveryArchitecture, ...]
    rejected_architectures: tuple[DeliveryArchitecture, ...]
    option_results: tuple[StrategicDeliveryOptionResult, ...]
    rationale: str


def compare_delivery_options(
    options: tuple[StrategicDeliveryOption, ...],
) -> StrategicDeliverySelection:
    """Compare delivery architectures without default preference."""

    options = tuple(options)
    indexed = {}

    for option in options:

        if not isinstance(option, StrategicDeliveryOption):
            raise ValueError("Invalid strategic delivery option.")

        if option.architecture in indexed:
            raise ValueError("Duplicate delivery architecture.")

        indexed[option.architecture] = option

    if set(indexed) != set(DeliveryArchitecture):
        raise ValueError(
            "All delivery architectures must be assessed."
        )

    results = tuple(
        evaluate_delivery_option(indexed[architecture])
        for architecture in DeliveryArchitecture
    )

    viable = tuple(
        result.architecture
        for result in results
        if result.status == DeliveryOptionStatus.VIABLE
    )

    unresolved = tuple(
        result.architecture
        for result in results
        if result.status
        == DeliveryOptionStatus.INSUFFICIENT_EVIDENCE
    )

    rejected = tuple(
        result.architecture
        for result in results
        if result.status == DeliveryOptionStatus.NOT_VIABLE
    )

    preferred = None

    if len(viable) > 1:
        status = (
            DeliverySelectionStatus
            .COMPARATIVE_ASSESSMENT_REQUIRED
        )
        rationale = (
            "Multiple delivery architectures are viable. "
            "Comparative enterprise value, cost, risk and "
            "time to value must be assessed before selection."
        )

    elif len(viable) == 1 and unresolved:
        status = DeliverySelectionStatus.PROVISIONAL_VIABLE_OPTION
        rationale = (
            "One delivery architecture has established viability. "
            "Unresolved alternatives prevent definitive selection."
        )

    elif len(viable) == 1:
        status = DeliverySelectionStatus.SINGLE_VIABLE_OPTION
        preferred = viable[0]
        rationale = (
            "Only one assessed delivery architecture is viable. "
            "All assessed alternatives failed mandatory gates. "
            "Selection remains subject to governance approval."
        )

    elif unresolved:
        status = DeliverySelectionStatus.INSUFFICIENT_EVIDENCE
        rationale = (
            "No delivery architecture has established viability. "
            "Further evidence is required."
        )

    else:
        status = DeliverySelectionStatus.NO_VIABLE_OPTION
        rationale = (
            "All assessed delivery architectures failed "
            "mandatory viability gates. Strategic assumptions "
            "or delivery options must be reconsidered."
        )

    return StrategicDeliverySelection(
        status=status,
        preferred_architecture=preferred,
        viable_architectures=viable,
        unresolved_architectures=unresolved,
        rejected_architectures=rejected,
        option_results=results,
        rationale=rationale,
    )
