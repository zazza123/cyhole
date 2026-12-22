"""Every docstring can be read by the parser that writes the API reference.

``zensical build --strict`` prints these mistakes but does not fail on them, so
this test does. The usual one is ``Parameters:`` on a pydantic model, whose
fields belong under ``Attributes:``.
"""

import logging

import griffe


def docstrings(obj):
    if obj.docstring:
        yield obj.docstring
    for member in obj.members.values():
        if not member.is_alias:
            yield from docstrings(member)


def test_every_docstring_is_understood_by_the_api_reference(caplog):
    package = griffe.load("cyhole", search_paths = ["src"], docstring_parser = "google")
    with caplog.at_level(logging.WARNING, logger = "griffe"):
        parsed = [docstring.parsed for docstring in docstrings(package)]
    assert len(parsed) > 1000
    assert [record.getMessage() for record in caplog.records if record.levelno >= logging.WARNING] == []
