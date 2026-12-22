"""Every coding agent must find the same instructions and the same skills."""

import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / ".claude" / "skills"
SHARED = ROOT / ".agents" / "skills"
NAMES = sorted(path.parent.name for path in SKILLS.glob("*/SKILL.md"))


def test_there_are_skills_to_check():
    assert NAMES


def test_agents_md_sends_to_the_instructions_instead_of_copying_them():
    text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert "CLAUDE.md" in text and "CONTRIBUTING.md" in text and ".claude/skills/" in text
    assert len(text.splitlines()) < 40, "the rules live in CLAUDE.md and CONTRIBUTING.md"


def test_the_shared_folder_offers_every_skill_and_nothing_else():
    # A link left behind by a removed skill would fail here too.
    offered = sorted(path.name for path in SHARED.iterdir() if path.name != ".DS_Store")
    assert offered == NAMES


@pytest.mark.parametrize("name", NAMES)
def test_a_shared_skill_is_a_link_to_the_only_copy(name):
    link = SHARED / name
    assert link.is_symlink(), f"make .agents/skills/{name} a link, not a copy"
    assert not link.readlink().is_absolute(), "an absolute link breaks on every other machine"
    assert link.resolve() == (SKILLS / name).resolve()


@pytest.mark.parametrize("name", NAMES)
def test_a_skill_follows_the_open_format(name):
    # https://agentskills.io/specification: other agents are stricter than Claude Code.
    text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
    header = yaml.safe_load(text.split("---\n")[1])
    assert header["name"] == name
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) and len(name) <= 64
    assert 0 < len(header["description"]) <= 1024
