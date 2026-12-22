"""
The saved responses are real answers, trimmed. These tests give their bytes to the clients as they
are, with no pass through the models first, so an answer that a schema cannot read fails here.
"""

from pathlib import Path

import pytest
import requests
from pydantic import ValidationError

from cyhole.dex_screener import DexScreener
from cyhole.jupiter.schema import GetSwapBuildParams
from cyhole.rugcheck import Rugcheck

SAVED = Path(__file__).parent / "resources" / "mock"


@pytest.fixture(params = ["sync", "async"])
def ask(request, mocker):
    """Call an endpoint of `interaction` whose answer has the body given."""

    async def _ask(interaction, body: str | bytes, method: str, *arguments):
        answer = requests.Response()
        answer.status_code = 200
        answer._content = body if isinstance(body, bytes) else (SAVED / body).read_bytes()
        if request.param == "sync":
            mocker.patch("cyhole.core.client.APIClient.api", return_value = answer)
            return getattr(interaction.client, method)(*arguments)
        mocker.patch("cyhole.core.client.AsyncAPIClient.api", return_value = answer)
        async with interaction.async_client as client:
            return await getattr(client, method)(*arguments)

    return _ask


@pytest.mark.asyncio
async def test_orders_come_with_the_boosts_of_the_token(ask):
    response = await ask(DexScreener(), "dex_screener/getOrders_default.json", "get_orders", "solana", "address")
    assert len(response.orders) == 2
    assert response.orders[0].payment_timestamp > 0
    assert len(response.boosts) == 2
    assert response.boosts[0].id and response.boosts[0].amount > 0


@pytest.mark.asyncio
async def test_a_token_without_boosts_has_an_empty_list(ask):
    response = await ask(DexScreener(), b'{"orders": [], "boosts": []}', "get_orders", "solana", "address")
    assert response.orders == [] and response.boosts == []


@pytest.mark.asyncio
async def test_top_boosts_have_only_the_total(ask):
    response = await ask(DexScreener(), "dex_screener/getTokenBoostsTop_default.json", "get_token_boosts_top")
    assert response.root[0].total_amount > 0


@pytest.mark.asyncio
async def test_report_keeps_the_decimals_of_the_locked_liquidity(ask):
    report = await ask(Rugcheck(), "rugcheck/getTokenReport_default.json", "get_token_report", "address")
    assert report.creator is None
    assert not report.markets[0].lp.lp_locked_pct.is_integer()
    assert len(report.top_holders) == 2


@pytest.mark.asyncio
async def test_report_of_a_token_with_authorities_and_no_market_data(ask):
    report = await ask(Rugcheck(), "rugcheck/getTokenReport_stablecoin.json", "get_token_report", "address")
    assert report.markets is None and report.top_holders is None and report.file_meta is None
    assert report.mint_authority.lamports > 0
    assert isinstance(report.token.mint_authority, str)


@pytest.mark.asyncio
async def test_insider_networks_tell_what_they_still_hold(ask):
    networks = await ask(Rugcheck(), "rugcheck/getTokenInsidersNetworks_default.json", "get_token_insiders_networks", "address")
    assert networks.root[0].current_holding > 0


@pytest.mark.asyncio
async def test_analytics_have_the_liquidity_pulled(ask):
    analytics = await ask(Rugcheck(), "rugcheck/getStatsAnalytics_default.json", "get_stats_analytics")
    assert analytics.rug_liquidity_pulled_usd > 0
    assert analytics.rug_pull_count_by_market and analytics.rug_liquidity_pulled_by_market_usd


@pytest.mark.asyncio
@pytest.mark.parametrize(("body", "message"), [(b"", None), (b'{"message": "back soon"}', "back soon")])
async def test_maintenance_answers_nothing_when_there_is_none(ask, body, message):
    assert (await ask(Rugcheck(), body, "get_maintenance")).message == message


@pytest.mark.asyncio
async def test_the_event_of_a_new_token_has_a_numeric_code(ask):
    tokens = await ask(Rugcheck(), "rugcheck/getStatsNewTokens_event.json", "get_stats_new_tokens")
    assert tokens.root[0].events[0].event == 0


def test_a_swap_build_needs_the_taker():
    with pytest.raises(ValidationError, match = "taker"):
        GetSwapBuildParams(input_token = "a", output_token = "b", amount = 1)  # pyright: ignore[reportCallIssue]
