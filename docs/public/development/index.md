---
title: Development
---

# :octicons-code-24: - Development

This section is intended to all developers who want to contribute to the project by:

- fixing one or more bugs
- improving the library
- creating a new `Interaction`

Depending on the scope, different actions should be taken into consideration.

Since you are reading this section, it could mean that you want to contribute to the project by improving the library, for this reason I want to say... **Thank You**!

## Coding Agents

Developers using [Claude Code](https://claude.ai/code) can take advantage of the project skills that enforce library conventions automatically:

| Skill | Purpose |
|-------|---------|
| `cyhole-git-commit-convention` | Enforces the `CODE: Title` commit message format on every commit. Use during the development phase whenever creating a git commit. |
| `cyhole-contributing-workflow` | Guides issues, branches, pull requests, merging and releases as described in the contributing guide. |
| `cyhole-interaction-creation` | Lists every step to add a new `Interaction`. |
| `cyhole-interaction-update` | Lists every step to change an existing `Interaction`. |
| `cyhole-writing-documentation` | Enforces documentation structure and style conventions. Use whenever new functionality is added or existing behaviour changes. |

These skills are available inside the `.claude/skills/` folder of the repository and are loaded automatically by Claude Code when working in this project.

Other coding agents, such as Codex, find the same skills in `.agents/skills/` and the same instructions through the `AGENTS.md` file in the root folder.

The rules to follow are collected in the [contributing guide](https://github.com/zazza123/cyhole/blob/main/CONTRIBUTING.md) of the repository. The pages below explain how the library is developed.

<div class="grid cards" markdown>

-   :material-new-box:{ .lg .middle } **New `Interaction`**

    ---

    Extend the library by implementing an `Interaction`.

    [:octicons-arrow-right-24: Reference](new-interaction.md)

-   :material-bug:{ .lg .middle } **Bug & Improvements**

    ---

    Correct a bug or improve the library by proposing new ideas.

    [:octicons-arrow-right-24: Reference](bugs-improvements.md)

-   :material-test-tube:{ .lg .middle } **Testing**

    ---

    Understand how the tests are managed inside the library.

    [:octicons-arrow-right-24: Reference](testing.md)

-   :material-source-pull:{ .lg .middle } **Pull Requests**

    ---

    Prepare your code to be merged.

    [:octicons-arrow-right-24: Reference](pull-requests.md)

</div>

## Latest Library Version

To use locally the latest version of the library not yet released:

- clone or fork the repository
- navigate to the `root` folder of the library
- to work on the library, run the command `uv sync`: it creates the environment in `.venv` with all the development tools (see [Testing](testing.md))
- to use the library from another project, activate the `python` environment of that project and run the command `pip install -e .`

By using these commands, you will have the latest `cyhole` version of the library on the desired environment.

!!! note
    The **latest** version is under development, and for this reason it could be unstable or having bugs.
