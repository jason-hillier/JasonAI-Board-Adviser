"""Deterministic source passage tests."""

import pytest

from strategic_evidence_assessment import (
    StrategicSourceDocument,
)

from strategic_source_passages import (
    register_source_passages,
    resolve_source_passage,
)


SOURCE = StrategicSourceDocument(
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
)


def test_sentence_registration():

    passages = register_source_passages((SOURCE,))

    assert len(passages) == 2


def test_exact_source_excerpts():

    for passage in register_source_passages((SOURCE,)):

        assert passage.excerpt == SOURCE.content[
            passage.start_offset:passage.end_offset
        ]


def test_deterministic_registration():

    assert (
        register_source_passages((SOURCE,))
        == register_source_passages((SOURCE,))
    )


def test_unique_passage_identifiers():

    passages = register_source_passages((SOURCE,))

    assert len({
        passage.passage_id for passage in passages
    }) == len(passages)


def test_original_capitalisation_preserved():

    passages = register_source_passages((SOURCE,))

    assert (
        "the company's strategic proposition"
        in passages[0].excerpt
    )


def test_exact_second_passage():

    passages = register_source_passages((SOURCE,))

    assert passages[1].excerpt == (
        "The assessment identifies a 24-month opportunity "
        "window for establishing competitive digital "
        "origination capabilities."
    )


def test_resolve_original_source_reference():

    passage = register_source_passages((SOURCE,))[0]

    reference = resolve_source_passage(
        passage.passage_id,
        (SOURCE,),
    )

    assert reference.source_id == SOURCE.source_id
    assert reference.excerpt == passage.excerpt


def test_unknown_identifier_rejected():

    with pytest.raises(ValueError, match="Unknown"):
        resolve_source_passage(
            "fabricated-passage",
            (SOURCE,),
        )


def test_modified_source_invalidates_identifier():

    passage = register_source_passages((SOURCE,))[0]

    modified = StrategicSourceDocument(
        source_id=SOURCE.source_id,
        content=SOURCE.content + " Additional evidence.",
    )

    with pytest.raises(ValueError, match="altered"):
        resolve_source_passage(
            passage.passage_id,
            (modified,),
        )


def test_duplicate_source_rejected():

    with pytest.raises(ValueError, match="Duplicate"):
        register_source_passages((SOURCE, SOURCE))


def test_missing_sources_rejected():

    with pytest.raises(ValueError, match="required"):
        register_source_passages(())


def test_invalid_source_rejected():

    with pytest.raises(ValueError, match="Invalid"):
        register_source_passages(("invalid",))


def test_unicode_and_whitespace_preserved():

    source = StrategicSourceDocument(
        source_id="FINANCE-001",
        content="  Investment is £25 million.  Returns are uncertain.  ",
    )

    passages = register_source_passages((source,))

    assert len(passages) == 2

    assert passages[0].excerpt == "Investment is £25 million."
    assert passages[1].excerpt == "Returns are uncertain."

    for passage in passages:

        assert passage.excerpt == source.content[
            passage.start_offset:passage.end_offset
        ]


def test_identical_text_different_sources():

    other = StrategicSourceDocument(
        source_id="MARKET-002",
        content=SOURCE.content,
    )

    passages = register_source_passages((SOURCE, other))

    assert len({
        passage.passage_id for passage in passages
    }) == 4


def test_repeated_sentences_have_distinct_identifiers():

    source = StrategicSourceDocument(
        source_id="REPEATED",
        content="Evidence confirmed. Evidence confirmed.",
    )

    passages = register_source_passages((source,))

    assert len(passages) == 2
    assert passages[0].excerpt == passages[1].excerpt
    assert passages[0].passage_id != passages[1].passage_id
