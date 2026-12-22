"""What a user's type checker must understand about cyhole.

Checked by pyright and mypy in CI, never run: pytest does not collect this file.
"""

from typing import assert_type

from cyhole.birdeye import Birdeye
from cyhole.birdeye.schema import GetV3TokenMetaDataMultipleResponse, GetV3TokenMetaDataResponse
from cyhole.dex_screener import DexScreener
from cyhole.dex_screener.schema import GetTokensResponse
from cyhole.gecko import Gecko
from cyhole.gecko.schema import GetNetworksResponse
from cyhole.helius import Helius
from cyhole.helius.schema import PostGetAccountInfoResponse, PostGetMultipleAccountsResponse
from cyhole.jupiter import Jupiter
from cyhole.jupiter.client import JupiterAsyncClient, JupiterClient
from cyhole.rugcheck import Rugcheck
from cyhole.rugcheck.client import RugcheckAsyncClient, RugcheckClient
from cyhole.solscan import SolscanV1, SolscanV2
from cyhole.solscan.v1.client import SolscanAsyncClient as SolscanV1AsyncClient
from cyhole.solscan.v1.client import SolscanClient as SolscanV1Client
from cyhole.solscan.v2.client import SolscanAsyncClient as SolscanV2AsyncClient
from cyhole.solscan.v2.client import SolscanClient as SolscanV2Client


def one_address_or_a_list(one: str, many: list[str], either: str | list[str]) -> None:
    client = Birdeye(api_key="key").client
    assert_type(client.get_v3_token_meta_data(one), GetV3TokenMetaDataResponse)
    assert_type(client.get_v3_token_meta_data(many), GetV3TokenMetaDataMultipleResponse)
    assert_type(
        client.get_v3_token_meta_data(either),
        GetV3TokenMetaDataResponse | GetV3TokenMetaDataMultipleResponse,
    )


async def the_same_with_the_async_client(one: str, many: list[str], either: str | list[str]) -> None:
    async with Helius(api_key="key").async_client as client:
        assert_type(await client.post_get_account_info(one), PostGetAccountInfoResponse)
        assert_type(await client.post_get_account_info(many), PostGetMultipleAccountsResponse)
        assert_type(
            await client.post_get_account_info(either),
            PostGetAccountInfoResponse | PostGetMultipleAccountsResponse,
        )


def every_interaction_has_its_own_client() -> None:
    assert_type(DexScreener().client.get_tokens("solana", "address"), GetTokensResponse)
    assert_type(Gecko().client.get_networks(), GetNetworksResponse)
    assert_type(Jupiter().client, JupiterClient)
    assert_type(Rugcheck().client, RugcheckClient)
    assert_type(SolscanV1(api_key="key").client, SolscanV1Client)
    assert_type(SolscanV2(api_key="key").client, SolscanV2Client)


async def and_its_own_async_client() -> None:
    async with Jupiter().async_client as jupiter:
        assert_type(jupiter, JupiterAsyncClient)
    async with Rugcheck().async_client as rugcheck:
        assert_type(rugcheck, RugcheckAsyncClient)
    async with SolscanV1(api_key="key").async_client as solscan_v1:
        assert_type(solscan_v1, SolscanV1AsyncClient)
    async with SolscanV2(api_key="key").async_client as solscan_v2:
        assert_type(solscan_v2, SolscanV2AsyncClient)
