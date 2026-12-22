"""The headers of an interaction reach both of its clients, which send them."""

import pytest

from cyhole.dex_screener import DexScreener
from cyhole.gecko import Gecko
from cyhole.helius import Helius
from cyhole.rugcheck import Rugcheck


@pytest.mark.parametrize(
    "interaction",
    [
        pytest.param(DexScreener(headers = {"X-Test": "1"}), id = "dex-screener"),
        pytest.param(Gecko(headers = {"X-Test": "1"}), id = "gecko"),
        pytest.param(Helius(api_key = "key", headers = {"X-Test": "1"}), id = "helius"),
        pytest.param(Rugcheck(headers = {"X-Test": "1"}), id = "rugcheck"),
    ],
)
def test_the_headers_given_to_an_interaction_reach_its_clients(interaction):
    assert interaction.client.headers["X-Test"] == "1"
    assert interaction.async_client.headers["X-Test"] == "1"


def test_rugcheck_sends_its_api_key():
    rugcheck = Rugcheck(api_key = "key", headers = {"X-Test": "1"})
    expected = {"X-Test": "1", "Authorization": "Bearer key"}
    assert rugcheck.client.headers == expected
    assert rugcheck.async_client.headers == expected
