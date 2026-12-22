"""Find the changelog labels that merged pull requests are missing.

release-drafter groups the release notes by label, and the commit code in the title
decides the label (CONTRIBUTING.md, "Versioning and releases"). The title is the
source of truth: any other ``changelog:`` label is replaced. A title without a known
code decides nothing, so a label set by hand stays.

Called by ``.github/workflows/release-drafter.yml`` on every push to main. It looks at
every pull request merged since the last release, not only at the newest, so a run that
was cancelled or failed is made up for by the next one.

Input: on standard input, the JSON of ``gh pr list --json number,title,labels,mergedAt``;
the ``SINCE`` environment variable, when the last release was published (empty when there
is none). Output: for each pull request to change, its number and the arguments of
``gh pr edit``, one per line. Exit code: 0.
"""

from __future__ import annotations

import json
import os
import re
import sys
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Any, TextIO

_MAINTENANCE = "changelog:maintenance"

CHANGELOG_LABELS: dict[str, str] = {
    "ADD": "changelog:feature",
    "UPD": "changelog:feature",
    "FIX": "changelog:fix",
    "SEC": "changelog:security",
    "DOC": "changelog:docs",
    "DEL": _MAINTENANCE,
    "REF": _MAINTENANCE,
    "TST": _MAINTENANCE,
    "STY": _MAINTENANCE,
    "CFG": _MAINTENANCE,
    "DEP": _MAINTENANCE,
    "MRG": _MAINTENANCE,
}
"""The changelog label for each commit code."""

_CODE_RE = re.compile(r"(?P<code>[A-Z]{3}): ")


def changelog_label(title: str) -> str | None:
    """Return the changelog label for a pull request title.

    Args:
        title: The pull request title.

    Returns:
        The label, or ``None`` when the title does not start with a known code.
    """
    match = _CODE_RE.match(title)
    return None if match is None else CHANGELOG_LABELS.get(match["code"])


@dataclass(frozen=True)
class LabelChange:
    """The labels to add to and remove from one pull request."""

    number: int
    add: str | None
    remove: tuple[str, ...]


def label_changes(pull_requests: Iterable[Mapping[str, Any]], *, since: str) -> list[LabelChange]:
    """Return what to change so that every label agrees with its title.

    Args:
        pull_requests: Merged pull requests, as ``gh pr list --json`` prints them.
        since: When the last release was published, in ISO 8601; empty for no release.

    Returns:
        One entry per pull request that needs a change.
    """
    changes = []
    for pull_request in pull_requests:
        merged = datetime.fromisoformat(pull_request["mergedAt"])
        if since and merged <= datetime.fromisoformat(since):
            continue
        label = changelog_label(pull_request["title"])
        if label is None:
            continue
        current = {entry["name"] for entry in pull_request["labels"]}
        wrong = sorted(n for n in current if n.startswith("changelog:") and n != label)
        if label in current and not wrong:
            continue
        missing = None if label in current else label
        changes.append(LabelChange(pull_request["number"], add=missing, remove=tuple(wrong)))
    return changes


def main(env: Mapping[str, str] | None = None, stdin: TextIO | None = None) -> int:
    """Print the label changes for the pull requests on standard input.

    Args:
        env: The environment to read; defaults to ``os.environ``.
        stdin: Where the pull requests are read from; defaults to ``sys.stdin``.

    Returns:
        Always 0.
    """
    env = os.environ if env is None else env
    pull_requests = json.load(sys.stdin if stdin is None else stdin)
    for change in label_changes(pull_requests, since=env.get("SINCE", "")):
        arguments = [str(change.number)]
        if change.add is not None:
            arguments += ["--add-label", change.add]
        for label in change.remove:
            arguments += ["--remove-label", label]
        print(*arguments)
    return 0


if __name__ == "__main__":
    sys.exit(main())
