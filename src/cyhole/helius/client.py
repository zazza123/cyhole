from __future__ import annotations

from typing import TYPE_CHECKING, Any, overload

from ..core.client import APIClient, AsyncAPIClient
from ..helius.schema import (
    PostGetAssetOptions,
    PostGetAssetsByOwnerBody,
    PostGetAssetsByGroupBody,
    PostGetAssetsByCreatorBody,
    PostGetAssetsByAuthorityBody,
    PostSearchAssetsBody,
    PostGetTokenAccountsBody,
    PostGetTransfersByAddressBody,
    PostGetTransactionsForAddressBody,
    PostGetSignaturesForAddressBody,
    PostGetTransactionBody,
    PostGetAccountInfoBody,
    PostGetBalanceBody,
    PostGetTokenAccountsByOwnerBody,
    PostSimulateTransactionBody,
    PostSendTransactionBody,
    PostGetSignatureStatusesBody,
    PostGetBlockHeightBody,
    PostGetLatestBlockhashBody,
    GetTransactionsByAddressQuery,
    PostParsedEventsTransactionHistoryBody,
    PostGetAssetResponse,
    PostGetAssetBatchResponse,
    PostGetAssetProofResponse,
    PostGetAssetProofBatchResponse,
    PostGetAssetsByOwnerResponse,
    PostGetAssetsByGroupResponse,
    PostGetAssetsByCreatorResponse,
    PostGetAssetsByAuthorityResponse,
    PostSearchAssetsResponse,
    PostGetSignaturesForAssetResponse,
    PostGetNftEditionsResponse,
    PostGetTokenAccountsResponse,
    PostGetTransfersByAddressResponse,
    PostGetTransactionsForAddressResponse,
    PostGetSignaturesForAddressResponse,
    PostGetTransactionResponse,
    PostGetAccountInfoResponse,
    PostGetMultipleAccountsResponse,
    PostGetBalanceResponse,
    PostGetTokenAccountsByOwnerResponse,
    PostSimulateTransactionResponse,
    PostSendTransactionResponse,
    PostGetSignatureStatusesResponse,
    PostGetBlockHeightResponse,
    PostGetLatestBlockhashResponse,
    GetTransactionsByAddressResponse,
    PostGetTransactionsResponse,
    PostParsedEventsTransactionsResponse,
    PostParsedEventsTransactionHistoryResponse,
)

if TYPE_CHECKING:
    from ..helius.interaction import Helius


