# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Contributing

`CONTRIBUTING.md` is the source of truth for process — issues, labels, branches, commits, pull requests, merging and releases. This file covers how the library is built. Opening an issue, creating a branch, opening or merging a pull request, triaging and releasing follow the `cyhole-contributing-workflow` skill; every commit follows the `cyhole-git-commit-convention` skill.

## Coding agents

`AGENTS.md` sends other coding agents, such as Codex, to this file: keep the rules here and never copy them there. The skills in `.claude/skills/` are linked one by one from `.agents/skills/`, where other agents look for them: a new skill needs a new link (`ln -s ../../.claude/skills/<name> .agents/skills/<name>`), and `tests/tooling/test_agent_files.py` checks it.

## Commands

```sh
# Install for development (runtime + test + docs dependencies, from uv.lock)
uv sync

# Run all tests
uv run pytest

# Run single test file
uv run pytest tests/test_jupiter.py

# Run single test
uv run pytest tests/test_jupiter.py::TestJupiter::test_get_price_sync

# Run tests with coverage
uv run coverage run -m pytest

# Lint
uv run ruff check src/cyhole tests scripts

# Check the types
uv run pyright
uv run mypy tests/typing_usage.py

# Build the documentation
uv run zensical build --strict
```

## Test Configuration

Tests run without any configuration: `load_config()` falls back to `tests/test.default.ini`, which mocks every response. To call the live APIs, copy it to `tests/test.ini` (not committed), fill in API keys and toggle `mock_response` flags. When `mock_response = True`, tests load JSON fixtures from `tests/resources/mock/{interaction}/` instead of calling live APIs.

## Architecture

**cyhole** wraps crypto APIs (Birdeye, Jupiter, Solscan) as *Interactions*. Each Interaction exposes both sync and async clients.

### Core layer (`src/cyhole/core/`)

- `interaction.py`: Base `Interaction` class. Owns `client` (sync) and `async_client` (async). Has `api_return_model()` helper that dispatches to the right client based on `sync: bool`.
- `client.py`: `APIClient` (uses `requests`) and `AsyncAPIClient` (uses `aiohttp`, context-manager required for async). Both implement `api(type, url, ...)` → `requests.Response`.
- `param.py`: `CyholeParam` (base `Enum`), `RequestType` (GET/POST).
- `exception.py`: `CyholeException` base + specific errors.

### Interaction modules (`src/cyhole/{name}/`)

Required files per interaction: `__init__.py`, `client.py`, `exception.py`, `interaction.py`, `param.py`, `schema.py`.

**Call flow for every endpoint:**

```
user → interaction.client.get_foo()        # sync
     → interaction._get_foo(sync=True)     # private method on Interaction subclass
     → client.api(GET, url, ...)           # APIClient
     → FooResponse(**response.json())      # pydantic model

user → async with interaction.async_client as c: await c.get_foo()   # async
     → interaction._get_foo(sync=False)    # returns Coroutine
     → async_client.api(GET, url, ...)     # AsyncAPIClient
     → FooResponse(**response.json())
```

**Naming conventions:**

| Artifact | Convention |
|---|---|
| Private method on Interaction | `_get_endpoint_name` |
| Public method on sync client | `get_endpoint_name` |
| Public method on async client | `async get_endpoint_name` |
| Response schema | `GetEndpointNameResponse` |
| POST body schema | `PostEndpointNameBody` |
| Param enum | `{Name}ParamName` |
| Exception base | `{Name}Exception` |

**Clients** are annotated and receive the headers: `self.client: FooClient = FooClient(self, headers = self.headers)`, and the same for `async_client`. Without the annotation mypy sees the base client, which has no endpoint; without the headers the API key is never sent.

**Overload pattern** — every private method requires two `@overload` declarations:

