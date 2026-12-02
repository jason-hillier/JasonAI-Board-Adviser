"""Governed strategic Board decision pathway."""

from dataclasses import dataclass

from strategic_evidence_authorisation import (
    StrategicEvidenceAuthorisation,
    authorise_reconciled_evidence,
)

from strategic_evidence_assessment import (
    STRATEGIC_DIMENSIONS,
)

from strategic_evidence_pipeline import (
    build_reviewed_strategic_assessments,
)

from strategic_delivery_feasibility import (
    StrategicDeliveryAssessment,
    StrategicDeliveryResult,
    assess_strategic_delivery,
)

from strategic_delivery_options import (
    DeliveryArchitecture,
    StrategicDeliveryOption,
)

from strategic_delivery_appraisal import (
    StrategicDeliveryAppraisal,
    AppraisalStatus,
    appraise_strategic_delivery,
)


@dataclass(frozen=True)
class StrategicBoardDecision:

    status: str
    evidence_authorisation: StrategicEvidenceAuthorisation
    strategic_indication: str | None
    delivery_feasibility: StrategicDeliveryResult | None
    delivery_appraisal: StrategicDeliveryAppraisal | None
    preferred_architecture: DeliveryArchitecture | None
    rationale: str

    @property
    def board_approval_required(self):

        return True

    @property
    def investment_approved(self):

        return False


def evaluate_strategic_board_decision(
    reconciliation,
    reviews,
    sources,
    options,
    investments,
    confidence="LOW",
):

    reviews = tuple(reviews)
    sources = tuple(sources)

    authorisation = authorise_reconciled_evidence(
        reconciliation,
        reviews,
        sources,
        confidence=confidence,
    )

    if not authorisation.authorised:

        return StrategicBoardDecision(
            status="STRATEGIC_EVIDENCE_NOT_AUTHORISED",
            evidence_authorisation=authorisation,
            strategic_indication=None,
            delivery_feasibility=None,
            delivery_appraisal=None,
            preferred_architecture=None,
            rationale=authorisation.rationale,
        )

    assessments = build_reviewed_strategic_assessments(
        reviews
    )

    values = {
        item.dimension: item.boolean_value
        for item in assessments
    }

    if (
        set(values) != set(STRATEGIC_DIMENSIONS)
        or any(type(value) is not bool
               for value in values.values())
    ):

        raise ValueError(
            "Authorised strategic dimensions are unresolved."
        )

    intervention = (
        authorisation.pipeline.assessment.intervention
    )

    indication = intervention.primary_intervention

    feasibility = assess_strategic_delivery(
        StrategicDeliveryAssessment(
            incumbent_changeable=values[
                "incumbent_changeable"
            ],
            transformation_economics_viable=values[
                "transformation_economics_viable"
            ],
            time_to_value_acceptable=values[
                "time_to_value_acceptable"
            ],
        )
    )

    if indication == "INSUFFICIENT_EVIDENCE":

        return StrategicBoardDecision(
            status="STRATEGIC_INTERVENTION_UNRESOLVED",
            evidence_authorisation=authorisation,
            strategic_indication=indication,
            delivery_feasibility=feasibility,
            delivery_appraisal=None,
            preferred_architecture=None,
            rationale=(
                "Strategic dimensions are resolved but "
                "no supported intervention rule has been "
                "established. Delivery preference withheld."
            ),
        )

    options = tuple(options)
    investments = tuple(investments)

    for option in options:

        if not isinstance(option, StrategicDeliveryOption):
            raise ValueError("Invalid delivery option.")

        if option.architecture != DeliveryArchitecture.TRANSFORM:
            continue

        constraints = (
            (
                "execution_feasibility",
                "incumbent_changeable",
            ),
            (
                "economic_viability",
                "transformation_economics_viable",
            ),
            (
                "time_to_value",
                "time_to_value_acceptable",
            ),
        )

        for criterion, dimension in constraints:

            if (
                not values[dimension]
                and getattr(option, criterion) is not False
            ):

                return StrategicBoardDecision(
                    status="DELIVERY_EVIDENCE_INCONSISTENT",
                    evidence_authorisation=authorisation,
                    strategic_indication=indication,
                    delivery_feasibility=feasibility,
                    delivery_appraisal=None,
                    preferred_architecture=None,
                    rationale=(
                        "Incumbent delivery option does not "
                        "reflect contradicted strategic "
                        f"evidence: {dimension}."
                    ),
                )

    appraisal = appraise_strategic_delivery(
        options,
        investments,
    )

    preferred = None

    if (
        appraisal.status
        == AppraisalStatus.ECONOMIC_PREFERENCE_ESTABLISHED
    ):

        preferred = appraisal.preferred_architecture

        status = "CONDITIONAL_DELIVERY_PREFERENCE"

    else:

        status = appraisal.status.value

    return StrategicBoardDecision(
        status=status,
        evidence_authorisation=authorisation,
        strategic_indication=indication,
        delivery_feasibility=feasibility,
        delivery_appraisal=appraisal,
        preferred_architecture=preferred,
        rationale=(
            appraisal.rationale
            + " Strategic intervention classification "
            "does not constitute investment approval."
        ),
    )