class HeliusClient(APIClient):
    """Client for synchronous API calls for `Helius` interaction."""

    def __init__(self, interaction: Helius, headers: Any | None = None) -> None:
        super().__init__(interaction, headers)
        self._interaction: Helius = self._interaction

    def post_get_asset(self, asset_id: str, options: PostGetAssetOptions | None = None) -> PostGetAssetResponse:
        """
        Call the Helius POST **[getAsset](https://www.helius.dev/docs/das-api)** DAS API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_asset`][cyhole.helius.interaction.Helius._post_get_asset].
        """
        return self._interaction._post_get_asset(True, asset_id, options)

    def post_get_asset_batch(self, ids: list[str]) -> PostGetAssetBatchResponse:
        """
        Call the Helius POST **[getAssetBatch](https://www.helius.dev/docs/das-api)** DAS API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_asset_batch`][cyhole.helius.interaction.Helius._post_get_asset_batch].
        """
        return self._interaction._post_get_asset_batch(True, ids)

    def post_get_asset_proof(self, asset_id: str) -> PostGetAssetProofResponse:
        """
        Call the Helius POST **[getAssetProof](https://www.helius.dev/docs/das-api)** DAS API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_asset_proof`][cyhole.helius.interaction.Helius._post_get_asset_proof].
        """
        return self._interaction._post_get_asset_proof(True, asset_id)

    def post_get_asset_proof_batch(self, ids: list[str]) -> PostGetAssetProofBatchResponse:
        """
        Call the Helius POST **[getAssetProofBatch](https://www.helius.dev/docs/das-api)** DAS API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_asset_proof_batch`][cyhole.helius.interaction.Helius._post_get_asset_proof_batch].
        """
        return self._interaction._post_get_asset_proof_batch(True, ids)

    def post_get_assets_by_owner(self, body: PostGetAssetsByOwnerBody) -> PostGetAssetsByOwnerResponse:
        """
        Call the Helius POST **[getAssetsByOwner](https://www.helius.dev/docs/das-api)** DAS API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_assets_by_owner`][cyhole.helius.interaction.Helius._post_get_assets_by_owner].
        """
        return self._interaction._post_get_assets_by_owner(True, body)

    def post_get_assets_by_group(self, body: PostGetAssetsByGroupBody) -> PostGetAssetsByGroupResponse:
        """
        Call the Helius POST **[getAssetsByGroup](https://www.helius.dev/docs/das-api)** DAS API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_assets_by_group`][cyhole.helius.interaction.Helius._post_get_assets_by_group].
        """
        return self._interaction._post_get_assets_by_group(True, body)

    def post_get_assets_by_creator(self, body: PostGetAssetsByCreatorBody) -> PostGetAssetsByCreatorResponse:
        """
        Call the Helius POST **[getAssetsByCreator](https://www.helius.dev/docs/das-api)** DAS API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_assets_by_creator`][cyhole.helius.interaction.Helius._post_get_assets_by_creator].
        """
        return self._interaction._post_get_assets_by_creator(True, body)

    def post_get_assets_by_authority(self, body: PostGetAssetsByAuthorityBody) -> PostGetAssetsByAuthorityResponse:
        """
        Call the Helius POST **[getAssetsByAuthority](https://www.helius.dev/docs/das-api)** DAS API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_assets_by_authority`][cyhole.helius.interaction.Helius._post_get_assets_by_authority].
        """
        return self._interaction._post_get_assets_by_authority(True, body)

    def post_search_assets(self, body: PostSearchAssetsBody) -> PostSearchAssetsResponse:
        """
        Call the Helius POST **[searchAssets](https://www.helius.dev/docs/das-api)** DAS API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_search_assets`][cyhole.helius.interaction.Helius._post_search_assets].
        """
        return self._interaction._post_search_assets(True, body)

    def post_get_signatures_for_asset(self, asset_id: str, page: int | None = None, limit: int | None = None) -> PostGetSignaturesForAssetResponse:
        """
        Call the Helius POST **[getSignaturesForAsset](https://www.helius.dev/docs/das-api)** DAS API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_signatures_for_asset`][cyhole.helius.interaction.Helius._post_get_signatures_for_asset].
        """
        return self._interaction._post_get_signatures_for_asset(True, asset_id, page, limit)

    def post_get_nft_editions(self, mint: str, page: int | None = None, limit: int | None = None) -> PostGetNftEditionsResponse:
        """
        Call the Helius POST **[getNftEditions](https://www.helius.dev/docs/das-api)** DAS API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_nft_editions`][cyhole.helius.interaction.Helius._post_get_nft_editions].
        """
        return self._interaction._post_get_nft_editions(True, mint, page, limit)

    def post_get_token_accounts(self, body: PostGetTokenAccountsBody) -> PostGetTokenAccountsResponse:
        """
        Call the Helius POST **[getTokenAccounts](https://www.helius.dev/docs/das-api)** DAS API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_token_accounts`][cyhole.helius.interaction.Helius._post_get_token_accounts].
        """
        return self._interaction._post_get_token_accounts(True, body)

    def post_get_transfers_by_address(self, address: str, body: PostGetTransfersByAddressBody | None = None) -> PostGetTransfersByAddressResponse:
        """
        Call the Helius POST **[getTransfersByAddress](https://www.helius.dev/docs/rpc/gettransfersbyaddress)** RPC API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_transfers_by_address`][cyhole.helius.interaction.Helius._post_get_transfers_by_address].
        """
        return self._interaction._post_get_transfers_by_address(True, address, body)

    def post_get_transactions_for_address(self, address: str, body: PostGetTransactionsForAddressBody | None = None) -> PostGetTransactionsForAddressResponse:
        """
        Call the Helius POST **[getTransactionsForAddress](https://www.helius.dev/docs/rpc/gettransactionsforaddress)** RPC API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_transactions_for_address`][cyhole.helius.interaction.Helius._post_get_transactions_for_address].
        """
        return self._interaction._post_get_transactions_for_address(True, address, body)

    def post_get_signatures_for_address(self, address: str, body: PostGetSignaturesForAddressBody | None = None) -> PostGetSignaturesForAddressResponse:
        """
        Call the Helius POST **[getSignaturesForAddress](https://www.helius.dev/docs/api-reference/rpc/http/getsignaturesforaddress)** RPC API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_signatures_for_address`][cyhole.helius.interaction.Helius._post_get_signatures_for_address].
        """
        return self._interaction._post_get_signatures_for_address(True, address, body)

    def post_get_transaction(self, signature: str, body: PostGetTransactionBody | None = None) -> PostGetTransactionResponse:
        """
        Call the Helius POST **[getTransaction](https://www.helius.dev/docs/api-reference/rpc/http/gettransaction)** RPC API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_transaction`][cyhole.helius.interaction.Helius._post_get_transaction].
        """
        return self._interaction._post_get_transaction(True, signature, body)

    @overload
    def post_get_account_info(self, address: str, body: PostGetAccountInfoBody | None = None) -> PostGetAccountInfoResponse: ...

    @overload
    def post_get_account_info(self, address: list[str], body: PostGetAccountInfoBody | None = None) -> PostGetMultipleAccountsResponse: ...

    def post_get_account_info(self, address: str | list[str], body: PostGetAccountInfoBody | None = None) -> PostGetAccountInfoResponse | PostGetMultipleAccountsResponse:
        """
        Call the Helius POST **[getAccountInfo](https://www.helius.dev/docs/api-reference/rpc/http/getaccountinfo)** / **[getMultipleAccounts](https://www.helius.dev/docs/api-reference/rpc/http/getmultipleaccounts)** RPC API endpoints for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_account_info`][cyhole.helius.interaction.Helius._post_get_account_info].
        """
        return self._interaction._post_get_account_info(True, address, body)

    def post_get_balance(self, address: str, body: PostGetBalanceBody | None = None) -> PostGetBalanceResponse:
        """
        Call the Helius POST **[getBalance](https://www.helius.dev/docs/api-reference/rpc/http/getbalance)** RPC API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_balance`][cyhole.helius.interaction.Helius._post_get_balance].
        """
        return self._interaction._post_get_balance(True, address, body)

    def post_get_token_accounts_by_owner(self, owner: str, body: PostGetTokenAccountsByOwnerBody) -> PostGetTokenAccountsByOwnerResponse:
        """
        Call the Helius POST **[getTokenAccountsByOwner](https://www.helius.dev/docs/api-reference/rpc/http/gettokenaccountsbyowner)** RPC API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_token_accounts_by_owner`][cyhole.helius.interaction.Helius._post_get_token_accounts_by_owner].
        """
        return self._interaction._post_get_token_accounts_by_owner(True, owner, body)

    def post_simulate_transaction(self, transaction: str, body: PostSimulateTransactionBody | None = None) -> PostSimulateTransactionResponse:
        """
        Call the Helius POST **[simulateTransaction](https://www.helius.dev/docs/api-reference/rpc/http/simulatetransaction)** RPC API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_simulate_transaction`][cyhole.helius.interaction.Helius._post_simulate_transaction].
        """
        return self._interaction._post_simulate_transaction(True, transaction, body)

    def post_send_transaction(self, transaction: str, body: PostSendTransactionBody | None = None) -> PostSendTransactionResponse:
        """
        Call the Helius POST **[sendTransaction](https://www.helius.dev/docs/api-reference/rpc/http/sendtransaction)** RPC API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_send_transaction`][cyhole.helius.interaction.Helius._post_send_transaction].
        """
        return self._interaction._post_send_transaction(True, transaction, body)

    def post_get_signature_statuses(self, signatures: list[str], body: PostGetSignatureStatusesBody | None = None) -> PostGetSignatureStatusesResponse:
        """
        Call the Helius POST **[getSignatureStatuses](https://www.helius.dev/docs/api-reference/rpc/http/getsignaturestatuses)** RPC API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_signature_statuses`][cyhole.helius.interaction.Helius._post_get_signature_statuses].
        """
        return self._interaction._post_get_signature_statuses(True, signatures, body)

    def post_get_block_height(self, body: PostGetBlockHeightBody | None = None) -> PostGetBlockHeightResponse:
        """
        Call the Helius POST **[getBlockHeight](https://www.helius.dev/docs/api-reference/rpc/http/getblockheight)** RPC API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_block_height`][cyhole.helius.interaction.Helius._post_get_block_height].
        """
        return self._interaction._post_get_block_height(True, body)

    def post_get_latest_blockhash(self, body: PostGetLatestBlockhashBody | None = None) -> PostGetLatestBlockhashResponse:
        """
        Call the Helius POST **[getLatestBlockhash](https://www.helius.dev/docs/api-reference/rpc/http/getlatestblockhash)** RPC API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_latest_blockhash`][cyhole.helius.interaction.Helius._post_get_latest_blockhash].
        """
        return self._interaction._post_get_latest_blockhash(True, body)

    def get_transactions_by_address(self, address: str, query: GetTransactionsByAddressQuery | None = None) -> GetTransactionsByAddressResponse:
        """
        Call the Helius GET **[getTransactionsByAddress](https://www.helius.dev/docs/api-reference/enhanced-transactions/gettransactionsbyaddress)** Enhanced Transactions API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._get_transactions_by_address`][cyhole.helius.interaction.Helius._get_transactions_by_address].
        """
        return self._interaction._get_transactions_by_address(True, address, query)

    def post_get_transactions(self, signatures: list[str], commitment: str | None = None) -> PostGetTransactionsResponse:
        """
        Call the Helius POST **[getTransactions](https://www.helius.dev/docs/api-reference/enhanced-transactions/gettransactions)** Enhanced Transactions API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_get_transactions`][cyhole.helius.interaction.Helius._post_get_transactions].
        """
        return self._interaction._post_get_transactions(True, signatures, commitment)

    def post_parsed_events_transactions(self, signatures: list[str], commitment: str | None = None, include_raw_transaction: bool | None = None) -> PostParsedEventsTransactionsResponse:
        """
        Call the Helius POST **[transactions](https://www.helius.dev/docs/parsed-events/quickstart)** Parsed Events API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_parsed_events_transactions`][cyhole.helius.interaction.Helius._post_parsed_events_transactions].
        """
        return self._interaction._post_parsed_events_transactions(True, signatures, commitment, include_raw_transaction)

    def post_parsed_events_transaction_history(self, body: PostParsedEventsTransactionHistoryBody) -> PostParsedEventsTransactionHistoryResponse:
        """
        Call the Helius POST **[transaction-history](https://www.helius.dev/docs/parsed-events/quickstart)** Parsed Events API endpoint for synchronous logic.
        All the API endpoint details are available on [`Helius._post_parsed_events_transaction_history`][cyhole.helius.interaction.Helius._post_parsed_events_transaction_history].
        """
        return self._interaction._post_parsed_events_transaction_history(True, body)


