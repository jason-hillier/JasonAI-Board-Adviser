"""Deterministic source passage registration."""

from dataclasses import dataclass
from hashlib import sha256
import json
import re

from strategic_evidence_assessment import (
    StrategicSourceDocument,
    StrategicEvidenceReference,
)


@dataclass(frozen=True)
class StrategicSourcePassage:
    passage_id: str
    source_id: str
    source_digest: str
    start_offset: int
    end_offset: int
    excerpt: str


def register_source_passages(sources):

    sources = tuple(sources)

    if not sources:
        raise ValueError("Source documents are required.")

    passages = []
    seen_sources = set()

    for source in sources:

        if not isinstance(source, StrategicSourceDocument):
            raise ValueError("Invalid source document.")

        if source.source_id in seen_sources:
            raise ValueError("Duplicate source document.")

        seen_sources.add(source.source_id)

        digest = sha256(
            source.content.encode("utf-8")
        ).hexdigest()

        boundaries = [0]

        boundaries.extend(
            match.end()
            for match in re.finditer(
                r"(?<=[.!?])\s+|\n\s*\n",
                source.content,
            )
        )

        boundaries.append(len(source.content))

        for start, end in zip(
            boundaries,
            boundaries[1:],
        ):

            raw = source.content[start:end]

            if not raw.strip():
                continue

            start += len(raw) - len(raw.lstrip())
            end -= len(raw) - len(raw.rstrip())

            excerpt = source.content[start:end]

            identity = json.dumps(
                [
                    source.source_id,
                    digest,
                    start,
                    end,
                ],
                ensure_ascii=False,
                separators=(",", ":"),
            )

            passage_id = sha256(
                identity.encode("utf-8")
            ).hexdigest()

            passages.append(
                StrategicSourcePassage(
                    passage_id=passage_id,
                    source_id=source.source_id,
                    source_digest=digest,
                    start_offset=start,
                    end_offset=end,
                    excerpt=excerpt,
                )
            )

    return tuple(passages)


def resolve_source_passage(passage_id, sources):

    if not isinstance(passage_id, str):
        raise ValueError("Invalid passage identifier.")

    for passage in register_source_passages(sources):

        if passage.passage_id == passage_id:

            return StrategicEvidenceReference(
                source_id=passage.source_id,
                excerpt=passage.excerpt,
            )

    raise ValueError("Unknown or altered source passage.")
