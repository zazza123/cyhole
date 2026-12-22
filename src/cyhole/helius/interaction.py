from typing import Any, Coroutine, Type, overload, Literal

from ..core.param import RequestType
from ..core.interaction import Interaction, ResponseModel
from ..helius.client import HeliusClient, HeliusAsyncClient
from ..helius.param import HeliusNetwork
from ..helius.exception import HeliusAccountCountError, HeliusRPCError, HeliusSignatureCountError
from ..helius.websocket import HeliusWebSocket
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


class Helius(Interaction):
    """
    Class used to connect [Helius](https://www.helius.dev) API.

    Helius provides enhanced Solana RPC infrastructure including the
    **Digital Asset Standard (DAS) API** — a unified interface for querying
    on-chain NFTs, compressed NFTs (cNFTs), fungible tokens, and inscriptions.

    All DAS endpoints require an API key obtained from the
    [Helius Dashboard](https://dashboard.helius.dev). The key is appended
    as a URL query parameter on every request.

    **Example — sync**

    ```python
    from cyhole.helius import Helius

    helius = Helius(api_key="your-api-key")
    response = helius.client.post_get_asset("4ZkS7zADmEFnkLPMHqJfPvHDN8oqfPjqDFGEQHiqPbEz")
    print(response.result.id)
    ```

    **Example — async**

    ```python
    import asyncio
    from cyhole.helius import Helius

    helius = Helius(api_key="your-api-key")

    async def main():
        async with helius.async_client as client:
            response = await client.post_get_asset("4ZkS7zADmEFnkLPMHqJfPvHDN8oqfPjqDFGEQHiqPbEz")
        print(response.result.ownership.owner)

    asyncio.run(main())
    ```
    """

    def __init__(
        self,
        api_key: str,
        network: HeliusNetwork = HeliusNetwork.MAINNET,
        headers: Any | None = None,
        rpc_url: str | None = None,
    ) -> None:
        super().__init__(headers)
        self._api_key = api_key
        # Another node for the JSON-RPC methods, such as a second provider to fall back
        # on: the API key is then sent to no one on those calls.
        self.url_api = rpc_url or f"https://{network.value}.helius-rpc.com/?api-key={api_key}"
        self.url_api_enhanced = f"https://api-{network.value}.helius-rpc.com"
        self.url_api_parsed_events = f"https://{network.value}.helius-rpc.com/v1/parsed-events"
        self.url_websocket = f"wss://{network.value}.helius-rpc.com/?api-key={api_key}"
        self.client: HeliusClient = HeliusClient(self, headers = self.headers)
        self.async_client: HeliusAsyncClient = HeliusAsyncClient(self, headers = self.headers)

    def websocket(
        self,
        reconnect: bool = False,
        heartbeat: float = 30.0,
        request_timeout: float = 10.0,
        reconnect_min_delay: float = 1.0,
        reconnect_max_delay: float = 60.0,
    ) -> HeliusWebSocket:
        """
        A client for the standard Solana WebSocket subscriptions on this network.

        Subscriptions push what happens, such as every transaction that mentions an
        address (`logsSubscribe`), where the HTTP methods have to be polled. They are
        available on every Helius plan, the free one included. See
        [`HeliusWebSocket`][cyhole.helius.websocket.HeliusWebSocket] for usage,
        reconnection and billing.

        Parameters:
            reconnect: reopen a dropped connection and send the subscriptions again,
                yielding a [`HeliusWebSocketDisconnected`][cyhole.helius.schema.HeliusWebSocketDisconnected]
                marker at the drop and a
                [`HeliusWebSocketReconnected`][cyhole.helius.schema.HeliusWebSocketReconnected]
                one when the subscriptions are active again; if `False`, a dropped
                connection ends the iteration with
                [`HeliusWebSocketClosed`][cyhole.helius.exception.HeliusWebSocketClosed].
            heartbeat: seconds between two pings; Helius expects one at least once a minute.
            request_timeout: seconds to wait for the answer to a subscribe or unsubscribe
                request, and for a dropped connection to come back before a request fails.
            reconnect_min_delay: the first wait between reconnection attempts, in seconds;
                it doubles at each attempt that fails.
            reconnect_max_delay: the longest wait between two reconnection attempts, in seconds.

        Returns:
            HeliusWebSocket: the client, not yet connected: use it with `async with`.
        """
        return HeliusWebSocket(
            self.url_websocket,
            reconnect = reconnect,
            heartbeat = heartbeat,
            request_timeout = request_timeout,
            reconnect_min_delay = reconnect_min_delay,
            reconnect_max_delay = reconnect_max_delay,
        )

    def validate_response(self, response_model: Type[ResponseModel], content: Any) -> ResponseModel:
        """
        Parse a Helius answer, raising `HeliusRPCError` first when it is a JSON-RPC error.

        A JSON-RPC error comes with HTTP 200 and an `error` object in place of `result`.
        Only a JSON-RPC envelope (it has `jsonrpc`) is checked, so the enhanced and parsed
        events APIs are parsed as before.

        Raises:
            HeliusRPCError: the answer carries a JSON-RPC `error`.
        """
        if isinstance(content, dict) and "jsonrpc" in content and isinstance(content.get("error"), dict):
            error = content["error"]
            raise HeliusRPCError(error.get("code"), error.get("message"), error.get("data"))
        return super().validate_response(response_model, content)

    # ─── getAsset ─────────────────────────────────────────────────────────────

    @overload
    def _post_get_asset(self, sync: Literal[True], asset_id: str, options: PostGetAssetOptions | None = None) -> PostGetAssetResponse: ...
    @overload
    def _post_get_asset(self, sync: Literal[False], asset_id: str, options: PostGetAssetOptions | None = None) -> Coroutine[None, None, PostGetAssetResponse]: ...
    def _post_get_asset(self, sync: bool, asset_id: str, options: PostGetAssetOptions | None = None) -> PostGetAssetResponse | Coroutine[None, None, PostGetAssetResponse]:
        """
        This function refers to the **getAsset** DAS API endpoint.

        Retrieves the full on-chain record for a single digital asset (NFT, cNFT,
        or fungible token) identified by its mint address. The response includes
        ownership, royalty, compression state, content metadata, and optional
        fungible or inscription data depending on the `options` provided.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            asset_id: the mint address of the asset to retrieve.
            options: optional display flags — use [`PostGetAssetOptions`][cyhole.helius.schema.PostGetAssetOptions]
                to enable `showFungible`, `showInscription`, `showCollectionMetadata`, or
                `showUnverifiedCollections`.

        Returns:
            PostGetAssetResponse: full asset record wrapped in a JSON-RPC 2.0 envelope.
                Access the asset data via `response.result`.
        """
        params: dict = {"id": asset_id}
        if options:
            params["options"] = options.model_dump(by_alias = True, exclude_none = True)
        body = {"jsonrpc": "2.0", "id": "cyhole", "method": "getAsset", "params": params}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetAssetResponse, json = body)

    # ─── getAssetBatch ────────────────────────────────────────────────────────

    @overload
    def _post_get_asset_batch(self, sync: Literal[True], ids: list[str]) -> PostGetAssetBatchResponse: ...
    @overload
    def _post_get_asset_batch(self, sync: Literal[False], ids: list[str]) -> Coroutine[None, None, PostGetAssetBatchResponse]: ...
    def _post_get_asset_batch(self, sync: bool, ids: list[str]) -> PostGetAssetBatchResponse | Coroutine[None, None, PostGetAssetBatchResponse]:
        """
        This function refers to the **getAssetBatch** DAS API endpoint.

        Retrieves up to 1,000 digital assets in a single request. Useful for
        bulk enrichment of mint address lists (e.g. wallet portfolio snapshots).
        Items in the result list follow the same schema as a single `getAsset` call.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            ids: list of mint addresses to retrieve (max 1,000 items).

        Returns:
            PostGetAssetBatchResponse: list of asset records wrapped in a JSON-RPC 2.0 envelope.
                Access the list via `response.result`.
        """
        body = {"jsonrpc": "2.0", "id": "cyhole", "method": "getAssetBatch", "params": {"ids": ids}}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetAssetBatchResponse, json = body)

    # ─── getAssetProof ────────────────────────────────────────────────────────

    @overload
    def _post_get_asset_proof(self, sync: Literal[True], asset_id: str) -> PostGetAssetProofResponse: ...
    @overload
    def _post_get_asset_proof(self, sync: Literal[False], asset_id: str) -> Coroutine[None, None, PostGetAssetProofResponse]: ...
    def _post_get_asset_proof(self, sync: bool, asset_id: str) -> PostGetAssetProofResponse | Coroutine[None, None, PostGetAssetProofResponse]:
        """
        This function refers to the **getAssetProof** DAS API endpoint.

        Returns the Merkle proof required to execute on-chain operations (transfer,
        burn, delegate) on a **compressed NFT** (cNFT). The proof must be passed to
        the Bubblegum program alongside the instruction. Only applicable to cNFTs;
        regular NFTs do not require a proof.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            asset_id: the mint address of the compressed NFT.

        Returns:
            PostGetAssetProofResponse: Merkle proof data wrapped in a JSON-RPC 2.0 envelope.
                Access the proof via `response.result`.
        """
        body = {"jsonrpc": "2.0", "id": "cyhole", "method": "getAssetProof", "params": {"id": asset_id}}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetAssetProofResponse, json = body)

    # ─── getAssetProofBatch ───────────────────────────────────────────────────

    @overload
    def _post_get_asset_proof_batch(self, sync: Literal[True], ids: list[str]) -> PostGetAssetProofBatchResponse: ...
    @overload
    def _post_get_asset_proof_batch(self, sync: Literal[False], ids: list[str]) -> Coroutine[None, None, PostGetAssetProofBatchResponse]: ...
    def _post_get_asset_proof_batch(self, sync: bool, ids: list[str]) -> PostGetAssetProofBatchResponse | Coroutine[None, None, PostGetAssetProofBatchResponse]:
        """
        This function refers to the **getAssetProofBatch** DAS API endpoint.

        Fetches Merkle proofs for multiple compressed NFTs in a single round-trip.
        The response is a mapping of asset mint address → proof object, making it
        straightforward to look up the proof for each cNFT in a batch transfer.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            ids: list of compressed NFT mint addresses.

        Returns:
            PostGetAssetProofBatchResponse: dict of proofs keyed by asset ID,
                wrapped in a JSON-RPC 2.0 envelope. Access via `response.result["<mint>"]`.
        """
        body = {"jsonrpc": "2.0", "id": "cyhole", "method": "getAssetProofBatch", "params": {"ids": ids}}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetAssetProofBatchResponse, json = body)

    # ─── getAssetsByOwner ─────────────────────────────────────────────────────

    @overload
    def _post_get_assets_by_owner(self, sync: Literal[True], body: PostGetAssetsByOwnerBody) -> PostGetAssetsByOwnerResponse: ...
    @overload
    def _post_get_assets_by_owner(self, sync: Literal[False], body: PostGetAssetsByOwnerBody) -> Coroutine[None, None, PostGetAssetsByOwnerResponse]: ...
    def _post_get_assets_by_owner(self, sync: bool, body: PostGetAssetsByOwnerBody) -> PostGetAssetsByOwnerResponse | Coroutine[None, None, PostGetAssetsByOwnerResponse]:
        """
        This function refers to the **getAssetsByOwner** DAS API endpoint.

        Returns all digital assets (NFTs, cNFTs, fungible tokens) held by a given wallet.
        Supports pagination, sorting, and display options such as native SOL balance and
        fungible token data. Useful for building wallet portfolio views.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            body: request body — see [`PostGetAssetsByOwnerBody`][cyhole.helius.schema.PostGetAssetsByOwnerBody].
                At minimum, set `owner_address`. Use `display_options` to include
                fungible balances or native SOL balance.

        Returns:
            PostGetAssetsByOwnerResponse: paginated asset list wrapped in a JSON-RPC 2.0 envelope.
                Access via `response.result.items`. Total count is in `response.result.total`.
        """
        rpc_body = {
            "jsonrpc": "2.0",
            "id": "cyhole",
            "method": "getAssetsByOwner",
            "params": body.model_dump(by_alias = True, exclude_none = True),
        }
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetAssetsByOwnerResponse, json = rpc_body)

    # ─── getAssetsByGroup ─────────────────────────────────────────────────────

    @overload
    def _post_get_assets_by_group(self, sync: Literal[True], body: PostGetAssetsByGroupBody) -> PostGetAssetsByGroupResponse: ...
    @overload
    def _post_get_assets_by_group(self, sync: Literal[False], body: PostGetAssetsByGroupBody) -> Coroutine[None, None, PostGetAssetsByGroupResponse]: ...
    def _post_get_assets_by_group(self, sync: bool, body: PostGetAssetsByGroupBody) -> PostGetAssetsByGroupResponse | Coroutine[None, None, PostGetAssetsByGroupResponse]:
        """
        This function refers to the **getAssetsByGroup** DAS API endpoint.

        Returns all assets that belong to a specific collection (or other grouping key).
        The most common usage is to supply `group_key = "collection"` and
        `group_value = "<collection_mint_address>"` to enumerate every NFT in a collection.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            body: request body — see [`PostGetAssetsByGroupBody`][cyhole.helius.schema.PostGetAssetsByGroupBody].
                Must supply `group_key` and `group_value`.

        Returns:
            PostGetAssetsByGroupResponse: paginated asset list wrapped in a JSON-RPC 2.0 envelope.
                Access via `response.result.items`.
        """
        rpc_body = {
            "jsonrpc": "2.0",
            "id": "cyhole",
            "method": "getAssetsByGroup",
            "params": body.model_dump(by_alias = True, exclude_none = True),
        }
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetAssetsByGroupResponse, json = rpc_body)

    # ─── getAssetsByCreator ───────────────────────────────────────────────────

    @overload
    def _post_get_assets_by_creator(self, sync: Literal[True], body: PostGetAssetsByCreatorBody) -> PostGetAssetsByCreatorResponse: ...
    @overload
    def _post_get_assets_by_creator(self, sync: Literal[False], body: PostGetAssetsByCreatorBody) -> Coroutine[None, None, PostGetAssetsByCreatorResponse]: ...
    def _post_get_assets_by_creator(self, sync: bool, body: PostGetAssetsByCreatorBody) -> PostGetAssetsByCreatorResponse | Coroutine[None, None, PostGetAssetsByCreatorResponse]:
        """
        This function refers to the **getAssetsByCreator** DAS API endpoint.

        Returns all digital assets created by a given wallet address. Optionally
        filter to only verified creator entries using `only_verified = True`, which
        excludes assets where the creator has not signed the metadata.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            body: request body — see [`PostGetAssetsByCreatorBody`][cyhole.helius.schema.PostGetAssetsByCreatorBody].
                Must supply `creator_address`.

        Returns:
            PostGetAssetsByCreatorResponse: paginated asset list wrapped in a JSON-RPC 2.0 envelope.
                Access via `response.result.items`.
        """
        rpc_body = {
            "jsonrpc": "2.0",
            "id": "cyhole",
            "method": "getAssetsByCreator",
            "params": body.model_dump(by_alias = True, exclude_none = True),
        }
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetAssetsByCreatorResponse, json = rpc_body)

    # ─── getAssetsByAuthority ─────────────────────────────────────────────────

    @overload
    def _post_get_assets_by_authority(self, sync: Literal[True], body: PostGetAssetsByAuthorityBody) -> PostGetAssetsByAuthorityResponse: ...
    @overload
    def _post_get_assets_by_authority(self, sync: Literal[False], body: PostGetAssetsByAuthorityBody) -> Coroutine[None, None, PostGetAssetsByAuthorityResponse]: ...
    def _post_get_assets_by_authority(self, sync: bool, body: PostGetAssetsByAuthorityBody) -> PostGetAssetsByAuthorityResponse | Coroutine[None, None, PostGetAssetsByAuthorityResponse]:
        """
        This function refers to the **getAssetsByAuthority** DAS API endpoint.

        Returns all assets whose **update authority** matches the given address.
        Update authority controls the ability to modify on-chain metadata, so this
        endpoint is useful for discovering all assets managed by a specific program
        or wallet (e.g. all NFTs minted under a particular candy machine).

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            body: request body — see [`PostGetAssetsByAuthorityBody`][cyhole.helius.schema.PostGetAssetsByAuthorityBody].
                Must supply `authority_address`.

        Returns:
            PostGetAssetsByAuthorityResponse: paginated asset list wrapped in a JSON-RPC 2.0 envelope.
                Access via `response.result.items`.
        """
        rpc_body = {
            "jsonrpc": "2.0",
            "id": "cyhole",
            "method": "getAssetsByAuthority",
            "params": body.model_dump(by_alias = True, exclude_none = True),
        }
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetAssetsByAuthorityResponse, json = rpc_body)

    # ─── searchAssets ─────────────────────────────────────────────────────────

    @overload
    def _post_search_assets(self, sync: Literal[True], body: PostSearchAssetsBody) -> PostSearchAssetsResponse: ...
    @overload
    def _post_search_assets(self, sync: Literal[False], body: PostSearchAssetsBody) -> Coroutine[None, None, PostSearchAssetsResponse]: ...
    def _post_search_assets(self, sync: bool, body: PostSearchAssetsBody) -> PostSearchAssetsResponse | Coroutine[None, None, PostSearchAssetsResponse]:
        """
        This function refers to the **searchAssets** DAS API endpoint.

        Performs a flexible, multi-criteria search across all digital assets indexed
        by Helius. Filters can be combined freely: narrow by owner, creator, collection,
        token type, compression state, or burn status. All fields in the request body
        are optional — omitting a field means no constraint is applied for that dimension.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            body: search body — see [`PostSearchAssetsBody`][cyhole.helius.schema.PostSearchAssetsBody].
                All fields are optional; combine as needed.

        Returns:
            PostSearchAssetsResponse: paginated asset list wrapped in a JSON-RPC 2.0 envelope.
                Access via `response.result.items`.
        """
        rpc_body = {
            "jsonrpc": "2.0",
            "id": "cyhole",
            "method": "searchAssets",
            "params": body.model_dump(by_alias = True, exclude_none = True),
        }
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostSearchAssetsResponse, json = rpc_body)

    # ─── getSignaturesForAsset ────────────────────────────────────────────────

    @overload
    def _post_get_signatures_for_asset(self, sync: Literal[True], asset_id: str, page: int | None = None, limit: int | None = None) -> PostGetSignaturesForAssetResponse: ...
    @overload
    def _post_get_signatures_for_asset(self, sync: Literal[False], asset_id: str, page: int | None = None, limit: int | None = None) -> Coroutine[None, None, PostGetSignaturesForAssetResponse]: ...
    def _post_get_signatures_for_asset(self, sync: bool, asset_id: str, page: int | None = None, limit: int | None = None) -> PostGetSignaturesForAssetResponse | Coroutine[None, None, PostGetSignaturesForAssetResponse]:
        """
        This function refers to the **getSignaturesForAsset** DAS API endpoint.

        Returns the transaction history for a digital asset, including both regular
        NFTs and compressed NFTs (cNFTs). Each item in the result is a two-element
        list of `[signature, transaction_type]` (e.g. `["5abc...", "Transfer"]`).
        Useful for auditing provenance or tracking the ownership history of an asset.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            asset_id: the mint address of the asset.
            page: page number for pagination (default 1).
            limit: number of signatures per page, max 1,000 (default 1,000).

        Returns:
            PostGetSignaturesForAssetResponse: paginated signature list wrapped in a
                JSON-RPC 2.0 envelope. Access via `response.result.items`.
        """
        params: dict = {"id": asset_id}
        if page is not None:
            params["page"] = page
        if limit is not None:
            params["limit"] = limit
        body = {"jsonrpc": "2.0", "id": "cyhole", "method": "getSignaturesForAsset", "params": params}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetSignaturesForAssetResponse, json = body)

    # ─── getNftEditions ───────────────────────────────────────────────────────

    @overload
    def _post_get_nft_editions(self, sync: Literal[True], mint: str, page: int | None = None, limit: int | None = None) -> PostGetNftEditionsResponse: ...
    @overload
    def _post_get_nft_editions(self, sync: Literal[False], mint: str, page: int | None = None, limit: int | None = None) -> Coroutine[None, None, PostGetNftEditionsResponse]: ...
    def _post_get_nft_editions(self, sync: bool, mint: str, page: int | None = None, limit: int | None = None) -> PostGetNftEditionsResponse | Coroutine[None, None, PostGetNftEditionsResponse]:
        """
        This function refers to the **getNftEditions** DAS API endpoint.

        Returns all **print editions** derived from a given **master edition** NFT.
        Each item contains the edition mint address, edition address (PDA), and
        sequential edition number. The response also includes the master edition
        address, current supply, and optional max supply.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            mint: the master edition mint address.
            page: page number for pagination (default 1).
            limit: number of editions per page, max 1,000 (default 1,000).

        Returns:
            PostGetNftEditionsResponse: paginated edition list wrapped in a JSON-RPC 2.0 envelope.
                Access via `response.result.editions`. Supply info is in `response.result.supply`.
        """
        params: dict = {"mint": mint}
        if page is not None:
            params["page"] = page
        if limit is not None:
            params["limit"] = limit
        body = {"jsonrpc": "2.0", "id": "cyhole", "method": "getNftEditions", "params": params}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetNftEditionsResponse, json = body)

    # ─── getTokenAccounts ─────────────────────────────────────────────────────

    @overload
    def _post_get_token_accounts(self, sync: Literal[True], body: PostGetTokenAccountsBody) -> PostGetTokenAccountsResponse: ...
    @overload
    def _post_get_token_accounts(self, sync: Literal[False], body: PostGetTokenAccountsBody) -> Coroutine[None, None, PostGetTokenAccountsResponse]: ...
    def _post_get_token_accounts(self, sync: bool, body: PostGetTokenAccountsBody) -> PostGetTokenAccountsResponse | Coroutine[None, None, PostGetTokenAccountsResponse]:
        """
        This function refers to the **getTokenAccounts** DAS API endpoint.

        Returns SPL token accounts filtered by mint address, owner wallet, or both.
        Each account record includes the token balance (`amount`), whether the account
        is frozen, and any delegated amount. Provide at least one of `mint` or `owner`
        to narrow the result set.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            body: query body — see [`PostGetTokenAccountsBody`][cyhole.helius.schema.PostGetTokenAccountsBody].
                Provide `mint`, `owner`, or both.

        Returns:
            PostGetTokenAccountsResponse: paginated token account list wrapped in a
                JSON-RPC 2.0 envelope. Access via `response.result.token_accounts`.
        """
        rpc_body = {
            "jsonrpc": "2.0",
            "id": "cyhole",
            "method": "getTokenAccounts",
            "params": body.model_dump(exclude_none = True),
        }
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetTokenAccountsResponse, json = rpc_body)

    # ─── getTransfersByAddress ────────────────────────────────────────────────

    @overload
    def _post_get_transfers_by_address(self, sync: Literal[True], address: str, body: PostGetTransfersByAddressBody | None = None) -> PostGetTransfersByAddressResponse: ...
    @overload
    def _post_get_transfers_by_address(self, sync: Literal[False], address: str, body: PostGetTransfersByAddressBody | None = None) -> Coroutine[None, None, PostGetTransfersByAddressResponse]: ...
    def _post_get_transfers_by_address(self, sync: bool, address: str, body: PostGetTransfersByAddressBody | None = None) -> PostGetTransfersByAddressResponse | Coroutine[None, None, PostGetTransfersByAddressResponse]:
        """
        This function refers to the **getTransfersByAddress** Helius RPC endpoint.

        Returns parsed, human-readable token and native SOL transfer records for a
        wallet owner address, suitable for ledgers, payment tracking, and balance
        reconciliation. Results can be narrowed by counterparty, direction, mint,
        amount/time/slot ranges and paginated via `pagination_token`.

        The endpoint is a Helius-exclusive feature (not part of standard Solana RPC),
        requires a Developer plan or higher, costs 10 credits per request, and
        returns at most the most recent 1 year of transfer history. Failed
        transactions and hidden SOL balance-change movements are not included.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            address: base58-encoded wallet **owner** address to query. Must be the
                owner wallet, not an associated token account (ATA).
            body: optional configuration object — see
                [`PostGetTransfersByAddressBody`][cyhole.helius.schema.PostGetTransfersByAddressBody].
                All fields are optional. Use it to filter by counterparty, direction
                ([`HeliusTransferDirection`][cyhole.helius.param.HeliusTransferDirection]),
                mint, SOL/WSOL mode ([`HeliusSolMode`][cyhole.helius.param.HeliusSolMode]),
                numeric ranges, commitment ([`HeliusCommitment`][cyhole.helius.param.HeliusCommitment]),
                ordering ([`HeliusSortOrder`][cyhole.helius.param.HeliusSortOrder]),
                and pagination (`limit`, `pagination_token`).

        Returns:
            PostGetTransfersByAddressResponse: paginated transfer rows wrapped in a
                JSON-RPC 2.0 envelope. Access the rows via `response.result.data`
                and the next-page cursor via `response.result.pagination_token`
                (`None` when there are no more pages).
        """
        params: list = [address]
        if body is not None:
            params.append(body.model_dump(by_alias = True, exclude_none = True))
        rpc_body = {"jsonrpc": "2.0", "id": "cyhole", "method": "getTransfersByAddress", "params": params}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetTransfersByAddressResponse, json = rpc_body)

    # ─── getTransactionsForAddress ────────────────────────────────────────────

    @overload
    def _post_get_transactions_for_address(self, sync: Literal[True], address: str, body: PostGetTransactionsForAddressBody | None = None) -> PostGetTransactionsForAddressResponse: ...
    @overload
    def _post_get_transactions_for_address(self, sync: Literal[False], address: str, body: PostGetTransactionsForAddressBody | None = None) -> Coroutine[None, None, PostGetTransactionsForAddressResponse]: ...
    def _post_get_transactions_for_address(self, sync: bool, address: str, body: PostGetTransactionsForAddressBody | None = None) -> PostGetTransactionsForAddressResponse | Coroutine[None, None, PostGetTransactionsForAddressResponse]:
        """
        This function refers to the **getTransactionsForAddress** Helius RPC endpoint.

        Returns the transaction history for any Solana account with advanced
        filtering (time, slot, signature, success/failure status, token-account
        inclusion), bidirectional sorting (`asc` / `desc`), and cursor-based
        pagination. Unlike `getSignaturesForAddress`, this endpoint can optionally
        return the **full transaction payload** in a single call and can include
        activity on token accounts owned by the queried wallet via
        `filters.token_accounts`.

        The endpoint is a Helius-exclusive feature (not part of standard Solana RPC)
        and returns up to 1,000 rows per page in either detail mode. It is billed on
        what a successful response returns: 10 credits flat in signatures mode, and
        10 credits per 100 full transactions (rounded up, 10-credit minimum) in full
        mode; failed responses are free. The `token_accounts` filter does not see
        transactions prior to December 2022; devnet retention is limited to 2 weeks
        while mainnet retention is unlimited.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            address: base58-encoded account address to query (wallet, program, mint,
                pool, or token account).
            body: optional configuration object — see
                [`PostGetTransactionsForAddressBody`][cyhole.helius.schema.PostGetTransactionsForAddressBody].
                All fields are optional. Use it to choose detail level
                ([`HeliusTransactionDetails`][cyhole.helius.param.HeliusTransactionDetails]),
                sort order ([`HeliusSortOrder`][cyhole.helius.param.HeliusSortOrder]),
                commitment ([`HeliusCommitment`][cyhole.helius.param.HeliusCommitment]),
                encoding ([`HeliusEncoding`][cyhole.helius.param.HeliusEncoding]),
                and filters such as status
                ([`HeliusTransactionStatus`][cyhole.helius.param.HeliusTransactionStatus])
                and token-account inclusion
                ([`HeliusTokenAccountFilter`][cyhole.helius.param.HeliusTokenAccountFilter]).

        Returns:
            PostGetTransactionsForAddressResponse: paginated transaction list wrapped
                in a JSON-RPC 2.0 envelope. Access the rows via `response.result.data`
                and the next-page cursor via `response.result.pagination_token`
                (`None` when there are no more pages). Each
                [`TransactionForAddressItem`][cyhole.helius.schema.TransactionForAddressItem]
                exposes signature-mode or full-mode fields depending on the
                `transaction_details` parameter.

        Raises:
            HeliusRPCError: the RPC answered with a JSON-RPC `error` instead of a `result`.
        """
        params: list = [address]
        if body is not None:
            params.append(body.model_dump(by_alias = True, exclude_none = True))
        rpc_body = {"jsonrpc": "2.0", "id": "cyhole", "method": "getTransactionsForAddress", "params": params}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetTransactionsForAddressResponse, json = rpc_body)

    # ─── getSignaturesForAddress ──────────────────────────────────────────────

    @overload
    def _post_get_signatures_for_address(self, sync: Literal[True], address: str, body: PostGetSignaturesForAddressBody | None = None) -> PostGetSignaturesForAddressResponse: ...
    @overload
    def _post_get_signatures_for_address(self, sync: Literal[False], address: str, body: PostGetSignaturesForAddressBody | None = None) -> Coroutine[None, None, PostGetSignaturesForAddressResponse]: ...
    def _post_get_signatures_for_address(self, sync: bool, address: str, body: PostGetSignaturesForAddressBody | None = None) -> PostGetSignaturesForAddressResponse | Coroutine[None, None, PostGetSignaturesForAddressResponse]:
        """
        This function refers to the **getSignaturesForAddress** standard Solana RPC method,
        served by the Helius RPC endpoint.

        Returns the signatures of the confirmed transactions that referenced an address,
        **newest first**, with their slot, block time, error and memo but without the
        transaction payload. It is the cheapest way to list an address's history and to
        detect new activity; fetch the payload of a signature with
        [`_post_get_transaction`][cyhole.helius.interaction.Helius._post_get_transaction].

        It is a standard (archival) RPC call billed **1 credit** per request and available
        on every plan, Free included. Up to 1,000 signatures per call; page back in time
        by passing the last signature received as `before`. `until` stops the search
        **before** the given signature, which is not returned. When the full payloads are
        needed in a single call, or the history must be read oldest first, use the
        Helius-exclusive
        [`_post_get_transactions_for_address`][cyhole.helius.interaction.Helius._post_get_transactions_for_address]
        instead.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            address: base58-encoded account address to query (wallet, program, mint,
                pool, or token account).
            body: optional configuration object — see
                [`PostGetSignaturesForAddressBody`][cyhole.helius.schema.PostGetSignaturesForAddressBody].
                All fields are optional. Use it to set the page size (`limit`, 1–1000),
                the `before` / `until` signature bounds, the commitment
                ([`HeliusCommitment`][cyhole.helius.param.HeliusCommitment]) and
                `min_context_slot`. Omit it to get the latest 1,000 signatures.

        Returns:
            PostGetSignaturesForAddressResponse: signature list wrapped in a JSON-RPC 2.0
                envelope. Access the rows via `response.result`, ordered newest first;
                each [`SignatureForAddressItem`][cyhole.helius.schema.SignatureForAddressItem]
                carries the signature, slot, block time, error and memo.

        Raises:
            HeliusRPCError: the RPC answered with a JSON-RPC `error` instead of a `result`.
        """
        params: list = [address]
        if body is not None:
            params.append(body.model_dump(by_alias = True, exclude_none = True))
        rpc_body = {"jsonrpc": "2.0", "id": "cyhole", "method": "getSignaturesForAddress", "params": params}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetSignaturesForAddressResponse, json = rpc_body)

    # ─── getTransaction ───────────────────────────────────────────────────────

    @overload
    def _post_get_transaction(self, sync: Literal[True], signature: str, body: PostGetTransactionBody | None = None) -> PostGetTransactionResponse: ...
    @overload
    def _post_get_transaction(self, sync: Literal[False], signature: str, body: PostGetTransactionBody | None = None) -> Coroutine[None, None, PostGetTransactionResponse]: ...
    def _post_get_transaction(self, sync: bool, signature: str, body: PostGetTransactionBody | None = None) -> PostGetTransactionResponse | Coroutine[None, None, PostGetTransactionResponse]:
        """
        This function refers to the **getTransaction** standard Solana RPC method, served
        by the Helius RPC endpoint.

        Returns the details of one confirmed transaction: the transaction itself (account
        keys, instructions, signatures) and its status metadata (error, fee, SOL and token
        balances before and after, inner instructions, log messages, compute units). It is
        the usual follow-up to
        [`_post_get_signatures_for_address`][cyhole.helius.interaction.Helius._post_get_signatures_for_address]
        when a signature has to be inspected.

        It is a standard (archival) RPC call billed **1 credit** per request and available
        on every plan, Free included. Set `max_supported_transaction_version = 0` in the
        body to read versioned (v0) transactions: without it the RPC answers with an error
        for them. To read many transactions of the same address in one call, the
        Helius-exclusive
        [`_post_get_transactions_for_address`][cyhole.helius.interaction.Helius._post_get_transactions_for_address]
        in `"full"` mode returns the same payloads in pages of up to 1,000.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            signature: base58-encoded transaction signature (the first signature of the
                transaction).
            body: optional configuration object — see
                [`PostGetTransactionBody`][cyhole.helius.schema.PostGetTransactionBody].
                All fields are optional. Use it to choose the encoding (`"json"` or
                `"jsonParsed"` from [`HeliusEncoding`][cyhole.helius.param.HeliusEncoding]),
                the commitment ([`HeliusCommitment`][cyhole.helius.param.HeliusCommitment])
                and `max_supported_transaction_version`.

        Returns:
            PostGetTransactionResponse: the transaction wrapped in a JSON-RPC 2.0 envelope.
                Access it via `response.result`, a
                [`TransactionWithMeta`][cyhole.helius.schema.TransactionWithMeta], or
                `None` when the signature is not found or not yet confirmed at the
                requested commitment.

        Raises:
            HeliusRPCError: the RPC answered with a JSON-RPC `error` instead of a `result`.
        """
        params: list = [signature]
        if body is not None:
            params.append(body.model_dump(by_alias = True, exclude_none = True))
        rpc_body = {"jsonrpc": "2.0", "id": "cyhole", "method": "getTransaction", "params": params}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetTransactionResponse, json = rpc_body)

    # ─── getAccountInfo / getMultipleAccounts ─────────────────────────────────

    @overload
    def _post_get_account_info(self, sync: Literal[True], address: str, body: PostGetAccountInfoBody | None = None) -> PostGetAccountInfoResponse: ...
    @overload
    def _post_get_account_info(self, sync: Literal[True], address: list[str], body: PostGetAccountInfoBody | None = None) -> PostGetMultipleAccountsResponse: ...
    @overload
    def _post_get_account_info(self, sync: Literal[False], address: str, body: PostGetAccountInfoBody | None = None) -> Coroutine[None, None, PostGetAccountInfoResponse]: ...
    @overload
    def _post_get_account_info(self, sync: Literal[False], address: list[str], body: PostGetAccountInfoBody | None = None) -> Coroutine[None, None, PostGetMultipleAccountsResponse]: ...
    @overload
    def _post_get_account_info(self, sync: Literal[True], address: str | list[str], body: PostGetAccountInfoBody | None = None) -> PostGetAccountInfoResponse | PostGetMultipleAccountsResponse: ...
    @overload
    def _post_get_account_info(self, sync: Literal[False], address: str | list[str], body: PostGetAccountInfoBody | None = None) -> Coroutine[None, None, PostGetAccountInfoResponse | PostGetMultipleAccountsResponse]: ...
    def _post_get_account_info(
        self, sync: bool, address: str | list[str], body: PostGetAccountInfoBody | None = None
    ) -> PostGetAccountInfoResponse | PostGetMultipleAccountsResponse | Coroutine[None, None, PostGetAccountInfoResponse | PostGetMultipleAccountsResponse]:
        """
        This function refers to the **getAccountInfo** and **getMultipleAccounts**
        standard Solana RPC methods, served by the Helius RPC endpoint: one address calls
        `getAccountInfo`, a list of addresses calls `getMultipleAccounts`.

        Returns the current state of the accounts: balance in lamports, the program that
        owns each one and its data, read at the slot reported in the answer's context. It
        is the way to read token account balances or program accounts (liquidity pool
        states, for example) without fetching transactions. With a list, every account
        is read at the same slot.

        Both are standard RPC calls billed **1 credit** per request and available on every
        plan, Free included, so a list of up to **100** addresses costs the same as one.
        Set the `encoding` in the body. Without it, `getAccountInfo` answers in base58: the
        data comes back as a plain string, and an account larger than 128 bytes gets a
        JSON-RPC error instead of a result. `getMultipleAccounts` defaults to base64. A
        missing account (never funded, or closed) is not an error: its value is `None`,
        in its position for a list.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            address: base58-encoded address of the account to read, or a list of 1 to 100
                addresses to read in one call.
            body: optional configuration object — see
                [`PostGetAccountInfoBody`][cyhole.helius.schema.PostGetAccountInfoBody].
                All fields are optional. Use it to choose the encoding
                ([`HeliusAccountEncoding`][cyhole.helius.param.HeliusAccountEncoding]),
                the commitment ([`HeliusCommitment`][cyhole.helius.param.HeliusCommitment]),
                a `data_slice` and `min_context_slot`.

        Returns:
            PostGetAccountInfoResponse | PostGetMultipleAccountsResponse: for one address,
                the account wrapped in a JSON-RPC 2.0 envelope: `response.result.value` is
                an [`AccountInfo`][cyhole.helius.schema.AccountInfo] or `None`. For a list,
                `response.result.value` is a list in the request's order, with `None` for
                each missing account. `response.result.context.slot` is the slot read at.

        Raises:
            HeliusAccountCountError: the list is empty or holds more than 100 addresses.
            HeliusRPCError: the RPC answered with a JSON-RPC `error` instead of a `result`.
            TypeError: `address` is neither a `str` nor a `list`; only a list keeps the
                answer in the request's order.
        """
        response_model: type[PostGetAccountInfoResponse] | type[PostGetMultipleAccountsResponse]
        if isinstance(address, str):
            method, response_model = "getAccountInfo", PostGetAccountInfoResponse
        else:
            if not isinstance(address, list):
                raise TypeError(f"address must be a str or a list of str, got {type(address).__name__}")
            if not 1 <= len(address) <= 100:
                raise HeliusAccountCountError(f"getMultipleAccounts reads 1 to 100 accounts, got {len(address)}")
            method, response_model = "getMultipleAccounts", PostGetMultipleAccountsResponse
        params: list = [address]
        if body is not None:
            params.append(body.model_dump(by_alias = True, exclude_none = True))
        rpc_body = {"jsonrpc": "2.0", "id": "cyhole", "method": method, "params": params}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, response_model, json = rpc_body)

    # ─── getBalance ───────────────────────────────────────────────────────────

    @overload
    def _post_get_balance(self, sync: Literal[True], address: str, body: PostGetBalanceBody | None = None) -> PostGetBalanceResponse: ...
    @overload
    def _post_get_balance(self, sync: Literal[False], address: str, body: PostGetBalanceBody | None = None) -> Coroutine[None, None, PostGetBalanceResponse]: ...
    def _post_get_balance(self, sync: bool, address: str, body: PostGetBalanceBody | None = None) -> PostGetBalanceResponse | Coroutine[None, None, PostGetBalanceResponse]:
        """
        This function refers to the **getBalance** standard Solana RPC method, served by
        the Helius RPC endpoint.

        Returns the SOL balance of an account, in lamports (1 SOL = 10^9 lamports), with
        the slot it was read at. It is the cheapest way to check a wallet's SOL: it reads
        the balance only, without the account's owner or data, which
        [`_post_get_account_info`][cyhole.helius.interaction.Helius._post_get_account_info]
        also returns.

        It is a standard RPC call billed **1 credit** per request and available on every
        plan, Free included. An account that does not exist (never funded, or closed) is
        not an error: its balance is `0`, so a missing account cannot be told from an
        empty one with this method.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            address: base58-encoded address of the account to read (a wallet, a token
                account, a program account).
            body: optional configuration object — see
                [`PostGetBalanceBody`][cyhole.helius.schema.PostGetBalanceBody].
                All fields are optional. Use it to set the commitment
                ([`HeliusCommitment`][cyhole.helius.param.HeliusCommitment]) and
                `min_context_slot`.

        Returns:
            PostGetBalanceResponse: the balance wrapped in a JSON-RPC 2.0 envelope:
                `response.result.value` is the balance in lamports, as an `int`, and
                `response.result.context.slot` the slot it was read at.

        Raises:
            HeliusRPCError: the RPC answered with a JSON-RPC `error` instead of a `result`.
        """
        params: list = [address]
        if body is not None:
            params.append(body.model_dump(by_alias = True, exclude_none = True))
        rpc_body = {"jsonrpc": "2.0", "id": "cyhole", "method": "getBalance", "params": params}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetBalanceResponse, json = rpc_body)

    # ─── getTokenAccountsByOwner ──────────────────────────────────────────────

    @overload
    def _post_get_token_accounts_by_owner(self, sync: Literal[True], owner: str, body: PostGetTokenAccountsByOwnerBody) -> PostGetTokenAccountsByOwnerResponse: ...
    @overload
    def _post_get_token_accounts_by_owner(self, sync: Literal[False], owner: str, body: PostGetTokenAccountsByOwnerBody) -> Coroutine[None, None, PostGetTokenAccountsByOwnerResponse]: ...
    def _post_get_token_accounts_by_owner(self, sync: bool, owner: str, body: PostGetTokenAccountsByOwnerBody) -> PostGetTokenAccountsByOwnerResponse | Coroutine[None, None, PostGetTokenAccountsByOwnerResponse]:
        """
        This function refers to the **getTokenAccountsByOwner** standard Solana RPC
        method, served by the Helius RPC endpoint.

        Returns every SPL token account a wallet owns for one token program or one mint,
        **empty accounts included**, read at the slot reported in the answer's context.
        With the `"jsonParsed"` encoding (the body's default) each account comes decoded:
        its address, the token program that owns it, the mint, the raw amount as an
        `int`, the decimals, the state (initialized or frozen) and the lamports of its
        rent deposit. It is the way to find a wallet's balances and the empty accounts
        it can close to recover their rent, and it tells which program each account
        belongs to, which a close instruction must be sent to.

        It is a standard RPC call billed **1 credit** per request and available on every
        plan, Free included. A filter is required and only one is accepted: a
        `program_id` lists every account of that program, a `mint` the accounts of that
        token only. A wallet can hold accounts of both the Token and the Token-2022
        programs ([`HeliusTokenProgram`][cyhole.helius.param.HeliusTokenProgram]), so
        listing all of them takes one call per program. Unlike the DAS
        [`_post_get_token_accounts`][cyhole.helius.interaction.Helius._post_get_token_accounts],
        the answer is not paginated and carries the owning program and the decimals.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            owner: base58-encoded address of the wallet that owns the token accounts.
            body: filter and configuration — see
                [`PostGetTokenAccountsByOwnerBody`][cyhole.helius.schema.PostGetTokenAccountsByOwnerBody].
                Set exactly one of `mint` and `program_id`. The other fields are
                optional: the encoding
                ([`HeliusAccountEncoding`][cyhole.helius.param.HeliusAccountEncoding],
                `"jsonParsed"` by default), the commitment
                ([`HeliusCommitment`][cyhole.helius.param.HeliusCommitment]), a
                `data_slice`, `min_context_slot` and `changed_since_slot`.

        Returns:
            PostGetTokenAccountsByOwnerResponse: the accounts wrapped in a JSON-RPC 2.0
                envelope: `response.result.value` is a list of
                [`OwnedTokenAccount`][cyhole.helius.schema.OwnedTokenAccount], empty when
                the wallet has no matching account, and `response.result.context.slot`
                the slot read at. With `"jsonParsed"`, `account.data.parsed.info` holds
                the decoded fields.

        Raises:
            HeliusRPCError: the RPC answered with a JSON-RPC `error` instead of a `result`.
        """
        config = body.model_dump(by_alias = True, exclude_none = True)
        account_filter = {key: config.pop(key) for key in ("mint", "programId") if key in config}
        params: list = [owner, account_filter]
        if config:
            params.append(config)
        rpc_body = {"jsonrpc": "2.0", "id": "cyhole", "method": "getTokenAccountsByOwner", "params": params}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetTokenAccountsByOwnerResponse, json = rpc_body)

    # ─── simulateTransaction ──────────────────────────────────────────────────

    @overload
    def _post_simulate_transaction(self, sync: Literal[True], transaction: str, body: PostSimulateTransactionBody | None = None) -> PostSimulateTransactionResponse: ...
    @overload
    def _post_simulate_transaction(self, sync: Literal[False], transaction: str, body: PostSimulateTransactionBody | None = None) -> Coroutine[None, None, PostSimulateTransactionResponse]: ...
    def _post_simulate_transaction(self, sync: bool, transaction: str, body: PostSimulateTransactionBody | None = None) -> PostSimulateTransactionResponse | Coroutine[None, None, PostSimulateTransactionResponse]:
        """
        This function refers to the **simulateTransaction** standard Solana RPC method,
        served by the Helius RPC endpoint.

        Runs a transaction against the current state of the chain without sending it,
        and says what it would do: whether it would fail and why, its logs, the compute
        units it would consume, the fee it would pay and, on Agave 2.2 nodes and later,
        the SOL and token balances of its accounts before and after. Nothing is
        broadcast and nothing changes on the chain: a simulated transaction does not
        need to be signed when `sig_verify` is off, which is the RPC's default.

        It is a standard RPC call billed **1 credit** per request and available on every
        plan, Free included.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            transaction: the transaction, serialized and encoded as the body's
                `encoding` says.
            body: optional configuration object — see
                [`PostSimulateTransactionBody`][cyhole.helius.schema.PostSimulateTransactionBody].
                Without one the transaction is read as base64, which is how wallets and
                aggregators hand transactions over; the RPC's own default is base58.

        Returns:
            PostSimulateTransactionResponse: the simulation wrapped in a JSON-RPC 2.0
                envelope: `response.result.value` is a
                [`SimulatedTransaction`][cyhole.helius.schema.SimulatedTransaction], whose
                `err` is `None` when the transaction would succeed, and
                `response.result.context.slot` the slot it ran at.

        Raises:
            HeliusRPCError: the RPC answered with a JSON-RPC `error` instead of a `result`,
                such as for a transaction it cannot decode.
        """
        if body is None:
            body = PostSimulateTransactionBody(encoding = "base64")
        params: list = [transaction, body.model_dump(by_alias = True, exclude_none = True)]
        rpc_body = {"jsonrpc": "2.0", "id": "cyhole", "method": "simulateTransaction", "params": params}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostSimulateTransactionResponse, json = rpc_body)

    # ─── sendTransaction ──────────────────────────────────────────────────────

    @overload
    def _post_send_transaction(self, sync: Literal[True], transaction: str, body: PostSendTransactionBody | None = None) -> PostSendTransactionResponse: ...
    @overload
    def _post_send_transaction(self, sync: Literal[False], transaction: str, body: PostSendTransactionBody | None = None) -> Coroutine[None, None, PostSendTransactionResponse]: ...
    def _post_send_transaction(self, sync: bool, transaction: str, body: PostSendTransactionBody | None = None) -> PostSendTransactionResponse | Coroutine[None, None, PostSendTransactionResponse]:
        """
        This function refers to the **sendTransaction** standard Solana RPC method,
        served by the Helius RPC endpoint.

        Hands a signed transaction to the node, which forwards it to the cluster's
        leaders. The answer comes at once, with the transaction's first signature: it
        does not wait for any confirmation, and a transaction accepted here may never
        land. Follow it with
        [`_post_get_signature_statuses`][cyhole.helius.interaction.Helius._post_get_signature_statuses]
        until it is confirmed, or until
        [`_post_get_block_height`][cyhole.helius.interaction.Helius._post_get_block_height]
        is past the transaction's last valid block height.

        Sending the same signed transaction again is safe: the cluster processes a
        signature once. Unless `skip_preflight` is set, the node first simulates the
        transaction and answers a JSON-RPC error if the simulation fails.

        Helius bills it **1 credit** per request (staked connections, the default of its
        mainnet endpoint), on every plan, Free included.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            transaction: the fully signed transaction, serialized and encoded as the
                body's `encoding` says.
            body: optional configuration object — see
                [`PostSendTransactionBody`][cyhole.helius.schema.PostSendTransactionBody].
                Without one the transaction is read as base64; the RPC's own default is
                base58.

        Returns:
            PostSendTransactionResponse: `response.result` is the transaction's first
                signature, base58-encoded.

        Raises:
            HeliusRPCError: the RPC answered with a JSON-RPC `error` instead of a `result`,
                such as a failed preflight simulation or a transaction it cannot decode.
        """
        if body is None:
            body = PostSendTransactionBody(encoding = "base64")
        params: list = [transaction, body.model_dump(by_alias = True, exclude_none = True)]
        rpc_body = {"jsonrpc": "2.0", "id": "cyhole", "method": "sendTransaction", "params": params}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostSendTransactionResponse, json = rpc_body)

    # ─── getSignatureStatuses ─────────────────────────────────────────────────

    @overload
    def _post_get_signature_statuses(self, sync: Literal[True], signatures: list[str], body: PostGetSignatureStatusesBody | None = None) -> PostGetSignatureStatusesResponse: ...
    @overload
    def _post_get_signature_statuses(self, sync: Literal[False], signatures: list[str], body: PostGetSignatureStatusesBody | None = None) -> Coroutine[None, None, PostGetSignatureStatusesResponse]: ...
    def _post_get_signature_statuses(self, sync: bool, signatures: list[str], body: PostGetSignatureStatusesBody | None = None) -> PostGetSignatureStatusesResponse | Coroutine[None, None, PostGetSignatureStatusesResponse]:
        """
        This function refers to the **getSignatureStatuses** standard Solana RPC method,
        served by the Helius RPC endpoint.

        Returns the status of up to 256 transactions by their signatures: the slot each
        was processed in, its confirmation level, and whether it failed. A signature the
        node does not know reads `None`. By default only the node's cache of recent
        statuses is searched; with `search_transaction_history` the node also searches
        its ledger history, which tells a transaction that never landed from one that
        landed long ago.

        It is a standard RPC call billed **1 credit** per request, however many
        signatures it carries, and available on every plan, Free included.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            signatures: base58-encoded transaction signatures, 1 to 256.
            body: optional configuration object — see
                [`PostGetSignatureStatusesBody`][cyhole.helius.schema.PostGetSignatureStatusesBody].

        Returns:
            PostGetSignatureStatusesResponse: `response.result.value` has one entry per
                signature, in the order asked:
                [`SignatureStatus`][cyhole.helius.schema.SignatureStatus] or `None`.

        Raises:
            HeliusSignatureCountError: no signature, or more than 256. Nothing is sent.
            HeliusRPCError: the RPC answered with a JSON-RPC `error` instead of a `result`.
        """
        if not isinstance(signatures, list):
            raise TypeError(f"signatures must be a list of str, got {type(signatures).__name__}")
        if not 1 <= len(signatures) <= 256:
            raise HeliusSignatureCountError(f"getSignatureStatuses reads 1 to 256 signatures, got {len(signatures)}")
        params: list = [signatures]
        if body is not None:
            params.append(body.model_dump(by_alias = True, exclude_none = True))
        rpc_body = {"jsonrpc": "2.0", "id": "cyhole", "method": "getSignatureStatuses", "params": params}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetSignatureStatusesResponse, json = rpc_body)

    # ─── getBlockHeight ───────────────────────────────────────────────────────

    @overload
    def _post_get_block_height(self, sync: Literal[True], body: PostGetBlockHeightBody | None = None) -> PostGetBlockHeightResponse: ...
    @overload
    def _post_get_block_height(self, sync: Literal[False], body: PostGetBlockHeightBody | None = None) -> Coroutine[None, None, PostGetBlockHeightResponse]: ...
    def _post_get_block_height(self, sync: bool, body: PostGetBlockHeightBody | None = None) -> PostGetBlockHeightResponse | Coroutine[None, None, PostGetBlockHeightResponse]:
        """
        This function refers to the **getBlockHeight** standard Solana RPC method,
        served by the Helius RPC endpoint.

        Returns the current block height of the node at the requested commitment. A
        transaction carries the last block height its blockhash is valid at: once the
        finalized block height is above it, the transaction can no longer land.

        It is a standard RPC call billed **1 credit** per request and available on every
        plan, Free included.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            body: optional configuration object — see
                [`PostGetBlockHeightBody`][cyhole.helius.schema.PostGetBlockHeightBody].

        Returns:
            PostGetBlockHeightResponse: `response.result` is the block height, as an `int`.

        Raises:
            HeliusRPCError: the RPC answered with a JSON-RPC `error` instead of a `result`.
        """
        params: list = []
        if body is not None:
            params.append(body.model_dump(by_alias = True, exclude_none = True))
        rpc_body = {"jsonrpc": "2.0", "id": "cyhole", "method": "getBlockHeight", "params": params}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetBlockHeightResponse, json = rpc_body)

    # ─── getLatestBlockhash ───────────────────────────────────────────────────

    @overload
    def _post_get_latest_blockhash(self, sync: Literal[True], body: PostGetLatestBlockhashBody | None = None) -> PostGetLatestBlockhashResponse: ...
    @overload
    def _post_get_latest_blockhash(self, sync: Literal[False], body: PostGetLatestBlockhashBody | None = None) -> Coroutine[None, None, PostGetLatestBlockhashResponse]: ...
    def _post_get_latest_blockhash(self, sync: bool, body: PostGetLatestBlockhashBody | None = None) -> PostGetLatestBlockhashResponse | Coroutine[None, None, PostGetLatestBlockhashResponse]:
        """
        This function refers to the **getLatestBlockhash** standard Solana RPC method,
        served by the Helius RPC endpoint.

        Returns a recent blockhash, to build a transaction with, and the last block
        height at which a transaction using it can be processed.

        It is a standard RPC call billed **1 credit** per request and available on every
        plan, Free included.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            body: optional configuration object — see
                [`PostGetLatestBlockhashBody`][cyhole.helius.schema.PostGetLatestBlockhashBody].

        Returns:
            PostGetLatestBlockhashResponse: `response.result.value` holds the `blockhash`
                and its `last_valid_block_height`.

        Raises:
            HeliusRPCError: the RPC answered with a JSON-RPC `error` instead of a `result`.
        """
        params: list = []
        if body is not None:
            params.append(body.model_dump(by_alias = True, exclude_none = True))
        rpc_body = {"jsonrpc": "2.0", "id": "cyhole", "method": "getLatestBlockhash", "params": params}
        return self.api_return_model(sync, RequestType.POST.value, self.url_api, PostGetLatestBlockhashResponse, json = rpc_body)

    # ─── getTransactionsByAddress ─────────────────────────────────────────────

    @overload
    def _get_transactions_by_address(self, sync: Literal[True], address: str, query: GetTransactionsByAddressQuery | None = None) -> GetTransactionsByAddressResponse: ...
    @overload
    def _get_transactions_by_address(self, sync: Literal[False], address: str, query: GetTransactionsByAddressQuery | None = None) -> Coroutine[None, None, GetTransactionsByAddressResponse]: ...
    def _get_transactions_by_address(self, sync: bool, address: str, query: GetTransactionsByAddressQuery | None = None) -> GetTransactionsByAddressResponse | Coroutine[None, None, GetTransactionsByAddressResponse]:
        """
        This function refers to the **getTransactionsByAddress** Enhanced Transactions API endpoint.

        Returns a list of fully decoded, human-readable enhanced transactions for a given
        Solana address. Unlike the JSON-RPC `getTransactionsForAddress`, this REST endpoint
        provides pre-parsed `description`, `type`, `source`, native/token transfer arrays,
        account-data balance deltas, instruction-level detail, and structured event objects
        for swaps, NFT operations, and compressed-NFT actions — all in a single call
        without additional parsing.

        Results are ordered newest-first by default and capped at 100 per page.
        Paginate backwards with `before_signature` or forwards with `after_signature`.
        Filter by time, slot, transaction type, or source program using the `query` object.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            address: base58-encoded Solana account address to query (wallet, program,
                mint, or token account).
            query: optional query-parameter object — see
                [`GetTransactionsByAddressQuery`][cyhole.helius.schema.GetTransactionsByAddressQuery].
                All fields are optional. Omit entirely to fetch the most recent
                transactions with API defaults.

        Returns:
            GetTransactionsByAddressResponse: list of enhanced transactions accessible
                via `.root`. Each [`EnhancedTransaction`][cyhole.helius.schema.EnhancedTransaction]
                exposes a human-readable `description`, `type`, `source`, transfer arrays,
                account-data deltas, instructions, and event details.

        Raises:
            HeliusException: if the API returns an error status.
        """
        url = f"{self.url_api_enhanced}/v0/addresses/{address}/transactions"
        params: dict = {"api-key": self._api_key}
        if query is not None:
            params.update(query.model_dump(by_alias = True, exclude_none = True))
        return self.api_return_model(sync, RequestType.GET.value, url, GetTransactionsByAddressResponse, params = params)

    # ─── getTransactions ──────────────────────────────────────────────────────

    @overload
    def _post_get_transactions(self, sync: Literal[True], signatures: list[str], commitment: str | None = None) -> PostGetTransactionsResponse: ...
    @overload
    def _post_get_transactions(self, sync: Literal[False], signatures: list[str], commitment: str | None = None) -> Coroutine[None, None, PostGetTransactionsResponse]: ...
    def _post_get_transactions(self, sync: bool, signatures: list[str], commitment: str | None = None) -> PostGetTransactionsResponse | Coroutine[None, None, PostGetTransactionsResponse]:
        """
        This function refers to the **getTransactions** Enhanced Transactions API endpoint.

        Parses up to 100 raw Solana transaction signatures into fully decoded,
        human-readable enhanced transactions in a single call. Each returned item
        exposes a parsed `description`, classified `type` and `source`, native and
        token transfer arrays, per-account balance deltas, top-level instructions
        with their CPI inner instructions, and structured event objects for swaps,
        NFT operations, and compressed-NFT actions — saving the caller from having
        to decode the raw transaction blob manually. Use this endpoint when you
        already know the signatures of interest (e.g. from a webhook, an indexer,
        or a previous `getTransactionsByAddress` call) and want enriched data for
        each one.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            signatures: list of base58-encoded transaction signatures to decode.
                Capped at 100 items per request by the API.
            commitment: optional block-finality level — `"finalized"` (API default)
                or `"confirmed"`. `"processed"` is not supported. Pass `None` to
                use the API default. See
                [`HeliusCommitment`][cyhole.helius.param.HeliusCommitment]
                for the corresponding `.value` strings.

        Returns:
            PostGetTransactionsResponse: list of enhanced transactions accessible
                via `.root`, preserving the order of `signatures`. Each
                [`EnhancedTransaction`][cyhole.helius.schema.EnhancedTransaction]
                exposes a human-readable `description`, `type`, `source`, transfer
                arrays, account-data deltas, instructions, and event details.

        Raises:
            HeliusException: if the API returns an error status.
        """
        url = f"{self.url_api_enhanced}/v0/transactions"
        params: dict = {"api-key": self._api_key}
        if commitment is not None:
            params["commitment"] = commitment
        body = {"transactions": signatures}
        return self.api_return_model(sync, RequestType.POST.value, url, PostGetTransactionsResponse, params = params, json = body)

    # ─── parsedEventsTransactions ─────────────────────────────────────────────

    @overload
    def _post_parsed_events_transactions(self, sync: Literal[True], signatures: list[str], commitment: str | None = None, include_raw_transaction: bool | None = None) -> PostParsedEventsTransactionsResponse: ...
    @overload
    def _post_parsed_events_transactions(self, sync: Literal[False], signatures: list[str], commitment: str | None = None, include_raw_transaction: bool | None = None) -> Coroutine[None, None, PostParsedEventsTransactionsResponse]: ...
    def _post_parsed_events_transactions(self, sync: bool, signatures: list[str], commitment: str | None = None, include_raw_transaction: bool | None = None) -> PostParsedEventsTransactionsResponse | Coroutine[None, None, PostParsedEventsTransactionsResponse]:
        """
        This function refers to the **transactions** Parsed Events API endpoint.

        Parses up to 100 Solana transaction signatures into structured records in a
        single call: native SOL and SPL token movements, a human-readable summary
        (swap, transfer, liquidity change, ...), and every top-level and inner
        instruction decoded against a catalogue of program IDLs, with named
        instructions and accounts. Use it when the signatures of interest are already
        known and enriched data is needed for each one.

        Parsed Events is the successor of the Enhanced Transactions API
        (`getTransactions`), which Helius keeps in maintenance mode. It is available
        on every plan, Free included, and costs 10 credits per request against the
        100 of its predecessor. A signature that cannot be parsed does **not** fail
        the request: its item comes back with `parser_status = "ERROR"` and a
        `parser_error`, so always check the status before reading `parsed`.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            signatures: list of base58-encoded transaction signatures to parse.
                Capped at 100 items per request by the API.
            commitment: optional block-finality level — `"confirmed"` (API default)
                or `"finalized"`. `"processed"` is not supported. Pass `None` to use
                the API default. See
                [`HeliusCommitment`][cyhole.helius.param.HeliusCommitment]
                for the corresponding `.value` strings.
            include_raw_transaction: when `True`, each result also carries the original
                Solana transaction payload in `raw_transaction`. Pass `None` to use the
                API default (`False`).

        Returns:
            PostParsedEventsTransactionsResponse: list of results accessible via `.root`,
                one per submitted signature and in the same order. Each
                [`ParsedEventsTransactionResult`][cyhole.helius.schema.ParsedEventsTransactionResult]
                exposes the `signature`, a `parser_status`
                ([`HeliusParserStatus`][cyhole.helius.param.HeliusParserStatus]) and either
                the `parsed` transaction or a `parser_error`.

        Raises:
            HeliusException: if the API returns an error status.
        """
        url = f"{self.url_api_parsed_events}/transactions"
        params: dict = {"api-key": self._api_key}
        body: dict = {"transactions": signatures}
        if commitment is not None:
            body["commitment"] = commitment
        if include_raw_transaction is not None:
            body["includeRawTransaction"] = include_raw_transaction
        return self.api_return_model(sync, RequestType.POST.value, url, PostParsedEventsTransactionsResponse, params = params, json = body)

    # ─── parsedEventsTransactionHistory ───────────────────────────────────────

    @overload
    def _post_parsed_events_transaction_history(self, sync: Literal[True], body: PostParsedEventsTransactionHistoryBody) -> PostParsedEventsTransactionHistoryResponse: ...
    @overload
    def _post_parsed_events_transaction_history(self, sync: Literal[False], body: PostParsedEventsTransactionHistoryBody) -> Coroutine[None, None, PostParsedEventsTransactionHistoryResponse]: ...
    def _post_parsed_events_transaction_history(self, sync: bool, body: PostParsedEventsTransactionHistoryBody) -> PostParsedEventsTransactionHistoryResponse | Coroutine[None, None, PostParsedEventsTransactionHistoryResponse]:
        """
        This function refers to the **transaction-history** Parsed Events API endpoint.

        Returns the parsed transaction history of any Solana address — wallet, program,
        mint, pool or token account — up to 100 transactions per page. Every item
        carries the same structured record returned by the Parsed Events
        **transactions** endpoint: native SOL and SPL token movements, a
        human-readable summary, and all top-level and inner instructions decoded with
        named programs, instructions and accounts. It answers "what did this address
        do?" without a separate signature lookup followed by a parsing call.

        Parsed Events is the successor of the Enhanced Transactions API
        (`getTransactionsByAddress`), which Helius keeps in maintenance mode. It is
        available on every plan, Free included, and costs 10 credits per request
        against the 100 of its predecessor. Two differences matter when migrating:
        there is no server-side filter on transaction type or source (filter on
        `summary` client-side), and token amounts are raw integers to be scaled by
        `decimals`.

        Results are ordered newest-first by default. Page through the history by
        passing the `pagination_token` of a response in the next request body; the
        token is `None` once the end of the available history is reached.

        Parameters:
            sync: if `True` run synchronously, else return a coroutine.
            body: request body — see
                [`PostParsedEventsTransactionHistoryBody`][cyhole.helius.schema.PostParsedEventsTransactionHistoryBody].
                Only `address` is required. Use it to set the page size, the sort order
                ([`HeliusSortOrder`][cyhole.helius.param.HeliusSortOrder]), the commitment
                ([`HeliusCommitment`][cyhole.helius.param.HeliusCommitment]), signature
                cursors, and slot or block-time intervals
                ([`PostParsedEventsRange`][cyhole.helius.schema.PostParsedEventsRange]).

        Returns:
            PostParsedEventsTransactionHistoryResponse: page of results accessible via
                `.data`, plus the next-page cursor in `.pagination_token` (`None` when there
                are no more pages). Each
                [`ParsedEventsTransactionResult`][cyhole.helius.schema.ParsedEventsTransactionResult]
                exposes the `signature`, a `parser_status` and either the `parsed`
                transaction or a `parser_error`.

        Raises:
            HeliusException: if the API returns an error status.
        """
        url = f"{self.url_api_parsed_events}/transaction-history"
        params: dict = {"api-key": self._api_key}
        return self.api_return_model(sync, RequestType.POST.value, url, PostParsedEventsTransactionHistoryResponse, params = params, json = body.model_dump(by_alias = True, exclude_none = True))

