# Contributing to cyhole

Thanks for your interest in cyhole. This file is the single source of truth
for **how work moves forward** — from an idea to a released version. It covers
process; how the library is built is written elsewhere.

## Where things are written down

| Source | Answers |
|---|---|
| [`README.md`](README.md) and the [documentation](https://cyhole.andromedalabs.io/) | What cyhole is and how to use it |
| `CONTRIBUTING.md` | How work moves forward — this file |
| [`CLAUDE.md`](CLAUDE.md) | How the library is built: layers, naming, docstrings, testing |
| [New `Interaction`](docs/public/development/new-interaction.md) | How to add an API, with a worked example |
| [`.claude/skills/`](.claude/skills/) | How to carry out a procedure, step by step — written for coding agents, readable by anyone |
| [`AGENTS.md`](AGENTS.md) | Where coding agents other than Claude Code find all of the above |

When something is already written in one of the others, this file links to it
instead of copying it.

## Ways to contribute

- **Report a bug or propose a feature** — open an issue with one of the
  [forms](https://github.com/zazza123/cyhole/issues/new/choose).
- **Ask a question or float an idea** — use
  [Discussions](https://github.com/zazza123/cyhole/discussions).
- **Report a vulnerability** — privately, never in public. See
  [`SECURITY.md`](SECURITY.md).
- **Send a pull request** — read the rest of this file first. For anything
  beyond a small fix, open an issue first, so we agree on the approach before
  you write the code.

## Development setup

cyhole supports Python 3.12 and later and uses
[uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/zazza123/cyhole.git   # or your fork
cd cyhole
uv sync
```

The checks a pull request must pass — CI runs the same ones:

```bash
uv run ruff check src/cyhole tests scripts
uv run pyright
uv run mypy tests/typing_usage.py
uv run pytest
uv run zensical build --strict   # when documentation or docstrings changed
```

The tests need no API key and no internet access: they read the responses saved
in `tests/resources/mock/`. To call the real APIs, copy
`tests/test.default.ini` to `tests/test.ini`, which git ignores, and edit the
copy; [Testing](docs/public/development/testing.md) explains how. **Never commit an API
key**, and check that a response you saved does not contain one.

To preview the documentation site: `uv run zensical serve`.

## Issues

### Titles

Issue titles are **English prose with no prefix**:

```
✅  Jupiter returns no price for a token with no route
✅  CoinMarketCap interaction
❌  [Bug]: price broken
❌  FIX: missing price
```

`ADD:`, `FIX:` and the other codes are the vocabulary of commits and pull
requests. **An issue states what we want; a commit states what was done.**

Children of an epic prefix the epic's name with an em-dash —
`<Epic> — <description>` — and are attached to the epic as sub-issues.

### Opening one

Pick a form: **Bug**, **Feature**, or **Epic** (maintainers). Blank issues are
disabled. Do not add labels by hand: the form applies the `type:` label, and
your answers to its *Area* and *Interaction* menus become labels automatically.

### Labels

Issues are classified along independent axes. Only `type:` is mandatory.

| Axis | How many | Values |
|---|---|---|
| `type:` | exactly 1 on open issues | `feat` · `fix` · `refactor` · `docs` · `chore` · `epic` |
| `area:` | 0–N | `core` · `interactions` · `docs` · `ci` |
| `interaction:` | 0–N | `helius` · `gecko` · `dex-screener` · `rugcheck` · `birdeye` · `jupiter` · `solscan` |
| `priority:` | 0–1 | `high` · `low` — absent means normal |
| `status:` | 0–1 | `needs-triage` · `needs-info` · `blocked` |

**`area:` is where the code lives, and which documentation page to update:**

| `area:` | Code | Documentation |
|---|---|---|
| `core` | `src/cyhole/core/` | `docs/public/development/core/` |
| `interactions` | `src/cyhole/<name>/`, its tests and saved responses | `docs/public/interactions/<name>/` |
| `docs` | `docs/`, `zensical.toml`, docstrings | — |
| `ci` | `.github/`, `scripts/`, `tests/tooling/`, `pyproject.toml` | — |

**`interaction:` is which API is involved**, independently of `area:` — a page
of the documentation that describes a Birdeye endpoint wrongly is `area:docs` +
`interaction:birdeye`.

Outside the axes:

- `breaking` — a backwards-incompatible change; it drives the version number.
- `security` — a security-related change.
- `good first issue`, `help wanted` — for newcomers, and where help is welcome.
- `changelog:*`, `skip-changelog` — pull requests only; see
  [Versioning and releases](#versioning-and-releases).
- `dependencies`, `python`, `github-actions` — applied by Dependabot; leave
  them alone.

Rules:

1. **R1** — every open issue carries exactly one `type:`. The forms apply it;
   the pull request gate checks it on the linked issue.
2. **R2** — `area:` and `interaction:` are optional and may repeat.
3. **R3** — at most one `priority:`. Do not use `priority:high` to mean "I am
   doing this next".
4. **R4** — at most one `status:`. `needs-triage` is removed once triage is
   done.
5. **R5** — a new `interaction:` value is added together with the interaction,
   not before; a new `area:` only when a real second instance exists. No
   speculative labels.
6. **R6** — [`.github/labels.yml`](.github/labels.yml) is the canonical list
   and is synced automatically. A label that is not in that file does not
   exist.

### How a menu becomes a label

A form menu cannot apply a label: GitHub writes the answer into the issue body.
Every menu option starts with its label — `area:interactions — The API
connectors: endpoints, schemas and their tests` — and a workflow reads the body
and adds those labels.

**The body is the source of truth, and the workflow only ever adds.** Removing
a label by hand while the body still names it does not stick: the next edit of
the issue puts it back. To change an axis, do both: edit the answer in the body
(which adds the new label), then remove the old label by hand — that removal
sticks, because the body no longer names it.

### Triage

New issues arrive with `status:needs-triage`. A maintainer confirms `area:` and
`interaction:`, adds `priority:`, `good first issue` or `help wanted` when they
apply, and removes `status:needs-triage`.

When more information is needed, the issue gets a question and then, as the
last change, `status:needs-info`. Any later activity on the issue — an answer,
an edit, another label — moves it back to `status:needs-triage`; after 30 days
without any it is closed, and a comment with the missing details is enough to
have it reopened.

Response times are best effort: we aim to acknowledge bug reports within a
week. Feature requests get an answer, without a promised date.

## Branches

`main` is the only long-lived branch and is always releasable. Work starts from
`main` and returns to it.

With write access to this repository, branches are named

```
<type>/<issue>-<kebab-english-slug>
```

where `type` is `feat`, `fix`, `refactor`, `docs` or `chore` — the `type:`
labels minus `epic` — and the issue number is mandatory:

```
✅  feat/12-coinmarketcap-interaction
✅  fix/31-jupiter-empty-price
❌  sun-new-interaction    no type, no issue
❌  chore/bump-deps        no issue
```

Branches in forks can be named as you like.

Keep a branch current with `git rebase main`, not by merging `main` into it.

## Commits

A commit message is `CODE: Title`, followed by a body that explains what
changed and why:

```
FIX: Accept a Jupiter price response with no route

Jupiter returns null instead of a price when no route exists. The schema
required a number, so one such token made the whole request fail.
```

| Code | Use for | Code | Use for |
|---|---|---|---|
| `ADD` | new features, files, capabilities | `TST` | tests only |
| `UPD` | changes to existing behaviour | `STY` | formatting only |
| `FIX` | bug fixes | `CFG` | configuration, build, CI |
| `DEL` | removals, dead code | `SEC` | security fixes |
| `DOC` | documentation only | `DEP` | dependency changes |
| `REF` | restructuring, no behaviour change | `MRG` | an unavoidable merge |

The title is imperative and at most about 72 characters. One code per commit:
split work that spans several. The full convention, with a decision tree for
choosing the code, is the
[`cyhole-git-commit-convention`](.claude/skills/cyhole-git-commit-convention/SKILL.md) skill.
`WIP` commits never reach `main`.

Pull requests from forks are squash-merged, so there only the pull request
title has to follow the format.

## Pull requests

### Title

```
CODE: <English prose> (#issue)
```

`CODE` is one of the commit codes above. Work in progress is opened as a
**draft pull request**, never with a `WIP` title.

### What CI checks

A gate checks every pull request. What it checks depends on where the branch
lives:

| Check | Branch in this repository | Branch in a fork |
|---|---|---|
| Branch name `<type>/<issue>-<slug>` | ✅ | — |
| Title `CODE: prose` | ✅ | ✅ |
| `(#issue)` at the end of the title | required | required for `ADD`, `UPD`, `REF`, `SEC`; optional otherwise |
| The linked issue has exactly one `type:` label | ✅ | ✅ when an issue is linked |
| Every commit subject is `CODE: Title` | ✅ | — |

So a typo fix from a fork needs no issue — `DOC: Fix a typo in the testing
page` is enough — while a new feature starts from an issue where
the approach was agreed. Branch names and titles must be single-line printable
text.

Linting, the type checks, the test suite on every supported Python, a run against the oldest
dependency versions `pyproject.toml` allows, and the documentation build run in
CI too. All of them must be green before merging.

### The weekly compatibility run

Pull requests are tested on the versions in `uv.lock` and on the oldest ones
`pyproject.toml` allows. Once a week a third run
(`.github/workflows/compat.yml`) upgrades every dependency to the newest
version the ranges allow and runs the suite. That is what a new installation
gets, because cyhole sets no upper limit on its dependencies.

When the scheduled run fails it opens an issue titled **The weekly
compatibility run failed**, or adds a comment to that issue while it is open.
The issue lists the packages named in `pyproject.toml` that are newer than the
lockfile, and the tests that failed. To deal with it:

1. Reproduce the failure: `uv lock --upgrade-package <package>` for the
   package the failed tests point to, then `uv run pytest`.
2. Fix it in a pull request that also commits that change of `uv.lock`, as a
   `DEP:` commit, so that CI runs on the version that broke.
3. When the fault is the dependency's and not cyhole's, say so in the issue
   and exclude the broken version in `pyproject.toml` until it is fixed
   upstream.
4. Close the issue, and start the run by hand to see it pass (**Actions →
   Compatibility → Run workflow**). A run started by hand reports nothing.

### The template

Fill in the pull request template. It is not paperwork: it is the record of
what was verified — the checks you ran and the definition of done below.

### Contributions written with AI assistance

They are welcome, with any tool: [`AGENTS.md`](AGENTS.md) leads coding agents to
the same rules and skills. Whoever opens the pull request answers for it exactly as if
they had typed every line: they ran the checks, they understand the code, and
they respond to review. Pull requests that were generated and not verified are
closed.

## Review and merging

- The maintainer reviews every pull request from a fork; `CODEOWNERS` requests
  the review automatically.
- Pull requests from branches of this repository may be self-merged once CI is
  green.
- **Branch in this repository → merge commit.** Its message is the pull
  request's title and description, and the individual commits stay in the
  history — which is why every one of them must follow the convention.
  Dependabot's pull requests are no exception: their single commit is already
  `DEP: Bump …`.
- **Branch in a fork → squash merge.** Its message is the pull request title.
- Rebase merging is disabled, and merged branches are deleted automatically.

When a second maintainer joins, one approving review from a code owner becomes
required on every pull request.

## Definition of done

Two obligations apply to every piece of work.

**Dead code.** If a file you are touching contains dead code, remove it — the
perimeter is the files already in your diff — in a separate `DEL:` commit, so
the cleanup can be reviewed and reverted on its own. Open a `type:refactor`
issue instead when the cleanup is larger than the change, reaches other files,
or you are not certain the code is dead (anything public is part of the API).

**Documentation.** A change in behaviour updates the affected pages of `docs/`
in the same pull request; the `area:` label names the page. Docstrings are
written together with the code: the API reference is generated from them, and
users read it to learn what an endpoint returns. The rules are in
[`CLAUDE.md`](CLAUDE.md) and in the
[`cyhole-writing-documentation`](.claude/skills/cyhole-writing-documentation/SKILL.md)
skill.

## Adding an interaction

Support for a new API is the most likely large contribution, so its path is
written down:

1. **Request.** A `type:feat` issue with `area:interactions`, titled
   `<Name> interaction`, that links to the API's documentation and says whether
   it needs a key and has a free plan. There is no `interaction:` label for it
   yet (R5). Further requests for the same API are closed as duplicates of this
   one.
2. **Agreement.** The endpoints to cover first are agreed in the issue. A large
   API can arrive in several pull requests.
3. **Done when:**
   - `src/cyhole/<name>/` has its six files: `__init__.py`, `client.py`,
     `exception.py`, `interaction.py`, `param.py` and `schema.py`;
   - every endpoint has a synchronous and an asynchronous method, with a
     docstring that says what it returns and what it is useful for;
   - `tests/test_<name>.py` tests both, on responses saved in
     `tests/resources/mock/<name>/`, and `tests/config.py` and
     `tests/test.default.ini` have its section;
   - `docs/public/interactions/<name>/` has its six pages, listed in the `nav` of
     `zensical.toml`, and the tables of `README.md` and
     `docs/public/index.md` name it;
   - the `interaction:<name>` label is in `.github/labels.yml`, with an option
     in the *Interaction* menu of every issue form. A test fails if the two
     drift apart.

[New `Interaction`](docs/public/development/new-interaction.md) walks through an
example, and the
[`cyhole-interaction-creation`](.claude/skills/cyhole-interaction-creation/SKILL.md)
skill lists every step. Changes to an existing one follow
[`cyhole-interaction-update`](.claude/skills/cyhole-interaction-update/SKILL.md).

## Versioning and releases

cyhole follows [Semantic Versioning](https://semver.org/). While the version
is `0.x`:

- a backwards-incompatible change (label `breaking`) bumps the **minor**
  version: `0.1.x` → `0.2.0`;
- everything else bumps the **patch** version.

The version comes from the git tag; there is no version number to edit.

Release notes are drafted continuously. Every merged pull request becomes a
line, grouped by a `changelog:` label set automatically after the merge from the
code in its title: `ADD`/`UPD` → Features, `FIX` → Fixes, `SEC` → Security,
`DOC` → Documentation, anything else → Maintenance. Pull requests labelled
`breaking` are listed first. Add `skip-changelog` to leave a pull request out.

Releasing (maintainers):

1. Check that `main` is green, the `Release drafter` run of the last merge
   included: until it ends, the draft misses that pull request while the
   release would ship it. To try the pipeline first, start the `Publish`
   workflow by hand: it runs the tests and builds the package, and publishes
   nothing.
2. Review the draft release: reword lines for users, check that `breaking` is
   where it belongs, check the proposed version. A push to `main` writes the
   draft again, so reword it last.
3. **Publish** the release. Its tag (`0.5.0`, or `0.5.0rc1` marked as a
   pre-release, never `v0.5.0`) starts the pipeline: it verifies that the tag
   is on `main`, runs the full CI, builds and publishes to PyPI. Pushing a tag
   on its own does nothing. A version published on PyPI cannot be replaced, and
   its tag cannot be moved: a mistake is fixed by the next version.
4. Check that the pipeline is green and the PyPI page is right. If the pipeline
   refused the tag, nothing reached PyPI: delete the release on GitHub, leave the
   tag (tags cannot be deleted), and publish again with the right one.

The documentation is published on every push to `main`, so it can describe
changes that are not released yet.

Only the latest release receives fixes.

## Code of conduct

Participation in this project is governed by the
[Code of Conduct](CODE_OF_CONDUCT.md). By contributing, you agree to uphold it.
