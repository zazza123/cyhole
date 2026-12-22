"""
The saved responses are real answers, trimmed. These tests give their bytes to the clients as they
are, with no pass through the models first, so an answer that a schema cannot read fails here.
"""

from datetime import datetime
from pathlib import Path

import pytest
import requests
from pydantic import ValidationError

from cyhole.birdeye import Birdeye
from cyhole.birdeye.schema import PostTokenTransferBody
from cyhole.dex_screener import DexScreener
from cyhole.helius import Helius
from cyhole.helius.schema import AssetAttribute, PostGetAssetsByCreatorBody, PostGetTokenAccountsBody
from cyhole.jupiter import Jupiter
from cyhole.jupiter.schema import GetSwapBuildParams
from cyhole.rugcheck import Rugcheck
from cyhole.solscan import SolscanV2
from cyhole.solscan.v2.schema import GetTransactionActionsActivityDataTokenSwap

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


BIRDEYE = Birdeye(api_key = "key")


@pytest.mark.asyncio
async def test_a_token_list_tells_whether_there_is_more(ask):
    response = await ask(BIRDEYE, "birdeye/get_v3_token_list.json", "get_v3_token_list")
    assert len(response.data.items) == 2 and response.data.has_next is True


@pytest.mark.asyncio
async def test_a_token_list_can_spell_has_next_in_two_ways(ask):
    for name in (b"hasNext", b"has_next"):
        body = b'{"success": true, "data": {"items": [], "' + name + b'": true}}'
        response = await ask(BIRDEYE, body, "get_v3_token_list")
        assert response.data.has_next is True


@pytest.mark.asyncio
async def test_a_wallet_that_never_traded_has_no_average_price(ask):
    response = await ask(BIRDEYE, "birdeye/get_token_v1_holder_positions.json", "get_token_holder_positions", "address")
    traded, received = response.data
    assert traded.avg_buy_price and traded.first_trade_at
    assert received.avg_buy_price is None and received.first_trade_at is None


@pytest.mark.asyncio
async def test_a_tag_that_never_bought_has_no_average_price(ask):
    response = await ask(BIRDEYE, "birdeye/get_token_v1_holder_profile.json", "get_token_holder_profile", "address")
    assert any(tag.avg_buy_price is None for tag in response.data.tags)


@pytest.mark.asyncio
async def test_transfers_come_with_the_cursor_of_the_next_page(ask):
    body = PostTokenTransferBody(token_address = "address")
    response = await ask(BIRDEYE, "birdeye/post_token_v1_transfer.json", "post_token_transfer", body)
    assert response.data[0].flow is None and response.data[0].token_info is not None
    assert response.next_cursor == "cursor-of-the-next-page"


@pytest.mark.asyncio
async def test_a_transfer_on_an_evm_chain_has_no_token_accounts(ask):
    answer = b"""{"success": true, "data": [{"time": "2026-12-08T03:43:05Z", "unix_time": 1796701385,
        "block_number": 132775763, "tx_hash": "0xd7", "token_address": "0xee", "from_address": "0x6e",
        "to_address": "0x52", "amount": "273818605145013", "ui_amount": "0.000273818605145013",
        "decimals": 18, "action": "transfer", "flow": "out", "price": 1438.17, "value": 0.39}]}"""
    response = await ask(BIRDEYE, answer, "post_token_transfer", PostTokenTransferBody(token_address = "0xee"))
    transfer = response.data[0]
    assert transfer.token_info is None and transfer.from_token_account is None and transfer.to_token_account is None
    assert transfer.decimals == 18 and transfer.flow == "out"
    assert response.next_cursor is None


@pytest.mark.asyncio
async def test_a_swap_of_a_token_has_both_sides(ask):
    response = await ask(BIRDEYE, "birdeye/get_trades_token.json", "get_trades_token", "address")
    trade = response.data.items[0]
    assert trade.trade_type == "swap" and trade.side in ("buy", "sell")
    assert trade.trade_from and trade.trade_to and trade.base and trade.quote
    assert isinstance(trade.trade_from.amount, int) and trade.token_price and trade.pool_id
    assert trade.tokens is None


