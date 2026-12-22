"""Tests for the release tag check run before anything is published."""

import pytest

from scripts import check_release_tag as release
from scripts.check_release_tag import check_release_tag


@pytest.mark.parametrize(
    ("tag", "prerelease"),
    [
        ("0.4.1", False),
        ("1.12.3", False),
        ("0.5.0rc1", True),
        ("0.5.0a1", True),
        ("0.5.0b2", True),
    ],
)
def test_a_well_formed_tag_that_agrees_with_the_flag_passes(tag, prerelease):
    assert check_release_tag(tag, prerelease=prerelease) == []


@pytest.mark.parametrize(
    "tag", ["0.5", "0.5.0-rc.1", "0.5.0.post1", "0.5.0rc", "release-0.5.0", "0.5.0\n", "vv0.5.0"]
)
def test_a_malformed_tag_is_refused(tag):
    [problem] = check_release_tag(tag, prerelease=False)
    assert "is not <major>.<minor>.<patch>" in problem


def test_a_tag_with_a_v_is_refused():
    [problem] = check_release_tag("v0.5.0", prerelease=False)
    assert "0.5.0" in problem and "without 'v'" in problem


def test_the_old_alpha_format_is_refused():
    assert check_release_tag("0.0.1-alpha-0", prerelease=True)


def test_a_release_candidate_published_as_final_is_refused():
    [problem] = check_release_tag("0.5.0rc1", prerelease=False)
    assert "tick 'Set as a pre-release'" in problem


def test_a_final_version_published_as_prerelease_is_refused():
    [problem] = check_release_tag("0.5.0", prerelease=True)
    assert "untick 'Set as a pre-release'" in problem


def test_main_reads_the_environment(capsys):
    assert release.main({"TAG": "0.5.0rc1", "PRERELEASE": "true"}) == 0
    assert "0.5.0rc1" in capsys.readouterr().out
    assert release.main({"TAG": "0.5.0rc1", "PRERELEASE": "false"}) == 1
    assert capsys.readouterr().out.startswith("::error::")


def test_main_exits_2_without_a_tag(capsys):
    assert release.main({"PRERELEASE": "false"}) == 2
    assert "TAG" in capsys.readouterr().err
