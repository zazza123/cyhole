Closes #

## What changes



## Gates run

Tick only what you actually ran. See CONTRIBUTING.md, "Development setup".

- [ ] `uv run ruff check src/cyhole tests scripts`
- [ ] `uv run pyright` and `uv run mypy tests/typing_usage.py`
- [ ] `uv run pytest`
- [ ] `uv run zensical build --strict` — docs or docstrings changed

## Definition of done

- [ ] dead code found in the files I touched was removed in a separate `DEL:` commit — or none found
- [ ] `docs/public/` updated per the `cyhole-writing-documentation` skill — or not required, because:
- [ ] no API key in the code, the tests or the saved responses
- [ ] this is a breaking change (the maintainer adds the `breaking` label)