```python
@overload
def _get_foo(self, sync: Literal[True]) -> FooResponse: ...
@overload
def _get_foo(self, sync: Literal[False]) -> Coroutine[None, None, FooResponse]: ...
def _get_foo(self, sync: bool) -> FooResponse | Coroutine[None, None, FooResponse]:
    return self.api_return_model(sync, RequestType.GET.value, url, FooResponse, ...)
```

**Always use `api_return_model`** for the dispatch — never write the manual `if sync: ... else: async def async_request(): ...` ladder inside `interaction.py`. The helper takes `(sync, type, url, response_model, *args, **kwargs)` and forwards every keyword argument to `client.api()` (so `params=`, `json=`, `headers=` all work). The manual ladder is permitted only when the response is not a single Pydantic model (rare).

### Tests (`tests/`)

- `config.py` + `test.default.ini`: central config loader (`load_config()`) and `MockerManager` for JSON fixture handling.
- Each interaction has `test_{name}.py`. Tests group into classes; each endpoint needs `_sync` and `_async` variants.
- Sync mock: `mocker.patch("cyhole.core.client.APIClient.api", return_value=mock_response)`
- Async mock: `mocker.patch("cyhole.core.client.AsyncAPIClient.api", return_value=mock_response)`
- Mock JSON files live in `tests/resources/mock/{name}/{endpointMethodName}_{info}.json`.

## Coding Standards

