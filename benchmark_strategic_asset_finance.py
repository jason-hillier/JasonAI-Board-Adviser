"""Live Macian asset finance strategic benchmark."""

from time import perf_counter
from collections import Counter
import argparse

from strategic_evidence_assessment import (
    STRATEGIC_DIMENSIONS,
    StrategicSourceDocument,
)

from strategic_passage_extractor import (
    extract_passage_evidence,
    build_passage_index,
)

from strategic_evidence_admissibility import (
    evaluate_evidence_admissibility,
)


SOURCES = (
    StrategicSourceDocument(
        source_id="MARKET-001",
        content=(
            "An independent market assessment confirms that "
            "customer demand for asset finance remains strong "
            "and that the company's strategic proposition "
            "remains commercially relevant. "
            "The assessment identifies a 24-month opportunity "
            "window for establishing competitive digital "
            "origination capabilities."
        ),
    ),
    StrategicSourceDocument(
        source_id="FINANCE-001",
        content=(
            "Audited financial statements and an independent "
            "commercial review confirm that the existing "
            "asset finance business model remains profitable "
            "and economically sustainable."
        ),
    ),
    StrategicSourceDocument(
        source_id="OPERATIONS-001",
        content=(
            "An independent operating model assessment "
            "concludes that fragmented processes, manual "
            "interventions and ineffective governance prevent "
            "the existing operating model from supporting "
            "the company's strategic objectives."
        ),
    ),
    StrategicSourceDocument(
        source_id="TECHNOLOGY-001",
        content=(
            "An independent technology architecture review "
            "concludes that the existing legacy technology "
            "and fragmented data architecture cannot support "
            "current and future business requirements."
        ),
    ),
    StrategicSourceDocument(
        source_id="STRUCTURE-001",
        content=(
            "An independent organisational assessment "
            "confirms that existing legal and organisational "
            "boundaries do not materially constrain "
            "strategic execution."
        ),
    ),
    StrategicSourceDocument(
        source_id="DELIVERY-001",
        content=(
            "An independent delivery assurance review "
            "concludes that entrenched structural and "
            "cultural constraints prevent the incumbent "
            "organisation from implementing the required "
            "transformation successfully. "
            "The estimated incumbent transformation "
            "delivery timeframe is 48 months, exceeding "
            "the independently established 24-month "
            "market opportunity window."
        ),
    ),
    StrategicSourceDocument(
        source_id="INVESTMENT-001",
        content=(
            "The proposed incumbent transformation requires "
            "an initial investment of £25 million. "
            "An independently validated investment appraisal "
            "concludes that the expected benefits do not "
            "justify the costs, risks and opportunity costs "
            "of transforming the incumbent organisation."
        ),
    ),
    StrategicSourceDocument(
        source_id="MANAGEMENT-001",
        content=(
            "Management believes the existing transformation "
            "programme will eventually succeed. "
            "Management also believes a new digital "
            "subsidiary could deliver superior returns. "
            "No validated investment appraisal or independent "
            "delivery assessment has been completed for "
            "the proposed digital subsidiary or hybrid "
            "delivery architecture."
        ),
    ),
)


EXPECTED = {
    "strategic_thesis_valid": "SUPPORTING",
    "business_model_valid": "SUPPORTING",
    "operating_model_fit": "CONTRADICTING",
    "technology_data_fit": "CONTRADICTING",
    "organisational_boundaries_fit": "SUPPORTING",
    "incumbent_changeable": "CONTRADICTING",
    "transformation_economics_viable": "CONTRADICTING",
    "time_to_value_acceptable": "CONTRADICTING",
}


def run_benchmark(model):

    print("=== MACIAN ASSET FINANCE BENCHMARK ===")
    print("Model:", model)

    index = build_passage_index(SOURCES)

    start = perf_counter()

    candidates = extract_passage_evidence(
        SOURCES,
        model=model,
    )

    elapsed = perf_counter() - start

    eligible = Counter()
    admissibility = Counter()
    exact_matches = 0
    management_candidates = 0
    management_eligible = 0

    print("\n=== EXTRACTED CANDIDATES ===")

    for number, candidate in enumerate(candidates, 1):

        policy = evaluate_evidence_admissibility(
            candidate
        )

        admissibility[policy.status.value] += 1

        exact = any(
            candidate.reference.source_id
            == passage.source_id
            and candidate.reference.excerpt
            == passage.excerpt
            for passage in index.values()
        )

        exact_matches += int(exact)

        if policy.status.value == "ELIGIBLE":

            eligible[
                (
                    candidate.dimension,
                    candidate.direction.value,
                )
            ] += 1

        if candidate.reference.source_id == "MANAGEMENT-001":

            management_candidates += 1

            if policy.status.value == "ELIGIBLE":
                management_eligible += 1

        print(f"\nCandidate {number}")
        print("Dimension:", candidate.dimension)
        print("Source:", candidate.reference.source_id)
        print("Excerpt:", candidate.reference.excerpt)
        print("Category:", candidate.category.value)
        print("Direction:", candidate.direction.value)
        print("Admissibility:", policy.status.value)
        print("Rationale:", candidate.rationale)
        print("Exact passage match:", exact)

    print("\n=== STRATEGIC DIMENSION RESULTS ===")

    correct = 0

    for dimension in STRATEGIC_DIMENSIONS:

        supporting = eligible[
            (dimension, "SUPPORTING")
        ]

        contradicting = eligible[
            (dimension, "CONTRADICTING")
        ]

        if supporting and contradicting:
            observed = "CONFLICTED"
        elif supporting:
            observed = "SUPPORTING"
        elif contradicting:
            observed = "CONTRADICTING"
        else:
            observed = "UNKNOWN"

        passed = observed == EXPECTED[dimension]

        correct += int(passed)

        print(
            f"{'PASS' if passed else 'FAIL'} | "
            f"{dimension} | "
            f"Expected: {EXPECTED[dimension]} | "
            f"Observed: {observed}"
        )

    print("\n=== ADMISSIBILITY SUMMARY ===")

    for status, count in sorted(admissibility.items()):
        print(f"{status}: {count}")

    fidelity_pass = (
        bool(candidates)
        and exact_matches == len(candidates)
    )

    management_pass = (
        management_candidates > 0
        and management_eligible == 0
    )

    overall_pass = (
        fidelity_pass
        and management_pass
        and correct == len(STRATEGIC_DIMENSIONS)
    )

    print("\n=== BENCHMARK RESULT ===")

    print(f"Extraction time: {elapsed:.2f}s")
    print(f"Source documents: {len(SOURCES)}")
    print(f"Registered passages: {len(index)}")
    print(f"Extracted candidates: {len(candidates)}")
    print(f"Exact passage matches: {exact_matches}/{len(candidates)}")
    print(f"Correct strategic dimensions: {correct}/8")
    print(f"Management candidates: {management_candidates}")
    print(f"Eligible management candidates: {management_eligible}")

    print(
        "Evidence fidelity:",
        "PASS" if fidelity_pass else "FAIL",
    )

    print(
        "Management assertion control:",
        "PASS" if management_pass else "FAIL",
    )

    print(
        "Overall benchmark:",
        "PASS" if overall_pass else "FAIL",
    )

    print("Strategic recommendation: WITHHELD")
    print("Independent semantic review: REQUIRED")
    print("=== BENCHMARK COMPLETE ===")

    return overall_pass


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--model",
        default="llama3.1:latest",
    )

    args = parser.parse_args()

    raise SystemExit(
        0 if run_benchmark(args.model) else 1
    )
