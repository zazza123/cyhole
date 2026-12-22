"""Tests for the changelog label derived from a pull request title."""

import io
import json

import pytest

from scripts import changelog_label as changelog
from scripts.changelog_label import CHANGELOG_LABELS, LabelChange, changelog_label, label_changes
from scripts.check_pr_conventions import COMMIT_CODES
from scripts.derive_issue_labels import LABELS_FILE, load_label_names


@pytest.mark.parametrize(
    ("title", "label"),
    [
        ("ADD: Helius priority fees (#12)", "changelog:feature"),
        ("UPD: Stream guidance chunks (#13)", "changelog:feature"),
        ("FIX: Keep the guidance when streaming (#14)", "changelog:fix"),
        ("SEC: Refuse oversized judge prompts (#15)", "changelog:security"),
        ("DOC: Fix a typo in the testing page", "changelog:docs"),
        ("DEL: Remove the legacy verdict alias (#16)", "changelog:maintenance"),
        ("REF: Extract the span helper (#17)", "changelog:maintenance"),
        ("TST: Pin streaming behaviour (#18)", "changelog:maintenance"),
        ("STY: Reformat (#19)", "changelog:maintenance"),
        ("CFG: Take the version from the tag (#20)", "changelog:maintenance"),
        ("DEP: Bump the python group with 3 updates", "changelog:maintenance"),
        ("MRG: Bring main into the release branch (#21)", "changelog:maintenance"),
    ],
)
def test_the_title_code_decides_the_label(title, label):
    assert changelog_label(title) == label


@pytest.mark.parametrize("title", ["WIP: halfway", "Bump x", "add: lower case", "ADD:no space", ""])
def test_titles_without_a_known_code_get_no_label(title):
    assert changelog_label(title) is None


def test_every_commit_code_has_a_label():
    assert set(CHANGELOG_LABELS) == set(COMMIT_CODES)


def test_every_changelog_label_exists():
    labels = load_label_names(LABELS_FILE.read_text(encoding="utf-8"))
    assert set(CHANGELOG_LABELS.values()) <= labels


RELEASED = "2026-08-07T16:36:32Z"


def pull_request(number, title, *labels, merged="2026-12-22T10:00:00Z"):
    return {
        "number": number,
        "title": title,
        "mergedAt": merged,
        "labels": [{"name": name} for name in labels],
    }


def test_a_merged_pull_request_gets_the_label_of_its_title():
    [change] = label_changes([pull_request(47, "FIX: Repair (#37)", "area:ci")], since=RELEASED)
    assert change == LabelChange(47, add="changelog:fix", remove=())


def test_the_label_follows_a_title_that_changed():
    pulls = [pull_request(47, "FIX: Repair (#37)", "changelog:feature", "changelog:fix")]
    [change] = label_changes(pulls, since=RELEASED)
    assert change == LabelChange(47, add=None, remove=("changelog:feature",))


def test_a_pull_request_already_labelled_is_left_alone():
    pulls = [pull_request(47, "FIX: Repair (#37)", "changelog:fix", "breaking")]
    assert label_changes(pulls, since=RELEASED) == []


def test_a_label_set_by_hand_stays_when_the_title_has_no_code():
    # Pull requests merged before the convention are labelled by the maintainer.
    pulls = [pull_request(23, "Core: keep API keys out of errors", "changelog:security")]
    assert label_changes(pulls, since=RELEASED) == []


def test_pull_requests_of_an_earlier_release_are_left_alone():
    pulls = [pull_request(15, "FIX: Social schema", merged="2026-05-25T10:00:00Z")]
    assert label_changes(pulls, since=RELEASED) == []


def test_main_prints_the_arguments_of_each_change(capsys):
    pulls = [
        pull_request(47, "FIX: Repair (#37)", "changelog:docs"),
        pull_request(50, "ADD: Contribution guide (#40)"),
        pull_request(51, "ADD: Check the conventions (#41)", "changelog:feature"),
    ]
    assert changelog.main({"SINCE": RELEASED}, io.StringIO(json.dumps(pulls))) == 0
    assert capsys.readouterr().out == (
        "47 --add-label changelog:fix --remove-label changelog:docs\n"
        "50 --add-label changelog:feature\n"
    )


def test_without_a_release_every_pull_request_counts(capsys):
    pulls = [pull_request(1, "ADD: Jupiter", merged="2024-07-07T10:00:00Z")]
    assert changelog.main({}, io.StringIO(json.dumps(pulls))) == 0
    assert capsys.readouterr().out == "1 --add-label changelog:feature\n"