- Python 3.12+. All code fully typed. Use `list`/`dict`/`str | None` — not `List`/`Dict`/`Optional`.
- All classes, methods, and functions need docstrings with `Parameters`, `Returns`, `Raises` sections (Google style, read by mkdocstrings).
- For `pydantic.BaseModel` subclasses (response/body schemas, sub-schemas), use the `Attributes:` section to document fields — **not** `Parameters:`. Griffe (mkdocstrings' parser) matches `Parameters:` against the function/`__init__` signature and raises "Parameter X does not appear in the function signature" on pydantic classes, which `tests/tooling/test_docstrings.py` refuses.
- Operators surrounded by spaces: `x = 1`, not `x=1`.
- **If an endpoint takes more than ~3 meaningful inputs, define a Pydantic model and accept it as a single argument** instead of enumerating every param on the method signature. For POST endpoints name it `Post{EndpointName}Body` (the historical name) and pass it via `json = body.model_dump(exclude_none = True)`. For GET endpoints with many filters name it `Get{EndpointName}Query` and pass its `model_dump(exclude_none = True)` (or its fields) as `params`. This applies even when the API doesn't have a "body" — the goal is keeping the method signature usable. Example: `GetV3TokenListQuery` (57 filters) on Birdeye.

### Functional descriptions are mandatory

`cyhole` is a **library consumed by end-users** as their central interface to crypto APIs. Users rely on docstrings (rendered into the documentation site) to understand what each endpoint does without reading the upstream API docs. Two surfaces require special care:

- **Endpoint methods** (private `_{verb}_{name}` on the `Interaction` class, plus public `{verb}_{name}` on sync and async clients): the docstring MUST open with a one-or-two-sentence functional description explaining *what the endpoint returns, what it is useful for, and any important caveats* — not just restate the method name. The `Parameters` section must describe each parameter's meaning, units, defaults, and any valid-value enum it must come from.
- **Schema classes** (response models, POST body models, sub-schemas in `schema.py`): every class needs a docstring saying what it represents, and every documented field needs a description covering its meaning, units, and the condition under which it is `None` (for optional fields).

If a function or schema lacks a functional description, the change is not complete.

## Verification before completion

These checks are mandatory before declaring any task done. Run them and fix anything they surface — do not commit or open a PR with outstanding warnings.

- **After any code change in `src/`**: run `uv run ruff check src/cyhole tests scripts`, `uv run pyright` and `uv run mypy tests/typing_usage.py`, and resolve every reported issue. The package ships its types (`py.typed`), so a wrong annotation reaches the users' own type checkers.
- **After any docs change** (anything in `docs/public/`, `zensical.toml`, or any docstring referenced by mkdocstrings — i.e. virtually every change in `src/cyhole/`): run `uv run zensical build --strict` and `uv run pytest tests/tooling`. The strict build refuses broken links, cross-references and missing modules. It only prints docstring mistakes, so the tests are what refuses those, and pages missing from the navigation.

## Scaling patterns for large interactions

When an Interaction grows large enough that the default flat layout becomes unwieldy, apply these patterns. They are project-wide standards, not Birdeye-specific.

### Consolidate single/multiple endpoint pairs

When the upstream API exposes a sibling pair such as `.../single` and `.../multiple` whose only delta is input cardinality (single address vs list of addresses) and the response shape, expose them as **one** cyhole method with a polymorphic argument:

```python
@overload
def _get_v3_token_meta_data(self, sync: Literal[True], address: str) -> GetV3TokenMetaDataResponse: ...

@overload
def _get_v3_token_meta_data(self, sync: Literal[True], address: list[str]) -> GetV3TokenMetaDataMultipleResponse: ...
# ...same for sync: Literal[False] returning Coroutine[..., ...]

def _get_v3_token_meta_data(self, sync: bool, address: str | list[str]) -> ...:
    if isinstance(address, str):
        url = self.url_api_public + "v3/token/meta-data/single"
        params, response_model = {"address": address}, GetV3TokenMetaDataResponse
    else:
        url = self.url_api_public + "v3/token/meta-data/multiple"
        params, response_model = {"list_address": ",".join(address)}, GetV3TokenMetaDataMultipleResponse
    return self.api_return_model(sync, RequestType.GET.value, url, response_model, params = params)
```

The Pydantic response schemas stay distinct (one `Single` + one `Multiple` model per concept) because the payload shapes differ. A last pair of overloads takes the union (`address: str | list[str]`) and returns the union of the responses, for each value of `sync`: the clients pass such an argument on. Mirror the same overload pattern on the sync/async client methods so callers get a narrowed return type.

Apply this even when the two endpoints use different HTTP verbs (e.g. GET single + POST batch — see `_get_token_holder` on Birdeye, which routes to GET `/defi/v3/token/holder` when `wallets=None` and POST `/token/v1/holder/batch` when `wallets=list[str]`).

### Schema sub-package when `schema.py` gets big

When the per-interaction `schema.py` grows hard to navigate (large endpoint surface, many sub-models), split it into a `schema/` sub-package with one file per logical domain and re-export every public name from `schema/__init__.py`:

```
src/cyhole/{name}/schema/
├── __init__.py          # re-exports every public name; existing imports keep working
├── token_list.py
├── token_stats.py
├── holder.py
└── …
```

The `__init__.py` must re-export everything so existing imports like `from cyhole.{name}.schema import GetFooResponse` continue to work without any caller change.

Apply this when `schema.py` reaches ~10 KB or hosts schemas for multiple distinct API domains; do it as a standalone `REF:` commit (no behavior change) before the commits that add the new endpoints.

The same split applies to tests when a single `test_{name}.py` becomes unwieldy: split into per-domain `test_{name}_<domain>.py` files. Mock fixtures may be organised into subfolders under `tests/resources/mock/{name}/<domain>/`.

## Adding a New Interaction

1. Create `src/cyhole/{name}/` with 6 required files.
2. Add `{name}` section to `tests/test.default.ini` with `mock_response` and `mock_folder`.
3. Extend `tests/config.py` for the new interaction.
4. Create `tests/test_{name}.py` and `tests/resources/mock/{name}/` fixture folder.
5. Create `docs/public/interactions/{name}/` with 6 markdown files.
6. Register in `zensical.toml`, in the *Interactions* list of `nav`.
7. Add `interaction:{name}` to `.github/labels.yml` and to the *Interaction* menu of every form in `.github/ISSUE_TEMPLATE/`.
