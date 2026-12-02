"""Governed two-pass strategic evidence extraction."""

from dataclasses import dataclass

from strategic_passage_extractor import (
    build_passage_index,
    extract_passage_evidence,
)

from strategic_evidence_admissibility import (
    StrategicEvidenceCandidate,
)


@dataclass(frozen=True)
class ReconciledEvidenceResult:

    candidates: tuple
    primary_candidate_count: int
    recovered_candidate_count: int
    registered_passage_count: int
    primary_covered_passages: tuple
    covered_passages: tuple
    unresolved_passages: tuple

    @property
    def complete(self):

        return not self.unresolved_passages

    @property
    def coverage_percentage(self):

        if not self.registered_passage_count:
            return 0.0

        return round(
            len(self.covered_passages)
            / self.registered_passage_count
            * 100,
            2,
        )


def candidate_identity(candidate):

    return (
        candidate.dimension,
        candidate.reference.source_id,
        candidate.reference.excerpt,
    )


def validate_candidates(candidates, index):

    candidates = tuple(candidates)

    references = {
        (passage.source_id, passage.excerpt)
        for passage in index.values()
    }

    seen = set()

    for candidate in candidates:

        if not isinstance(
            candidate,
            StrategicEvidenceCandidate,
        ):
            raise ValueError("Invalid evidence candidate.")

        reference = (
            candidate.reference.source_id,
            candidate.reference.excerpt,
        )

        if reference not in references:
            raise ValueError(
                "Candidate references an unregistered passage."
            )

        identity = candidate_identity(candidate)

        if identity in seen:
            raise ValueError("Duplicate evidence candidate.")

        seen.add(identity)

    return candidates


def covered_passages(candidates, index):

    references = {
        (
            candidate.reference.source_id,
            candidate.reference.excerpt,
        )
        for candidate in candidates
    }

    return tuple(
        alias
        for alias, passage in index.items()
        if (passage.source_id, passage.excerpt)
        in references
    )


def reconcile_strategic_evidence(
    sources,
    client=None,
    model="llama3.1:latest",
    extractor=None,
):

    sources = tuple(sources)

    index = build_passage_index(sources)

    if not index:
        raise ValueError("No registered source passages.")

    references = [
        (passage.source_id, passage.excerpt)
        for passage in index.values()
    ]

    if len(references) != len(set(references)):
        raise ValueError(
            "Ambiguous repeated source passages."
        )

    if extractor is None:
        extractor = extract_passage_evidence

    primary = validate_candidates(
        extractor(
            sources,
            client=client,
            model=model,
        ),
        index,
    )

    primary_coverage = covered_passages(
        primary,
        index,
    )

    missing = set(index) - set(primary_coverage)

    combined = {
        candidate_identity(candidate): candidate
        for candidate in primary
    }

    recovered_count = 0

    for source in sources:

        omitted = {
            index[alias].excerpt
            for alias in missing
            if index[alias].source_id
            == source.source_id
        }

        if not omitted:
            continue

        local_index = build_passage_index((source,))

        secondary = validate_candidates(
            extractor(
                (source,),
                client=client,
                model=model,
            ),
            local_index,
        )

        for candidate in secondary:

            if candidate.reference.excerpt not in omitted:
                continue

            identity = candidate_identity(candidate)

            if identity not in combined:

                combined[identity] = candidate

                recovered_count += 1

    candidates = tuple(combined.values())

    final_coverage = covered_passages(
        candidates,
        index,
    )

    unresolved = tuple(
        index[alias]
        for alias in index
        if alias not in final_coverage
    )

    return ReconciledEvidenceResult(
        candidates=candidates,
        primary_candidate_count=len(primary),
        recovered_candidate_count=recovered_count,
        registered_passage_count=len(index),
        primary_covered_passages=primary_coverage,
        covered_passages=final_coverage,
        unresolved_passages=unresolved,
    )
