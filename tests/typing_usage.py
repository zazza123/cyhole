"""What a user's type checker must understand about cyhole.

Checked by pyright in CI, never run: pytest does not collect this file.
"""

from typing import assert_type

from cyhole.birdeye import Birdeye
from cyhole.birdeye.schema import GetV3TokenMetaDataMultipleResponse, GetV3TokenMetaDataResponse
from cyhole.helius import Helius
from cyhole.helius.schema import PostGetAccountInfoResponse, PostGetMultipleAccountsResponse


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
