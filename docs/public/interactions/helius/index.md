---
title: Helius
---

# :material-lightning-bolt: - Helius

Helius ([https://www.helius.dev](https://www.helius.dev)) is an enhanced Solana RPC provider offering
developer-focused infrastructure tools, including the **Digital Asset Standard (DAS) API**, a unified,
high-performance interface for querying on-chain digital assets such as NFTs, compressed NFTs (cNFTs),
fungible tokens, and inscriptions.

All DAS endpoints require an API key obtained from the [Helius Dashboard](https://dashboard.helius.dev).
The key is passed as a URL query parameter (`?api-key=YOUR_KEY`) on every request.

The API connector is the [`Helius`](../helius/interaction.md) class imported from `cyhole.helius`.

## Quick Examples

### Retrieve a Single Asset

Fetch the full on-chain record for an NFT by its mint address, including metadata, ownership, royalties,
and compression state.

```python
from cyhole.helius import Helius

helius = Helius(api_key="your-api-key")
response = helius.client.post_get_asset("4ZkS7zADmEFnkLPMHqJfPvHDN8oqfPjqDFGEQHiqPbEz")

asset = response.result
print(asset.id)                        # mint address
print(asset.ownership.owner)           # current owner wallet
print(asset.content.metadata.name)     # NFT name
```

### Enumerate a Wallet Portfolio

Retrieve all digital assets owned by a wallet, including fungible tokens and native SOL balance.

```python
import asyncio
from cyhole.helius import Helius
from cyhole.helius.schema import PostGetAssetsByOwnerBody, HeliusDisplayOptions

helius = Helius(api_key="your-api-key")

async def main():
    body = PostGetAssetsByOwnerBody(
        owner_address="YourWalletAddressHere",
        display_options=HeliusDisplayOptions(
            show_fungible=True,
            show_native_balance=True,
        ),
    )
    async with helius.async_client as client:
        response = await client.post_get_assets_by_owner(body)

    print(f"Total assets: {response.result.total}")
    for asset in response.result.items:
        print(asset.id, asset.content.metadata.name if asset.content else "")

asyncio.run(main())
```

### Search Assets by Collection

Find all NFTs in a collection and sort them by most recent activity.

```python
from cyhole.helius import Helius
from cyhole.helius.schema import PostGetAssetsByGroupBody, HeliusSortConfig
from cyhole.helius.param import HeliusSortBy, HeliusSortDirection

helius = Helius(api_key="your-api-key")

body = PostGetAssetsByGroupBody(
    group_key="collection",
    group_value="CollectionMintAddressHere",
    sort_by=HeliusSortConfig(
        sort_by=HeliusSortBy.RECENT_ACTION.value,
        sort_direction=HeliusSortDirection.DESC.value,
    ),
    limit=50,
)
response = helius.client.post_get_assets_by_group(body)
print(f"Collection size: {response.result.total}")
```

### Read the Parsed History of an Address

Fetch what an address did, already decoded: SOL and token movements, a summary of each
transaction, and every instruction with its program and instruction name. The Parsed Events API
is the successor of the Enhanced Transactions API (`getTransactionsByAddress`), available on every
plan at a tenth of the credits.

```python
import asyncio
from cyhole.helius import Helius
from cyhole.helius.param import HeliusParserStatus
from cyhole.helius.schema import PostParsedEventsTransactionHistoryBody

helius = Helius(api_key="your-api-key")

async def main():
    body = PostParsedEventsTransactionHistoryBody(address="YourWalletAddressHere", limit=25)
    async with helius.async_client as client:
        response = await client.post_parsed_events_transaction_history(body)

    for result in response.data:
        if result.parser_status != HeliusParserStatus.OK.value:
            print(result.signature, "not parsed:", result.parser_error.code)
            continue
        tx = result.parsed
        print(result.signature, tx.summary.type if tx.summary else "unclassified")
        for transfer in tx.native_transfers:
            print("  ", transfer.from_user_account, "->", transfer.to_user_account, transfer.amount / 1e9, "SOL")
        for transfer in tx.token_transfers:
            # amounts are raw integers: scale them by the mint's decimals
            print("  ", transfer.mint, transfer.raw_token_amount / 10 ** transfer.decimals)

    # pass the cursor back to read the next page; it is None at the end of the history
    print("next page:", response.pagination_token)

asyncio.run(main())
```

To find the instruction that created a pool, look at the decoded names instead of guessing from
the accounts:

```python
for instruction in tx.instructions:
    if instruction.inner_instruction_index is None and instruction.instruction_name == "create_pool":
        print(instruction.program_name, instruction.raw_accounts[0])
```

### List the Signatures of an Address and Read One Transaction

The standard Solana RPC methods `getSignaturesForAddress` and `getTransaction` cost 1 credit each
on every plan. Signatures come back newest first; pass the last one as `before` to read further
back in time.

```python
from cyhole.helius import Helius
from cyhole.helius.param import HeliusEncoding
from cyhole.helius.schema import PostGetSignaturesForAddressBody, PostGetTransactionBody

helius = Helius(api_key="your-api-key")

signatures = helius.client.post_get_signatures_for_address(
    "YourWalletAddressHere",
    PostGetSignaturesForAddressBody(limit=100),
).result
for item in signatures:
    print(item.slot, item.signature, "failed" if item.err else "ok")

# older page: everything before the last signature received
older = helius.client.post_get_signatures_for_address(
    "YourWalletAddressHere",
    PostGetSignaturesForAddressBody(limit=100, before=signatures[-1].signature),
).result

# max_supported_transaction_version=0 is needed to read versioned (v0) transactions
tx = helius.client.post_get_transaction(
    signatures[0].signature,
    PostGetTransactionBody(encoding=HeliusEncoding.JSON_PARSED.value, max_supported_transaction_version=0),
).result
if tx is None:
    print("transaction not found")
else:
    print(tx.slot, tx.meta.fee, tx.meta.log_messages)
```

### Read Accounts, One or a Hundred at a Time

The standard Solana RPC methods `getAccountInfo` and `getMultipleAccounts` cost 1 credit each on
every plan, so reading up to 100 accounts in one call costs the same as reading one. Both go
through `post_get_account_info`: one address reads one account, a list reads them all at the
same slot. A missing account comes back as `None`, in its position for a list. Set the
encoding: without it `getAccountInfo` answers in base58, which fails on accounts larger than
128 bytes, while `getMultipleAccounts` answers in base64.

```python
from cyhole.helius import Helius
from cyhole.helius.param import HeliusAccountEncoding
from cyhole.helius.schema import PostGetAccountInfoBody

helius = Helius(api_key="your-api-key")

# a token account, decoded by the node
vault = helius.client.post_get_account_info(
    "TokenAccountAddressHere",
    PostGetAccountInfoBody(encoding=HeliusAccountEncoding.JSON_PARSED.value),
).result.value
if vault is not None:
    print(vault.data["parsed"]["info"]["tokenAmount"]["uiAmount"])

# a batch of accounts, all read at the same slot
accounts = helius.client.post_get_account_info(
    ["PoolAddressHere", "VaultAddressHere"],
    PostGetAccountInfoBody(encoding=HeliusAccountEncoding.BASE64.value),
).result
for account in accounts.value:
    print(accounts.context.slot, None if account is None else account.lamports)
```

### Check a Wallet's SOL and Token Accounts

The standard Solana RPC methods `getBalance` and `getTokenAccountsByOwner` cost 1 credit each on
every plan. `getBalance` gives the SOL balance in lamports, as an `int`, with the slot it was read
at; a missing account reads `0`. `getTokenAccountsByOwner` lists every token account of a wallet,
empty ones included, for one token program or one mint: set exactly one of `program_id` and
`mint`. A wallet can hold accounts of both the Token and the Token-2022 programs, so listing all
of them takes one call per program. The body asks for `jsonParsed` by default, so each account
comes decoded: the program that owns it, the mint, the raw amount as an `int`, the decimals and
the state.

```python
from cyhole.helius import Helius
from cyhole.helius.param import HeliusTokenAccountState, HeliusTokenProgram
from cyhole.helius.schema import ParsedTokenAccountData, PostGetTokenAccountsByOwnerBody

helius = Helius(api_key="your-api-key")

balance = helius.client.post_get_balance("YourWalletAddressHere").result
print(balance.context.slot, balance.value / 10**9, "SOL")

for program in HeliusTokenProgram:
    accounts = helius.client.post_get_token_accounts_by_owner(
        "YourWalletAddressHere",
        PostGetTokenAccountsByOwnerBody(program_id=program.value),
    ).result.value
    for item in accounts:
        data = item.account.data
        if not isinstance(data, ParsedTokenAccountData):
            continue  # only with a binary encoding
        info = data.parsed.info
        closable = info.token_amount.amount == 0 and info.state == HeliusTokenAccountState.INITIALIZED.value
        # item.account.owner is the program a close instruction must go to
        print(item.pubkey, item.account.owner, info.mint, info.token_amount.amount,
              info.token_amount.decimals, item.account.lamports, "closable" if closable else "")
```

### Simulate a Transaction Before Sending It

The standard Solana RPC method `simulateTransaction` costs 1 credit on every plan. It runs a
transaction against the chain as it is now and sends nothing: an unsigned transaction can be
simulated, since signatures are not verified unless `sig_verify` is set. Without a body the
transaction is read as base64, the encoding wallets and aggregators such as Jupiter hand out.
A transaction that would fail is an answer, not an error: `err` says why. On Agave 2.2 nodes and
later the answer has the fee and the balances before and after, in lamports and in each token,
in the order of the account keys followed by the accounts loaded from lookup tables.

```python
from cyhole.helius import Helius
from cyhole.helius.schema import PostSimulateTransactionBody

helius = Helius(api_key="your-api-key")

body = PostSimulateTransactionBody(encoding="base64", replace_recent_blockhash=True)
value = helius.client.post_simulate_transaction("Base64TransactionHere", body).result.value
if value.err is None:
    # index 0 is the fee payer
    print("would pay", value.fee, "lamports; SOL change", value.post_balances[0] - value.pre_balances[0])
else:
    print("would fail:", value.err, value.logs[-1] if value.logs else "")
```

### Send a Transaction and Follow It Until It Lands or Expires

`sendTransaction` hands a signed transaction to the node and answers at once with its signature:
it does not wait for any confirmation. `getSignatureStatuses` then says whether it landed, and
`getBlockHeight` at `finalized` says when it no longer can: a transaction is dead once the
finalized block height is above the `lastValidBlockHeight` of its blockhash, which
`getLatestBlockhash` gives when the transaction is built. Each costs 1 credit. Searching the
history (`search_transaction_history`) tells a transaction that never landed from one that
landed long ago. Sending the same signed transaction again is safe: a signature is processed once.

```mermaid
flowchart TB
    send["post_send_transaction"] --> status(["post_get_signature_statuses:<br/>is there a status?"])
    status -- "yes, no error" --> landed["Landed"]
    status -- "yes, with an error" --> failed["Landed and failed:<br/>the fee is paid"]
    status -- "no" --> height(["post_get_block_height, finalized:<br/>above lastValidBlockHeight?"])
    height -- "no" --> wait["Wait, or send<br/>it again"]
    wait --> status
    height -- "yes" --> last(["post_get_signature_statuses,<br/>once more: is there a status?"])
    last -- "yes" --> outcome["Landed meanwhile:<br/>read its error"]
    last -- "no" --> expired["Expired: build a<br/>new transaction"]
```

The status is read once more at the end because the transaction can land between the two calls.
A status also has a `confirmation_status`: wait for the level you need before relying on it.

```python
from cyhole.helius import Helius
from cyhole.helius.schema import PostGetBlockHeightBody, PostGetSignatureStatusesBody

helius = Helius(api_key="your-api-key")

signature = helius.client.post_send_transaction("SignedBase64TransactionHere").result
history = PostGetSignatureStatusesBody(search_transaction_history=True)
status = helius.client.post_get_signature_statuses([signature], history).result.value[0]
if status is None:
    height = helius.client.post_get_block_height(PostGetBlockHeightBody(commitment="finalized")).result
    print("not seen yet; dead once", height, "is above the transaction's last valid block height")
elif status.err is None:
    print("landed in slot", status.slot, status.confirmation_status)
else:
    print("landed and failed, fee paid:", status.err)
```

To ask another node for the JSON-RPC methods, such as a second provider when Helius is down,
pass its URL as `rpc_url`: `Helius(api_key="", rpc_url="https://api.mainnet-beta.solana.com")`.
The API key is then sent to no one on those calls.

### Follow an Address in Real Time

Receive every transaction that mentions an address as soon as it is confirmed, without polling
`getSignaturesForAddress`. With `reconnect = True` a dropped connection is reopened and the
subscriptions sent again; the marker it yields is the cue to catch up on what was missed.

```python
import asyncio
from cyhole.helius import Helius
from cyhole.helius.schema import LogsNotification, HeliusWebSocketReconnected

helius = Helius(api_key="your-api-key")

async def main():
    async with helius.websocket(reconnect=True) as ws:
        await ws.logs_subscribe("WalletAddressHere")
        async for message in ws:
            if isinstance(message, LogsNotification):
                print(message.slot, message.signature, message.err is None)
            elif isinstance(message, HeliusWebSocketReconnected):
                print(f"reconnected after {message.downtime_s} s: poll once to catch up")

asyncio.run(main())
```

## Content

The documentation follows the library's structure by providing all the technical details required to use it.

<div class="grid cards" markdown>

-   :material-connection:{ .lg .middle } __Connector__

    ---

    `cyhole.helius` - Explore the [`Helius`](../helius/interaction.md) API connector and all its methods.

    [:octicons-arrow-right-24: Reference](../helius/interaction.md)

-   :material-access-point:{ .lg .middle } __WebSocket__

    ---

    `cyhole.helius.websocket` - Subscribe to on-chain activity and receive it as it happens.

    [:octicons-arrow-right-24: Reference](../helius/websocket.md)

-   :material-list-status:{ .lg .middle } __API Parameters__

    ---

    `cyhole.helius.param` - Ensure to use the correct parameters during the API calls.

    [:octicons-arrow-right-24: Reference](../helius/param.md)

-   :material-graph:{ .lg .middle } __Response Schema__

    ---

    `cyhole.helius.schema` - Extract only what is necessary by exploiting response mapping thanks to `pydantic` schemes.

    [:octicons-arrow-right-24: Reference](../helius/schema.md)

-   :octicons-stop-24:{ .lg .middle } __Exceptions__

    ---

    `cyhole.helius.exception` - Make sure you intercept all exceptions correctly.

    [:octicons-arrow-right-24: Reference](../helius/exception.md)

</div>

## Endpoints

| Endpoint | Type | Method | `cyhole` Release | Deprecated |
| --- | --- | --- | --- | --- |
| getAsset | `POST` | [`post_get_asset`](../helius/interaction.md#cyhole.helius.Helius._post_get_asset) | `0.3.0` | - |
| getAssetBatch | `POST` | [`post_get_asset_batch`](../helius/interaction.md#cyhole.helius.Helius._post_get_asset_batch) | `0.3.0` | - |
| getAssetProof | `POST` | [`post_get_asset_proof`](../helius/interaction.md#cyhole.helius.Helius._post_get_asset_proof) | `0.3.0` | - |
| getAssetProofBatch | `POST` | [`post_get_asset_proof_batch`](../helius/interaction.md#cyhole.helius.Helius._post_get_asset_proof_batch) | `0.3.0` | - |
| getAssetsByOwner | `POST` | [`post_get_assets_by_owner`](../helius/interaction.md#cyhole.helius.Helius._post_get_assets_by_owner) | `0.3.0` | - |
| getAssetsByGroup | `POST` | [`post_get_assets_by_group`](../helius/interaction.md#cyhole.helius.Helius._post_get_assets_by_group) | `0.3.0` | - |
| getAssetsByCreator | `POST` | [`post_get_assets_by_creator`](../helius/interaction.md#cyhole.helius.Helius._post_get_assets_by_creator) | `0.3.0` | - |
| getAssetsByAuthority | `POST` | [`post_get_assets_by_authority`](../helius/interaction.md#cyhole.helius.Helius._post_get_assets_by_authority) | `0.3.0` | - |
| searchAssets | `POST` | [`post_search_assets`](../helius/interaction.md#cyhole.helius.Helius._post_search_assets) | `0.3.0` | - |
| getSignaturesForAsset | `POST` | [`post_get_signatures_for_asset`](../helius/interaction.md#cyhole.helius.Helius._post_get_signatures_for_asset) | `0.3.0` | - |
| getNftEditions | `POST` | [`post_get_nft_editions`](../helius/interaction.md#cyhole.helius.Helius._post_get_nft_editions) | `0.3.0` | - |
| getTokenAccounts | `POST` | [`post_get_token_accounts`](../helius/interaction.md#cyhole.helius.Helius._post_get_token_accounts) | `0.3.0` | - |
| getTransfersByAddress | `POST` | [`post_get_transfers_by_address`](../helius/interaction.md#cyhole.helius.Helius._post_get_transfers_by_address) | `0.3.0` | - |
| getTransactionsForAddress | `POST` | [`post_get_transactions_for_address`](../helius/interaction.md#cyhole.helius.Helius._post_get_transactions_for_address) | `0.3.0` | - |
| getSignaturesForAddress | `POST` | [`post_get_signatures_for_address`](../helius/interaction.md#cyhole.helius.Helius._post_get_signatures_for_address) | `0.4.1` | - |
| getTransaction | `POST` | [`post_get_transaction`](../helius/interaction.md#cyhole.helius.Helius._post_get_transaction) | `0.4.1` | - |
| getAccountInfo / getMultipleAccounts | `POST` | [`post_get_account_info`](../helius/interaction.md#cyhole.helius.Helius._post_get_account_info) | `0.4.1` | - |
| getBalance | `POST` | [`post_get_balance`](../helius/interaction.md#cyhole.helius.Helius._post_get_balance) | `0.4.1` | - |
| getTokenAccountsByOwner | `POST` | [`post_get_token_accounts_by_owner`](../helius/interaction.md#cyhole.helius.Helius._post_get_token_accounts_by_owner) | `0.4.1` | - |
| simulateTransaction | `POST` | [`post_simulate_transaction`](../helius/interaction.md#cyhole.helius.Helius._post_simulate_transaction) | `0.4.1` | - |
| sendTransaction | `POST` | [`post_send_transaction`](../helius/interaction.md#cyhole.helius.Helius._post_send_transaction) | `0.4.1` | - |
| getSignatureStatuses | `POST` | [`post_get_signature_statuses`](../helius/interaction.md#cyhole.helius.Helius._post_get_signature_statuses) | `0.4.1` | - |
| getBlockHeight | `POST` | [`post_get_block_height`](../helius/interaction.md#cyhole.helius.Helius._post_get_block_height) | `0.4.1` | - |
| getLatestBlockhash | `POST` | [`post_get_latest_blockhash`](../helius/interaction.md#cyhole.helius.Helius._post_get_latest_blockhash) | `0.4.1` | - |
| getTransactionsByAddress | `GET` | [`get_transactions_by_address`](../helius/interaction.md#cyhole.helius.Helius._get_transactions_by_address) | `0.4.0` | - |
| getTransactions | `POST` | [`post_get_transactions`](../helius/interaction.md#cyhole.helius.Helius._post_get_transactions) | `0.4.0` | - |
| parsedEventsTransactions | `POST` | [`post_parsed_events_transactions`](../helius/interaction.md#cyhole.helius.Helius._post_parsed_events_transactions) | `0.4.1` | - |
| parsedEventsTransactionHistory | `POST` | [`post_parsed_events_transaction_history`](../helius/interaction.md#cyhole.helius.Helius._post_parsed_events_transaction_history) | `0.4.1` | - |
| logsSubscribe | `WSS` | [`logs_subscribe`](../helius/websocket.md#cyhole.helius.websocket.HeliusWebSocket.logs_subscribe) | `0.4.1` | - |
| logsUnsubscribe | `WSS` | [`logs_unsubscribe`](../helius/websocket.md#cyhole.helius.websocket.HeliusWebSocket.logs_unsubscribe) | `0.4.1` | - |