@pytest.mark.asyncio
@pytest.mark.parametrize("pool_or_token", ["token", "pair"])
async def test_added_liquidity_has_a_list_of_tokens_in_place_of_the_sides(ask, pool_or_token):
    response = await ask(BIRDEYE, f"birdeye/get_trades_{pool_or_token}_liquidity.json", f"get_trades_{pool_or_token}", "address")
    trade = response.data.items[0]
    assert trade.trade_type == "add"
    assert trade.trade_from is None and trade.trade_to is None
    assert [token.symbol for token in trade.tokens] and len(trade.tokens) == 2


@pytest.mark.asyncio
async def test_candles_of_a_pair_say_the_pair_once(ask):
    response = await ask(BIRDEYE, "birdeye/get_ohlcv_base_quote.json", "get_ohlcv_base_quote", "base", "quote", "1H", datetime(2026, 1, 1), datetime(2026, 1, 2))
    assert response.data.base_address and response.data.quote_address and response.data.type == "1H"
    assert response.data.items[0].base_volume > 0


@pytest.mark.asyncio
async def test_every_launchpad_describes_its_pool_in_its_own_way(ask):
    response = await ask(BIRDEYE, "birdeye/get_v3_token_meme_list.json", "get_v3_token_meme_list")
    pump, moonshot, meteora = (item.meme_info.pool for item in response.data.items)
    assert pump.token_total_supply and not pump.model_extra
    assert moonshot.real_sol_reserves is None and moonshot.model_extra["curve_amount"]
    assert meteora.model_extra["base_mint"]


@pytest.mark.asyncio
async def test_the_detail_of_a_meme_token_keeps_the_fields_of_its_launchpad(ask):
    response = await ask(BIRDEYE, "birdeye/get_v3_token_meme_detail_single.json", "get_v3_token_meme_detail_single", "address")
    assert response.data.meme_info.pool.model_extra["quote_reserve"]


@pytest.mark.asyncio
async def test_a_token_without_trades_has_no_volume(ask):
    response = await ask(BIRDEYE, "birdeye/get_price_volume_single_quiet.json", "get_price_volume_single", "address")
    assert response.data.price > 0
    assert response.data.volume_usd is None and response.data.volume_change_percent is None
    assert response.data.price_change_percent is None


@pytest.mark.asyncio
async def test_price_and_volume_of_many_tokens_are_by_address(ask):
    response = await ask(BIRDEYE, "birdeye/post_price_volume_multi.json", "post_price_volume_multi", ["address"])
    assert response.data["So11111111111111111111111111111111111111112"].price > 0


@pytest.mark.asyncio
@pytest.mark.parametrize("body", [b'{"success": true, "data": null}', b'{"success": true, "data": {}}'])
@pytest.mark.parametrize("method", [
    "get_price", "get_price_volume_single", "get_v3_token_meta_data", "get_v3_token_market_data"
])
async def test_a_token_birdeye_does_not_know_has_no_data(ask, method, body):
    response = await ask(BIRDEYE, body, method, "address")
    assert response.success and response.data is None


@pytest.mark.asyncio
@pytest.mark.parametrize("method", [
    "get_price_multiple", "get_v3_token_meta_data", "get_v3_token_market_data", "get_v3_token_trade_data", "post_price_volume_multi"
])
async def test_a_token_birdeye_does_not_know_is_null_among_the_others(ask, method):
    response = await ask(BIRDEYE, b'{"success": true, "data": {"address": null}}', method, ["address"])
    assert response.data == {"address": None}


@pytest.mark.asyncio
async def test_a_token_birdeye_does_not_know_has_an_overview_without_a_name(ask):
    answer = b'{"success": true, "data": {"address": "address", "extensions": {}, "price": null}}'
    response = await ask(BIRDEYE, answer, "get_token_overview", "address")
    assert response.data.symbol is None and response.data.decimals is None and response.data.price is None


