"""Governed strategic intervention benchmark."""

import pytest

from strategic_evidence_assessment import (
    STRATEGIC_DIMENSIONS,
    StrategicSourceDocument,
    StrategicEvidenceReference,
)

from strategic_evidence_admissibility import (
    StrategicEvidenceCandidate,
    EvidenceCategory,
    EvidenceDirection,
)

from strategic_evidence_review import (
    StrategicEvidenceReview,
    EvidenceReviewDecision,
)

from strategic_evidence_governed_pipeline import (
    evaluate_complete_strategic_evidence,
)


EVIDENCE = {
    "strategic_thesis_valid": (
        "Independent market analysis confirms sustained "
        "customer demand and competitive relevance.",
        "Independent market analysis confirms that the "
        "existing strategic proposition is no longer relevant.",
    ),
    "business_model_valid": (
        "Audited commercial analysis confirms sustainable "
        "positive margins and recurring profitable revenue.",
        "Independent commercial analysis confirms that "
        "the business model cannot generate sustainable "
        "positive operating cash flows.",
    ),
    "operating_model_fit": (
        "An independent operating model review confirms "
        "that processes, capabilities and governance "
        "support strategic objectives.",
        "An independent operating model review confirms "
        "that fragmented processes and governance "
        "prevent delivery of strategic objectives.",
    ),
    "technology_data_fit": (
        "Independent architecture assessment confirms "
        "that technology and data capabilities meet "
        "current and future business requirements.",
        "Independent architecture assessment confirms "
        "that obsolete technology and inadequate data "
        "capabilities cannot support business requirements.",
    ),
    "organisational_boundaries_fit": (
        "Independent structural assessment confirms "
        "that existing organisational boundaries "
        "support strategic execution.",
        "Independent structural assessment confirms "
        "that existing organisational boundaries "
        "materially obstruct strategic execution.",
    ),
    "incumbent_changeable": (
        "Independent delivery assessment confirms "
        "that the incumbent has the capabilities "
        "and organisational capacity to implement change.",
        "Independent delivery assessment confirms "
        "that entrenched structural and cultural "
        "constraints prevent the incumbent implementing "
        "the required change.",
    ),
    "transformation_economics_viable": (
        "Validated investment appraisal confirms "
        "that expected transformation benefits justify "
        "costs, risks and opportunity costs.",
        "Validated investment appraisal confirms "
        "that incumbent transformation costs and risks "
        "materially exceed expected benefits.",
    ),
    "time_to_value_acceptable": (
        "Independent delivery analysis confirms "
        "that strategic benefits can be realised "
        "within the market opportunity window.",
        "Independent delivery analysis confirms "
        "that incumbent transformation cannot realise "
        "benefits before the market opportunity expires.",
    ),
}


SCENARIOS = (
    (
        "OPTIMISE",
        (),
    ),
    (
        "MODERNISE",
        ("technology_data_fit",),
    ),
    (
        "REDESIGN",
        ("operating_model_fit",),
    ),
    (
        "RECONFIGURE",
        ("organisational_boundaries_fit",),
    ),
    (
        "REINVENT",
        ("business_model_valid",),
    ),
    (
        "REFOUND",
        (
            "operating_model_fit",
            "technology_data_fit",
            "incumbent_changeable",
            "transformation_economics_viable",
            "time_to_value_acceptable",
        ),
    ),
)


def build_scenario(failed_dimensions):

    candidates = []
    reviews = []
    sources = []

    for dimension in STRATEGIC_DIMENSIONS:

        failed = dimension in failed_dimensions

        excerpt = EVIDENCE[dimension][int(failed)]

        source = StrategicSourceDocument(
            source_id=f"BENCHMARK-{dimension}",
            content=excerpt,
        )

        candidate = StrategicEvidenceCandidate(
            dimension=dimension,
            reference=StrategicEvidenceReference(
                source_id=source.source_id,
                excerpt=excerpt,
            ),
            category=EvidenceCategory.DOCUMENTED_FACT,
            direction=(
                EvidenceDirection.CONTRADICTING
                if failed
                else EvidenceDirection.SUPPORTING
            ),
            materially_relevant=True,
            rationale="Controlled strategic benchmark.",
        )

        review = StrategicEvidenceReview(
            candidate=candidate,
            reviewer_id="BENCHMARK-REVIEWER",
            decision=EvidenceReviewDecision.ACCEPTED,
            relevance_confirmed=True,
            credibility_confirmed=True,
            direction_confirmed=True,
            rationale="Simulated benchmark review.",
        )

        candidates.append(candidate)
        reviews.append(review)
        sources.append(source)

    return tuple(candidates), tuple(reviews), tuple(sources)


@pytest.mark.parametrize(
    "expected,failed_dimensions",
    SCENARIOS,
    ids=[scenario[0] for scenario in SCENARIOS],
)
def test_governed_strategic_intervention(
    expected, failed_dimensions
):

    result = evaluate_complete_strategic_evidence(
        *build_scenario(failed_dimensions),
        confidence="MEDIUM",
    )

    assert result.authorised
    assert result.completeness.complete
    assert result.assessment.verification.verified
    assert result.assessment.sufficiency.sufficient

    assert (
        result.assessment.intervention.primary_intervention
        == expected
    )


def test_unsubstantiated_investment_proposal():

    source = StrategicSourceDocument(
        source_id="BOARD-PROPOSAL-001",
        content=(
            "Management proposes investing £10 million "
            "in a new digital platform. No ROI analysis "
            "or independent market assessment has "
            "been completed."
        ),
    )

    result = evaluate_complete_strategic_evidence(
        (),
        (),
        (source,),
        confidence="LOW",
    )

    assert not result.authorised
    assert result.status == "INSUFFICIENT_EVIDENCE"
    assert result.assessment.intervention is None


def test_incomplete_modernisation_evidence_blocks():

    candidates, reviews, sources = build_scenario(
        ("technology_data_fit",)
    )

    result = evaluate_complete_strategic_evidence(
        candidates,
        reviews[:-1],
        sources,
    )

    assert not result.authorised
    assert result.status == "INCOMPLETE_EVIDENCE_REVIEW"
    assert result.assessment is None


def test_conflicting_business_model_evidence_blocks():

    candidates, reviews, sources = build_scenario(())

    source = StrategicSourceDocument(
        source_id="CONFLICTING-COMMERCIAL-ASSESSMENT",
        content=EVIDENCE["business_model_valid"][1],
    )

    opposing = StrategicEvidenceCandidate(
        dimension="business_model_valid",
        reference=StrategicEvidenceReference(
            source_id=source.source_id,
            excerpt=source.content,
        ),
        category=EvidenceCategory.DOCUMENTED_FACT,
        direction=EvidenceDirection.CONTRADICTING,
        materially_relevant=True,
        rationale="Conflicting commercial evidence.",
    )

    review = StrategicEvidenceReview(
        candidate=opposing,
        reviewer_id="BENCHMARK-REVIEWER",
        decision=EvidenceReviewDecision.ACCEPTED,
        relevance_confirmed=True,
        credibility_confirmed=True,
        direction_confirmed=True,
        rationale="Simulated conflicting evidence review.",
    )

    result = evaluate_complete_strategic_evidence(
        candidates + (opposing,),
        reviews + (review,),
        sources + (source,),
    )

    assert not result.authorised
    assert result.status == "INSUFFICIENT_EVIDENCE"
    assert result.assessment.intervention is None

    assert (
        "business_model_valid"
        in result.assessment.sufficiency.conflicted_dimensions
    )
