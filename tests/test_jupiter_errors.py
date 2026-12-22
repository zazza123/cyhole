"""Every Jupiter endpoint reports an HTTP error the same way, and reads the answers as the API sends them."""

import json
from pathlib import Path

import pytest
import requests

from cyhole.core.exception import CyholeRateLimitError
from cyhole.jupiter import Jupiter
from cyhole.jupiter.exception import JupiterApiTierError, JupiterException, JupiterRateLimitError

ENDPOINTS = [
    pytest.param("get_price", (["address"],), id = "price"),
    pytest.param("get_token_search", ("address",), id = "token-search"),
    pytest.param("get_token_tag", ("verified",), id = "token-tag"),
    pytest.param("get_token_category", ("toporganicscore", "5m"), id = "token-category"),
    pytest.param("get_token_recent", (), id = "token-recent"),
]
SAVED = Path(__file__).parent / "resources" / "mock" / "jupiter" / "get_token_search.json"
TOKEN = json.loads(SAVED.read_text(encoding = "utf-8"))["tokens"][0]


def answer(status: int, content: object) -> requests.Response:
    response = requests.Response()
    response.status_code = status
    response.url = "https://lite-api.jup.ag/"
    response._content = json.dumps(content).encode()
    return response


def http_error(status: int) -> requests.HTTPError:
    return requests.HTTPError(f"{status} error", response = answer(status, {"message": "refused"}))


async def call(mode: str, method: str, arguments: tuple):
    if mode == "sync":
        return getattr(Jupiter().client, method)(*arguments)
    async with Jupiter().async_client as client:
        return await getattr(client, method)(*arguments)


def replace_api(mocker, **behaviour):
    mocker.patch("cyhole.core.client.APIClient.api", **behaviour)
    mocker.patch("cyhole.core.client.AsyncAPIClient.api", **behaviour)


@pytest.mark.asyncio
@pytest.mark.parametrize("mode", ["sync", "async"])
@pytest.mark.parametrize(("method", "arguments"), ENDPOINTS)
async def test_a_rate_limit_is_told_apart(mocker, mode, method, arguments):
    replace_api(mocker, side_effect = http_error(429))
    with pytest.raises(JupiterRateLimitError) as caught:
        await call(mode, method, arguments)
    assert isinstance(caught.value, CyholeRateLimitError)
    assert caught.value.status_code == 429


@pytest.mark.asyncio
@pytest.mark.parametrize("mode", ["sync", "async"])
@pytest.mark.parametrize(("method", "arguments"), ENDPOINTS)
async def test_another_error_is_a_jupiter_exception(mocker, mode, method, arguments):
    replace_api(mocker, side_effect = http_error(503))
    with pytest.raises(JupiterException, match = "refused") as caught:
        await call(mode, method, arguments)
    assert caught.value.status_code == 503


@pytest.mark.parametrize("status", [429, 503])
def test_code_that_catches_the_http_error_keeps_working(mocker, status):
    replace_api(mocker, side_effect = http_error(status))
    with pytest.raises(requests.HTTPError) as caught:
        Jupiter().client.get_price(["address"])
    assert caught.value.response.status_code == status


def test_an_error_that_is_not_an_answer_is_not_an_http_error():
    assert not issubclass(JupiterApiTierError, requests.HTTPError)


@pytest.mark.asyncio
@pytest.mark.parametrize("mode", ["sync", "async"])
@pytest.mark.parametrize(("method", "arguments"), ENDPOINTS[1:])
async def test_tokens_are_read_from_the_list_the_api_sends(mocker, mode, method, arguments):
    replace_api(mocker, return_value = answer(200, [TOKEN]))
    response = await call(mode, method, arguments)
    assert [token.id for token in response.tokens] == [TOKEN["id"]]
