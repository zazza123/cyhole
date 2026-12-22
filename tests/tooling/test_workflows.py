"""Security policy every GitHub Actions workflow in this repository follows."""

import re
from pathlib import Path

import pytest
import yaml

from scripts.changelog_label import CHANGELOG_LABELS

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
TRUSTED_OWNERS = {"actions", "github", "pypa"}
SHA_RE = re.compile(r"[0-9a-f]{40}")


def load(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def triggers(workflow):
    # PyYAML follows YAML 1.1 and reads the bare key `on` as the boolean True.
    return workflow.get("on", workflow.get(True))


def steps(workflow):
    for job in workflow["jobs"].values():
        yield from job.get("steps", [])


def test_there_are_workflows_to_check():
    assert WORKFLOWS


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda path: path.name)
def test_a_workflow_grants_no_permission_by_default(path):
    assert load(path)["permissions"] == {}


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda path: path.name)
def test_third_party_actions_are_pinned_by_commit_sha(path):
    for step in steps(load(path)):
        uses = step.get("uses")
        if uses is None or uses.startswith("./"):
            continue
        action, _, ref = uses.partition("@")
        if action.split("/")[0] not in TRUSTED_OWNERS:
            assert SHA_RE.fullmatch(ref), f"{path.name}: pin {action} by commit SHA"


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda path: path.name)
def test_no_workflow_runs_on_pull_request_target(path):
    # It runs with write access on a stranger's pull request, and GitHub does
    # not start it on a public repository unless the owner opts in.
    assert "pull_request_target" not in triggers(load(path))


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda path: path.name)
def test_run_steps_never_interpolate_expressions(path):
    for step in steps(load(path)):
        assert "${{" not in step.get("run", ""), f"{path.name}: pass values to run: through env:"


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda path: path.name)
def test_every_job_on_a_runner_has_a_time_limit(path):
    # Without one a step that hangs holds its job until GitHub's limit of six hours.
    for name, job in load(path)["jobs"].items():
        if "uses" in job:
            # A job that calls a workflow takes the limits of that workflow's jobs.
            continue
        limit = job.get("timeout-minutes")
        assert isinstance(limit, int), f"{path.name}: give the job {name} timeout-minutes"
        assert limit <= 30, f"{path.name}: {name} may hang for {limit} minutes"


def test_dependabot_never_raises_the_declared_lower_bounds():
    # The floors in pyproject.toml are a promise to users and are checked by the
    # `lowest` CI job, which would keep passing on silently raised values.
    config = load(ROOT / ".github" / "dependabot.yml")
    uv = next(update for update in config["updates"] if update["package-ecosystem"] == "uv")
    assert uv.get("versioning-strategy") == "widen"


def test_the_compatibility_run_reports_a_suite_that_hangs():
    # The step must end before the job does: a job stopped by its own time limit
    # runs no further step, so no report would be written.
    job = load(ROOT / ".github" / "workflows" / "compat.yml")["jobs"]["newest"]
    suite = next(step for step in job["steps"] if "pytest" in step.get("run", ""))
    assert suite["timeout-minutes"] < job["timeout-minutes"]


def test_the_required_check_waits_for_every_other_job():
    # A job left out of `needs` could fail without blocking a pull request.
    jobs = load(ROOT / ".github" / "workflows" / "execute-tests.yml")["jobs"]
    assert set(jobs["ci-success"]["needs"]) == set(jobs) - {"ci-success"}


def test_the_coverage_report_follows_the_workflow_that_measures_it():
    # `workflow_run` finds a workflow by name: renaming one alone stops the report.
    workflows = ROOT / ".github" / "workflows"
    listened = triggers(load(workflows / "publish-smokeshow.yml"))["workflow_run"]["workflows"]
    assert listened == [load(workflows / "execute-tests.yml")["name"]]


def test_only_a_published_release_reaches_pypi():
    # `created` fires for a draft that becomes a release without a review, and a
    # run started by hand is a rehearsal: it must stop before the upload.
    workflow = load(ROOT / ".github" / "workflows" / "publish-version.yml")
    assert triggers(workflow) == {"release": {"types": ["published"]}, "workflow_dispatch": None}
    jobs = workflow["jobs"]
    uploads = [
        name
        for name, job in jobs.items()
        if any("gh-action-pypi-publish" in step.get("uses", "") for step in job.get("steps", []))
    ]
    assert uploads == ["pypi"]
    assert jobs["pypi"]["if"] == "${{ github.event_name == 'release' }}"
    assert jobs["pypi"]["environment"]["name"] == "pypi"


def test_a_release_is_verified_and_tested_before_it_is_built():
    jobs = load(ROOT / ".github" / "workflows" / "publish-version.yml")["jobs"]
    assert jobs["ci"]["uses"] == "./.github/workflows/execute-tests.yml"
    assert [jobs[name].get("needs") for name in ("verify", "ci", "build", "pypi")] == [
        None,
        "verify",
        "ci",
        "build",
    ]
    # A job that can publish holds nothing else, and no other job can publish.
    assert [name for name, job in jobs.items() if "id-token" in job["permissions"]] == ["pypi"]


def test_the_release_notes_know_every_changelog_label():
    config = load(ROOT / ".github" / "release-drafter.yml")
    named = {category.get("when", {}).get("label") for category in config["categories"]}
    # Maintenance is the section without a label: it takes whatever is left.
    assert set(CHANGELOG_LABELS.values()) - named == {"changelog:maintenance"}
    assert {"breaking", "skip-changelog"} <= named


def test_the_drafted_tag_is_the_version_alone():
    config = load(ROOT / ".github" / "release-drafter.yml")
    assert config["tag-template"] == config["name-template"] == "$RESOLVED_VERSION"