class HeliusAsyncClient(AsyncAPIClient):
    """Client for asynchronous API calls for `Helius` interaction."""

    def __init__(self, interaction: Helius, headers: Any | None = None) -> None:
        super().__init__(interaction, headers)
        self._interaction: Helius = self._interaction

    async def post_get_asset(self, asset_id: str, options: PostGetAssetOptions | None = None) -> PostGetAssetResponse:
        """
        Call the Helius POST **[getAsset](https://www.helius.dev/docs/das-api)** DAS API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_asset`][cyhole.helius.interaction.Helius._post_get_asset].
        """
        return await self._interaction._post_get_asset(False, asset_id, options)

    async def post_get_asset_batch(self, ids: list[str]) -> PostGetAssetBatchResponse:
        """
        Call the Helius POST **[getAssetBatch](https://www.helius.dev/docs/das-api)** DAS API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_asset_batch`][cyhole.helius.interaction.Helius._post_get_asset_batch].
        """
        return await self._interaction._post_get_asset_batch(False, ids)

    async def post_get_asset_proof(self, asset_id: str) -> PostGetAssetProofResponse:
        """
        Call the Helius POST **[getAssetProof](https://www.helius.dev/docs/das-api)** DAS API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_asset_proof`][cyhole.helius.interaction.Helius._post_get_asset_proof].
        """
        return await self._interaction._post_get_asset_proof(False, asset_id)

    async def post_get_asset_proof_batch(self, ids: list[str]) -> PostGetAssetProofBatchResponse:
        """
        Call the Helius POST **[getAssetProofBatch](https://www.helius.dev/docs/das-api)** DAS API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_asset_proof_batch`][cyhole.helius.interaction.Helius._post_get_asset_proof_batch].
        """
        return await self._interaction._post_get_asset_proof_batch(False, ids)

    async def post_get_assets_by_owner(self, body: PostGetAssetsByOwnerBody) -> PostGetAssetsByOwnerResponse:
        """
        Call the Helius POST **[getAssetsByOwner](https://www.helius.dev/docs/das-api)** DAS API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_assets_by_owner`][cyhole.helius.interaction.Helius._post_get_assets_by_owner].
        """
        return await self._interaction._post_get_assets_by_owner(False, body)

    async def post_get_assets_by_group(self, body: PostGetAssetsByGroupBody) -> PostGetAssetsByGroupResponse:
        """
        Call the Helius POST **[getAssetsByGroup](https://www.helius.dev/docs/das-api)** DAS API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_assets_by_group`][cyhole.helius.interaction.Helius._post_get_assets_by_group].
        """
        return await self._interaction._post_get_assets_by_group(False, body)

    async def post_get_assets_by_creator(self, body: PostGetAssetsByCreatorBody) -> PostGetAssetsByCreatorResponse:
        """
        Call the Helius POST **[getAssetsByCreator](https://www.helius.dev/docs/das-api)** DAS API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_assets_by_creator`][cyhole.helius.interaction.Helius._post_get_assets_by_creator].
        """
        return await self._interaction._post_get_assets_by_creator(False, body)

    async def post_get_assets_by_authority(self, body: PostGetAssetsByAuthorityBody) -> PostGetAssetsByAuthorityResponse:
        """
        Call the Helius POST **[getAssetsByAuthority](https://www.helius.dev/docs/das-api)** DAS API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_assets_by_authority`][cyhole.helius.interaction.Helius._post_get_assets_by_authority].
        """
        return await self._interaction._post_get_assets_by_authority(False, body)

    async def post_search_assets(self, body: PostSearchAssetsBody) -> PostSearchAssetsResponse:
        """
        Call the Helius POST **[searchAssets](https://www.helius.dev/docs/das-api)** DAS API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_search_assets`][cyhole.helius.interaction.Helius._post_search_assets].
        """
        return await self._interaction._post_search_assets(False, body)

    async def post_get_signatures_for_asset(self, asset_id: str, page: int | None = None, limit: int | None = None) -> PostGetSignaturesForAssetResponse:
        """
        Call the Helius POST **[getSignaturesForAsset](https://www.helius.dev/docs/das-api)** DAS API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_signatures_for_asset`][cyhole.helius.interaction.Helius._post_get_signatures_for_asset].
        """
        return await self._interaction._post_get_signatures_for_asset(False, asset_id, page, limit)

    async def post_get_nft_editions(self, mint: str, page: int | None = None, limit: int | None = None) -> PostGetNftEditionsResponse:
        """
        Call the Helius POST **[getNftEditions](https://www.helius.dev/docs/das-api)** DAS API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_nft_editions`][cyhole.helius.interaction.Helius._post_get_nft_editions].
        """
        return await self._interaction._post_get_nft_editions(False, mint, page, limit)

    async def post_get_token_accounts(self, body: PostGetTokenAccountsBody) -> PostGetTokenAccountsResponse:
        """
        Call the Helius POST **[getTokenAccounts](https://www.helius.dev/docs/das-api)** DAS API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_token_accounts`][cyhole.helius.interaction.Helius._post_get_token_accounts].
        """
        return await self._interaction._post_get_token_accounts(False, body)

    async def post_get_transfers_by_address(self, address: str, body: PostGetTransfersByAddressBody | None = None) -> PostGetTransfersByAddressResponse:
        """
        Call the Helius POST **[getTransfersByAddress](https://www.helius.dev/docs/rpc/gettransfersbyaddress)** RPC API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_transfers_by_address`][cyhole.helius.interaction.Helius._post_get_transfers_by_address].
        """
        return await self._interaction._post_get_transfers_by_address(False, address, body)

    async def post_get_transactions_for_address(self, address: str, body: PostGetTransactionsForAddressBody | None = None) -> PostGetTransactionsForAddressResponse:
        """
        Call the Helius POST **[getTransactionsForAddress](https://www.helius.dev/docs/rpc/gettransactionsforaddress)** RPC API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_transactions_for_address`][cyhole.helius.interaction.Helius._post_get_transactions_for_address].
        """
        return await self._interaction._post_get_transactions_for_address(False, address, body)

    async def post_get_signatures_for_address(self, address: str, body: PostGetSignaturesForAddressBody | None = None) -> PostGetSignaturesForAddressResponse:
        """
        Call the Helius POST **[getSignaturesForAddress](https://www.helius.dev/docs/api-reference/rpc/http/getsignaturesforaddress)** RPC API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_signatures_for_address`][cyhole.helius.interaction.Helius._post_get_signatures_for_address].
        """
        return await self._interaction._post_get_signatures_for_address(False, address, body)

    async def post_get_transaction(self, signature: str, body: PostGetTransactionBody | None = None) -> PostGetTransactionResponse:
        """
        Call the Helius POST **[getTransaction](https://www.helius.dev/docs/api-reference/rpc/http/gettransaction)** RPC API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_transaction`][cyhole.helius.interaction.Helius._post_get_transaction].
        """
        return await self._interaction._post_get_transaction(False, signature, body)

    @overload
    async def post_get_account_info(self, address: str, body: PostGetAccountInfoBody | None = None) -> PostGetAccountInfoResponse: ...

    @overload
    async def post_get_account_info(self, address: list[str], body: PostGetAccountInfoBody | None = None) -> PostGetMultipleAccountsResponse: ...

    async def post_get_account_info(self, address: str | list[str], body: PostGetAccountInfoBody | None = None) -> PostGetAccountInfoResponse | PostGetMultipleAccountsResponse:
        """
        Call the Helius POST **[getAccountInfo](https://www.helius.dev/docs/api-reference/rpc/http/getaccountinfo)** / **[getMultipleAccounts](https://www.helius.dev/docs/api-reference/rpc/http/getmultipleaccounts)** RPC API endpoints for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_account_info`][cyhole.helius.interaction.Helius._post_get_account_info].
        """
        return await self._interaction._post_get_account_info(False, address, body)

    async def post_get_balance(self, address: str, body: PostGetBalanceBody | None = None) -> PostGetBalanceResponse:
        """
        Call the Helius POST **[getBalance](https://www.helius.dev/docs/api-reference/rpc/http/getbalance)** RPC API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_balance`][cyhole.helius.interaction.Helius._post_get_balance].
        """
        return await self._interaction._post_get_balance(False, address, body)

    async def post_get_token_accounts_by_owner(self, owner: str, body: PostGetTokenAccountsByOwnerBody) -> PostGetTokenAccountsByOwnerResponse:
        """
        Call the Helius POST **[getTokenAccountsByOwner](https://www.helius.dev/docs/api-reference/rpc/http/gettokenaccountsbyowner)** RPC API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_token_accounts_by_owner`][cyhole.helius.interaction.Helius._post_get_token_accounts_by_owner].
        """
        return await self._interaction._post_get_token_accounts_by_owner(False, owner, body)

    async def post_simulate_transaction(self, transaction: str, body: PostSimulateTransactionBody | None = None) -> PostSimulateTransactionResponse:
        """
        Call the Helius POST **[simulateTransaction](https://www.helius.dev/docs/api-reference/rpc/http/simulatetransaction)** RPC API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_simulate_transaction`][cyhole.helius.interaction.Helius._post_simulate_transaction].
        """
        return await self._interaction._post_simulate_transaction(False, transaction, body)

    async def post_send_transaction(self, transaction: str, body: PostSendTransactionBody | None = None) -> PostSendTransactionResponse:
        """
        Call the Helius POST **[sendTransaction](https://www.helius.dev/docs/api-reference/rpc/http/sendtransaction)** RPC API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_send_transaction`][cyhole.helius.interaction.Helius._post_send_transaction].
        """
        return await self._interaction._post_send_transaction(False, transaction, body)

    async def post_get_signature_statuses(self, signatures: list[str], body: PostGetSignatureStatusesBody | None = None) -> PostGetSignatureStatusesResponse:
        """
        Call the Helius POST **[getSignatureStatuses](https://www.helius.dev/docs/api-reference/rpc/http/getsignaturestatuses)** RPC API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_signature_statuses`][cyhole.helius.interaction.Helius._post_get_signature_statuses].
        """
        return await self._interaction._post_get_signature_statuses(False, signatures, body)

    async def post_get_block_height(self, body: PostGetBlockHeightBody | None = None) -> PostGetBlockHeightResponse:
        """
        Call the Helius POST **[getBlockHeight](https://www.helius.dev/docs/api-reference/rpc/http/getblockheight)** RPC API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_block_height`][cyhole.helius.interaction.Helius._post_get_block_height].
        """
        return await self._interaction._post_get_block_height(False, body)

    async def post_get_latest_blockhash(self, body: PostGetLatestBlockhashBody | None = None) -> PostGetLatestBlockhashResponse:
        """
        Call the Helius POST **[getLatestBlockhash](https://www.helius.dev/docs/api-reference/rpc/http/getlatestblockhash)** RPC API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_latest_blockhash`][cyhole.helius.interaction.Helius._post_get_latest_blockhash].
        """
        return await self._interaction._post_get_latest_blockhash(False, body)

    async def get_transactions_by_address(self, address: str, query: GetTransactionsByAddressQuery | None = None) -> GetTransactionsByAddressResponse:
        """
        Call the Helius GET **[getTransactionsByAddress](https://www.helius.dev/docs/api-reference/enhanced-transactions/gettransactionsbyaddress)** Enhanced Transactions API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._get_transactions_by_address`][cyhole.helius.interaction.Helius._get_transactions_by_address].
        """
        return await self._interaction._get_transactions_by_address(False, address, query)

    async def post_get_transactions(self, signatures: list[str], commitment: str | None = None) -> PostGetTransactionsResponse:
        """
        Call the Helius POST **[getTransactions](https://www.helius.dev/docs/api-reference/enhanced-transactions/gettransactions)** Enhanced Transactions API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_get_transactions`][cyhole.helius.interaction.Helius._post_get_transactions].
        """
        return await self._interaction._post_get_transactions(False, signatures, commitment)

    async def post_parsed_events_transactions(self, signatures: list[str], commitment: str | None = None, include_raw_transaction: bool | None = None) -> PostParsedEventsTransactionsResponse:
        """
        Call the Helius POST **[transactions](https://www.helius.dev/docs/parsed-events/quickstart)** Parsed Events API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_parsed_events_transactions`][cyhole.helius.interaction.Helius._post_parsed_events_transactions].
        """
        return await self._interaction._post_parsed_events_transactions(False, signatures, commitment, include_raw_transaction)

    async def post_parsed_events_transaction_history(self, body: PostParsedEventsTransactionHistoryBody) -> PostParsedEventsTransactionHistoryResponse:
        """
        Call the Helius POST **[transaction-history](https://www.helius.dev/docs/parsed-events/quickstart)** Parsed Events API endpoint for asynchronous logic.
        All the API endpoint details are available on [`Helius._post_parsed_events_transaction_history`][cyhole.helius.interaction.Helius._post_parsed_events_transaction_history].
        """
        return await self._interaction._post_parsed_events_transaction_history(False, body)
