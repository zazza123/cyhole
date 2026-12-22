# Pull Requests

Every change reaches `main` through a pull request that starts from an issue. How to name the branch, write the commits and the title, which checks run and how a pull request is merged are described in the [contributing guide](https://github.com/zazza123/cyhole/blob/main/CONTRIBUTING.md#pull-requests) of the repository, so that there is only one place to keep up to date.

## From an Issue to a Release

```mermaid
flowchart TB
    issue["Issue"] --> branch["Branch<br/>type/issue-slug"]
    branch --> pr["Pull request"]
    pr --> checks{"Checks<br/>green?"}
    checks -- "no" --> fix["Fix and push"]
    fix --> checks
    checks -- "yes" --> merge["Merge into main"]
    merge --> docs["Documentation<br/>published"]
    merge --> draft["Draft release<br/>updated"]
    draft --> publish["Maintainer publishes<br/>the release"]
    publish --> pypi["Tests, build<br/>and PyPI"]
```

The documentation follows `main`, so it can describe changes that are not released yet. A fix of a typo from a fork does not need an issue.

## Related Documentation

- [Testing](testing.md): how tests and mock responses are managed.
- [New Interaction](new-interaction.md): full guide for contributing a new `Interaction`.
- [Bugs & Improvements](bugs-improvements.md): how to report bugs or propose improvements.