@pytest.mark.asyncio
async def test_a_token_without_holders_has_an_empty_list(ask):
    answer = b'{"success": true, "data": {"holder": 0, "top10_hold_percent": 0}}'
    response = await ask(BIRDEYE, answer, "get_token_holder", "address")
    assert response.data.items == []


@pytest.mark.asyncio
async def test_a_holder_outside_solana_has_no_token_account(ask):
    answer = b"""{"success": true, "data": {"items": [
        {"mint": "0xb7", "owner": "0x63", "amount": "10000000000", "decimals": 9, "ui_amount": 10}]}}"""
    response = await ask(BIRDEYE, answer, "get_token_holder", "address")
    assert response.data.items[0].token_account is None


@pytest.mark.asyncio
async def test_a_distribution_by_token_account(ask):
    answer = b"""{"success": true, "data": {"token_address": "mint", "mode": "percent",
        "summary": {"wallet_count": 1, "total_holding": "292057.7", "percent_of_supply": 99.9},
        "holders": [{"token_account": "account", "holding": "292057.7", "percent_of_supply": 99.9}]}}"""
    response = await ask(BIRDEYE, answer, "get_holder_distribution", "mint")
    assert response.data.range is None and response.data.pagination is None
    assert response.data.holders[0].token_account == "account" and response.data.holders[0].wallet is None


@pytest.mark.asyncio
async def test_top_traders_outside_solana_have_no_profit(ask):
    answer = b"""{"success": true, "data": {"items": [{"tokenAddress": "mint", "owner": "wallet", "tags": [],
        "type": "24h", "volume": 675542.1, "trade": 3, "tradeBuy": 2, "tradeSell": 1, "volumeBuy": 372626.7,
        "volumeSell": 302915.4}]}}"""
    response = await ask(BIRDEYE, answer, "get_v2_tokens_top_traders", "mint")
    assert response.data.items[0].volume_usd is None and response.data.items[0].total_pnl is None


@pytest.mark.asyncio
async def test_a_trending_token_can_miss_the_changes_of_the_day(ask):
    answer = b"""{"success": true, "data": {"updateUnixTime": 1797966007, "updateTime": "2026-12-22T19:00:07",
        "total": 1, "tokens": [{"rank": 1, "address": "mint", "symbol": "NEW", "name": "New", "decimals": 6,
        "price": 0.1, "liquidity": 10.5, "marketcap": 100, "fdv": 100, "volume24hUSD": null,
        "volume24hChangePercent": null, "price24hChangePercent": null}]}}"""
    response = await ask(BIRDEYE, answer, "get_token_trending")
    assert response.data.tokens[0].volume_24h_usd is None and response.data.tokens[0].price_24h_change_percent is None


@pytest.mark.asyncio
async def test_a_trait_of_an_asset_can_be_a_number(ask):
    body = PostGetAssetsByCreatorBody(creatorAddress = "creator")
    response = await ask(Helius(api_key = "key"), "helius/postGetAssetsByCreator_numeric_attributes.json", "post_get_assets_by_creator", body)
    values = [attribute.value for attribute in response.result.items[0].content.metadata.attributes]
    assert any(type(value) is int for value in values)


@pytest.mark.parametrize("value", ["12", 12, 1.5, True, None])
def test_a_trait_keeps_the_type_it_has(value):
    assert type(AssetAttribute(value = value).value) is type(value)


@pytest.mark.asyncio
async def test_signatures_of_an_asset_without_a_page(ask):
    response = await ask(Helius(api_key = "key"), "helius/postGetSignaturesForAsset_no_page.json", "post_get_signatures_for_asset", "asset")
    assert response.result.page is None and response.result.items


@pytest.mark.asyncio
async def test_token_accounts_go_on_from_a_cursor(ask):
    body = PostGetTokenAccountsBody(mint = "mint", cursor = "cursor")
    assert body.model_dump(exclude_none = True) == {"mint": "mint", "cursor": "cursor"}
    response = await ask(Helius(api_key = "key"), "helius/postGetTokenAccounts_cursor.json", "post_get_token_accounts", body)
    assert response.result.page is None and response.result.cursor


@pytest.mark.asyncio
async def test_a_wallet_that_cannot_pay_the_verification_gets_the_reason(ask):
    answer = "jupiter/get_token_verify_craft_txn_insufficient_funds.json"
    response = await ask(Jupiter(api_key = "key"), answer, "get_token_verify_craft_txn", "wallet")
    assert response.transaction is None
    assert response.code == 2001 and response.error == "Insufficient funds"


@pytest.mark.asyncio
async def test_search_results_have_the_names_birdeye_uses(ask):
    response = await ask(BIRDEYE, "birdeye/get_v3_search.json", "get_v3_search")
    found = {item.type: item.result[0] for item in response.data.items}
    assert found["token"].verified is True and found["token"].unique_wallet_24h_change_percent
    assert found["market"].base_mint and found["market"].quote_mint and found["market"].creation_time
    declared = type(found["token"]).model_fields
    assert {"verified", "unique_wallet_24h_change_percent", "base_mint", "quote_mint", "creation_time"} <= set(declared)


# Solscan needs a paid key: these are the answers of its documentation
SOLSCAN = SolscanV2(api_key = "key")


@pytest.mark.asyncio
@pytest.mark.parametrize("target", ["token", "account"])
async def test_a_swap_in_the_activities_has_its_routes(ask, target):
    response = await ask(SOLSCAN, f"solscan/get_v2_{target}_defi_activities_documented.json", f"get_{target}_defi_activities", "address")
    activity = response.data[0]
    assert activity.routes.amount_1 > 0
    assert activity.routes.child_routes[0].token_1 == activity.routes.token_1


@pytest.mark.asyncio
async def test_the_market_cap_of_a_token_has_decimals(ask):
    response = await ask(SOLSCAN, "solscan/get_v2_token_meta_documented.json", "get_token_meta", "address")
    assert response.data.market_cap == 2997664866.927551


@pytest.mark.asyncio
async def test_the_volume_of_a_market_has_decimals(ask):
    response = await ask(SOLSCAN, "solscan/get_v2_token_markets_documented.json", "get_token_markets", ["address"])
    assert response.data[0].total_volume_24h == 471318.87290519784


@pytest.mark.asyncio
async def test_nft_news_can_be_a_plain_list(ask):
    response = await ask(SOLSCAN, "solscan/get_v2_nft_news_documented.json", "get_nft_news")
    assert response.data.nfts[0].info.data.symbol == "TTB" and response.data.total is None


@pytest.mark.asyncio
async def test_a_collection_has_a_name_and_the_volume_of_the_day_before(ask):
    response = await ask(SOLSCAN, "solscan/get_v2_nft_collection_lists_documented.json", "get_nft_collection_lists")
    collection = response.data[0]
    assert collection.name == "SMB Gen2" and collection.symbol == "SMB" and collection.volumes_prev_24h == 1295.469643436


@pytest.mark.asyncio
async def test_an_activity_of_an_unknown_kind_does_not_hide_the_others(ask):
    response = await ask(SOLSCAN, "solscan/get_v2_transaction_actions_documented.json", "get_transaction_actions", "transaction")
    data = {activity.activity_type: activity.data for activity in response.data.activities}
    assert data["ACTIVITY_OPEN_POSITION"]["position_id"]
    assert data["ACTIVITY_COMPUTE_UNIT_LIMIT"].compute_unit_limit == "1000000"
    assert isinstance(data["ACTIVITY_TOKEN_ADD_LIQ"], GetTransactionActionsActivityDataTokenSwap)


def test_a_swap_has_its_authority_and_its_routers():
    route = {"amm_program_id": "amm", "token_1": "a", "token_decimal_1": 6, "amount_1": 1, "amount_1_str": "1",
             "token_2": "b", "token_decimal_2": 9, "amount_2": 2, "amount_2_str": "2"}
    swap = GetTransactionActionsActivityDataTokenSwap(**route, amm_id = "id", account = "account", amm_authority = "authority", routers = [route])
    assert swap.amm_authority == "authority" and swap.routers[0].amm_program_id == "amm"
