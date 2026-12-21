"""Schemas for the Helius RPC methods: getTransactionsForAddress, getSignaturesForAddress, getTransaction, getAccountInfo, getMultipleAccounts, getBalance, getTokenAccountsByOwner, simulateTransaction, sendTransaction, getSignatureStatuses, getBlockHeight and getLatestBlockhash."""

from typing import Any, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .common import HeliusComparisonFilter, HeliusSignatureComparisonFilter


# ─── getTransactionsForAddress schemas ─────────────────────────────────────────

class PostGetTransactionsForAddressFilters(BaseModel):
    """
    Optional filters for the `getTransactionsForAddress` RPC method.

    Attributes:
        slot: filter by slot number using numeric comparison operators. `None` if not used.
        block_time: filter by block timestamp in Unix seconds. `None` if not used.
            This filter additionally accepts the `eq` operator on
            [`HeliusComparisonFilter`][cyhole.helius.schema.HeliusComparisonFilter] for exact matches.
        signature: filter by transaction signature with lexicographic comparison. `None` if not used.
        status: filter by transaction success/failure. Accepts the values of
            [`HeliusTransactionStatus`][cyhole.helius.param.HeliusTransactionStatus]
            (`"succeeded"`, `"failed"`, `"any"`). `None` means no status filter (defaults to `"any"`).
        token_accounts: include transactions for token accounts owned by the
            queried address. Accepts the values of
            [`HeliusTokenAccountFilter`][cyhole.helius.param.HeliusTokenAccountFilter]
            (`"none"`, `"balanceChanged"`, `"all"`). API default: `"none"`.
            Not supported for transactions older than December 2022.
    """
    model_config = ConfigDict(populate_by_name = True)

    slot: HeliusComparisonFilter | None = None
    block_time: HeliusComparisonFilter | None = Field(default = None, alias = "blockTime")
    signature: HeliusSignatureComparisonFilter | None = None
    status: str | None = None
    token_accounts: str | None = Field(default = None, alias = "tokenAccounts")


class PostGetTransactionsForAddressBody(BaseModel):
    """
    Request body (the `config` object) for the `getTransactionsForAddress` RPC method.

    The queried `address` is passed as the first positional parameter of the JSON-RPC
    call and is therefore handled separately by the
    [`Helius._post_get_transactions_for_address`][cyhole.helius.interaction.Helius._post_get_transactions_for_address]
    method; every field of this body model is optional.

    Attributes:
        transaction_details: level of detail returned for each transaction. Accepts the
            values of [`HeliusTransactionDetails`][cyhole.helius.param.HeliusTransactionDetails]
            (`"signatures"`, `"full"`). API default: `"signatures"`. Use `"full"` to obtain
            the complete transaction payload in a single call; full mode is billed per
            100 transactions returned, so a large `limit` costs proportionally more.
        sort_order: result ordering. Accepts the values of
            [`HeliusSortOrder`][cyhole.helius.param.HeliusSortOrder] (`"desc"`, `"asc"`).
            API default: `"desc"` (newest first).
        limit: maximum number of transactions returned. Up to `1000` in both
            `"signatures"` and `"full"` mode. API default: `1000`.
        pagination_token: cursor from the previous response — pass the value received
            in `result.pagination_token` (format `"slot:position"`) to fetch the next page.
        commitment: data commitment level. Accepts the values of
            [`HeliusCommitment`][cyhole.helius.param.HeliusCommitment] (`"finalized"`,
            `"confirmed"`). API default: `"finalized"` (`"processed"` is **not** supported).
        filters: advanced filters — see
            [`PostGetTransactionsForAddressFilters`][cyhole.helius.schema.PostGetTransactionsForAddressFilters].
        encoding: encoding format for the transaction payload — only meaningful when
            `transaction_details = "full"`. Accepts the values of
            [`HeliusEncoding`][cyhole.helius.param.HeliusEncoding]
            (`"json"`, `"jsonParsed"`, `"base64"`, `"base58"`).
        max_supported_transaction_version: maximum transaction version to return.
            When `None`, the API only returns legacy transactions; set to `0` to include
            all versioned transactions.
        min_context_slot: minimum slot at which the request may be evaluated.
    """
    model_config = ConfigDict(populate_by_name = True)

    transaction_details: str | None = Field(default = None, alias = "transactionDetails")
    sort_order: str | None = Field(default = None, alias = "sortOrder")
    limit: int | None = None
    pagination_token: str | None = Field(default = None, alias = "paginationToken")
    commitment: str | None = None
    filters: PostGetTransactionsForAddressFilters | None = None
    encoding: str | None = None
    max_supported_transaction_version: int | None = Field(default = None, alias = "maxSupportedTransactionVersion")
    min_context_slot: int | None = Field(default = None, alias = "minContextSlot")


class TransactionForAddressItem(BaseModel):
    """
    A single transaction record returned by `getTransactionsForAddress`.

    Fields populated depend on the `transaction_details` mode requested:

    * `"signatures"` mode (API default) populates `signature`, `err`, `memo`, and `confirmation_status`.
    * `"full"` mode populates `transaction` and `meta` instead.

    Fields outside the active mode are `None`.

    Attributes:
        slot: slot containing the block with this transaction. Always present.
        transaction_index: zero-based index of the transaction within its block.
            Always present. Helius also returns it from `getSignaturesForAddress` and
            `getTransaction`, where it is not part of the standard Solana response.
        block_time: estimated production time as a Unix timestamp (seconds).
            `None` when the block time cannot be determined.
        signature: base58-encoded transaction signature. Populated only in `"signatures"` mode.
        err: transaction error object, or `None` if the transaction succeeded.
            Populated only in `"signatures"` mode.
        memo: memo attached to the transaction, or `None` if no memo. Populated only
            in `"signatures"` mode.
        confirmation_status: cluster confirmation status (`"finalized"`, `"confirmed"`).
            Populated only in `"signatures"` mode.
        transaction: full transaction payload (message, signatures, instructions) in the
            shape returned by Solana's `getTransaction` RPC method. Populated only in
            `"full"` mode. Encoding follows the body's `encoding` parameter.
        meta: transaction metadata (fee, pre/post balances, inner instructions, log
            messages, etc.) in the shape returned by Solana's `getTransaction` RPC
            method. Populated only in `"full"` mode.
    """
    model_config = ConfigDict(populate_by_name = True)

    slot: int
    transaction_index: int = Field(alias = "transactionIndex")
    block_time: int | None = Field(default = None, alias = "blockTime")
    signature: str | None = None
    err: dict | None = None
    memo: str | None = None
    confirmation_status: str | None = Field(default = None, alias = "confirmationStatus")
    transaction: dict | None = None
    meta: dict | None = None


class TransactionForAddressList(BaseModel):
    """
    Paginated list of transactions returned inside the `getTransactionsForAddress`
    JSON-RPC result.

    Attributes:
        data: list of transaction items for the current page, ordered as requested
            by `sort_order`.
        pagination_token: cursor (format `"slot:position"`) to retrieve the next page,
            or `None` when no further pages remain.
    """
    model_config = ConfigDict(populate_by_name = True)

    data: list[TransactionForAddressItem]
    pagination_token: str | None = Field(default = None, alias = "paginationToken")


class PostGetTransactionsForAddressResponse(BaseModel):
    """JSON-RPC 2.0 response for the `getTransactionsForAddress` RPC method."""
    jsonrpc: str
    id: str | int
    result: TransactionForAddressList


# ─── getSignaturesForAddress schemas ───────────────────────────────────────────

class PostGetSignaturesForAddressBody(BaseModel):
    """
    Request body (the `config` object) for the standard Solana `getSignaturesForAddress`
    RPC method.

    The queried `address` is passed as the first positional parameter of the JSON-RPC
    call and is therefore handled separately by the
    [`Helius._post_get_signatures_for_address`][cyhole.helius.interaction.Helius._post_get_signatures_for_address]
    method; every field of this body model is optional.

    Results are always returned newest first; walk further back in time by passing the
    last signature of a page as `before` on the next call.

    Attributes:
        limit: maximum number of signatures returned, between `1` and `1000`.
            API default: `1000`.
        before: base58-encoded transaction signature to start searching backwards from
            (exclusive). `None` starts from the most recent confirmed transaction.
        until: base58-encoded transaction signature to stop at (exclusive): the search
            stops **before** reaching it, so the signature itself is not returned.
            `None` searches until `limit` is reached or the history ends.
        commitment: data commitment level. Accepts the values of
            [`HeliusCommitment`][cyhole.helius.param.HeliusCommitment] (`"finalized"`,
            `"confirmed"`). API default: `"finalized"` (`"processed"` is **not** supported).
        min_context_slot: minimum slot at which the request may be evaluated.
            `None` means no constraint.
    """
    model_config = ConfigDict(populate_by_name = True)

    limit: int | None = Field(default = None, ge = 1, le = 1000)
    before: str | None = None
    until: str | None = None
    commitment: str | None = None
    min_context_slot: int | None = Field(default = None, alias = "minContextSlot")


class SignatureForAddressItem(BaseModel):
    """
    A single signature record returned by `getSignaturesForAddress`.

    It identifies one transaction that referenced the queried address, without its
    payload; fetch the full transaction with `getTransaction` when needed.

    Attributes:
        signature: base58-encoded transaction signature.
        slot: slot containing the block with this transaction.
        err: transaction error, or `None` if the transaction succeeded. Its shape follows
            Solana's `TransactionError`: a string (e.g. `"AccountInUse"`) or an object
            (e.g. `{"InstructionError": [0, {"Custom": 1}]}`).
        memo: memo attached to the transaction, or `None` if no memo is present.
        block_time: estimated production time as a Unix timestamp (seconds).
            `None` when the block time is not available.
        confirmation_status: cluster confirmation status of the transaction
            (`"processed"`, `"confirmed"`, `"finalized"`). `None` when the node does
            not report it.
        transaction_index: zero-based index of the transaction within its block.
            Returned by Helius on top of the standard Solana fields; `None` when the
            node does not report it.
    """
    model_config = ConfigDict(populate_by_name = True)

    signature: str
    slot: int
    err: Any | None = None
    memo: str | None = None
    block_time: int | None = Field(default = None, alias = "blockTime")
    confirmation_status: str | None = Field(default = None, alias = "confirmationStatus")
    transaction_index: int | None = Field(default = None, alias = "transactionIndex")


class PostGetSignaturesForAddressResponse(BaseModel):
    """
    JSON-RPC 2.0 response for the `getSignaturesForAddress` RPC method.

    Attributes:
        jsonrpc: JSON-RPC protocol version (`"2.0"`).
        id: identifier of the request this response answers.
        result: signatures of the transactions that referenced the address, newest
            first. Empty when the address has no transactions in the requested range.
    """
    jsonrpc: str
    id: str | int
    result: list[SignatureForAddressItem]


# ─── getTransaction schemas ────────────────────────────────────────────────────

class PostGetTransactionBody(BaseModel):
    """
    Request body (the `config` object) for the standard Solana `getTransaction` RPC method.

    The `signature` is passed as the first positional parameter of the JSON-RPC call and
    is therefore handled separately by the
    [`Helius._post_get_transaction`][cyhole.helius.interaction.Helius._post_get_transaction]
    method; every field of this body model is optional.

    Attributes:
        encoding: encoding of the returned `transaction`. Accepts `"json"` or
            `"jsonParsed"` from [`HeliusEncoding`][cyhole.helius.param.HeliusEncoding].
            API default: `"json"`. `"jsonParsed"` decodes the instructions of known
            programs (System, SPL Token, ...). The binary encodings (`"base58"`,
            `"base64"`) return the transaction as a `[data, encoding]` array, which
            [`TransactionWithMeta`][cyhole.helius.schema.TransactionWithMeta] does not
            model: do not use them with this method.
        commitment: data commitment level. Accepts the values of
            [`HeliusCommitment`][cyhole.helius.param.HeliusCommitment] (`"finalized"`,
            `"confirmed"`). API default: `"finalized"` (`"processed"` is **not** supported).
        max_supported_transaction_version: highest transaction version to return. Set it
            to `0` to receive both legacy and versioned (v0) transactions. When `None`,
            only legacy transactions are returned and requesting a versioned one makes
            the RPC answer with an error instead of a result.
    """
    model_config = ConfigDict(populate_by_name = True)

    encoding: str | None = None
    commitment: str | None = None
    max_supported_transaction_version: int | None = Field(default = None, alias = "maxSupportedTransactionVersion")


class TransactionMeta(BaseModel):
    """
    Status metadata of a confirmed transaction returned by `getTransaction`
    (Solana's `meta` object).

    Balances are expressed in lamports (1 SOL = 10^9 lamports) and listed in the same
    order as the transaction's account keys. Fields not modelled here are ignored.

    Attributes:
        err: transaction error, or `None` if the transaction succeeded. Its shape follows
            Solana's `TransactionError`: a string or an object such as
            `{"InstructionError": [0, {"Custom": 1}]}`.
        status: legacy status object (`{"Ok": null}` or `{"Err": ...}`), deprecated by
            Solana in favour of `err`. `None` when not reported.
        fee: fee charged for the transaction, in lamports.
        pre_balances: account balances before the transaction was processed, in lamports.
        post_balances: account balances after the transaction was processed, in lamports.
        pre_token_balances: SPL token balances before the transaction, one object per
            token account touched (`accountIndex`, `mint`, `owner`, `programId`,
            `uiTokenAmount`). `None` when balance recording was disabled.
        post_token_balances: SPL token balances after the transaction, same shape as
            `pre_token_balances`. `None` when balance recording was disabled.
        inner_instructions: instructions invoked by the transaction's programs (CPIs),
            grouped by the index of the top-level instruction that issued them. `None`
            when inner-instruction recording was disabled.
        log_messages: program log lines emitted during execution. `None` when log
            recording was disabled.
        rewards: rewards credited in this transaction (`pubkey`, `lamports`,
            `postBalance`, `rewardType`, `commission`). `None` when not reported.
        loaded_addresses: accounts loaded from address lookup tables by a versioned
            transaction, as `{"writable": [...], "readonly": [...]}`. `None` for
            transactions that predate the field.
        return_data: data returned by the last program that called `set_return_data`,
            as `{"programId": ..., "data": [base64, "base64"]}`. `None` when no program
            returned data.
        compute_units_consumed: compute units consumed by the transaction. `None` for
            transactions that predate the field.
        cost_units: cost units the scheduler charged to the block for the transaction.
            `None` when not reported.
    """
    model_config = ConfigDict(populate_by_name = True)

    err: Any | None = None
    status: dict[str, Any] | None = None
    fee: int
    pre_balances: list[int] = Field(alias = "preBalances")
    post_balances: list[int] = Field(alias = "postBalances")
    pre_token_balances: list[dict[str, Any]] | None = Field(default = None, alias = "preTokenBalances")
    post_token_balances: list[dict[str, Any]] | None = Field(default = None, alias = "postTokenBalances")
    inner_instructions: list[dict[str, Any]] | None = Field(default = None, alias = "innerInstructions")
    log_messages: list[str] | None = Field(default = None, alias = "logMessages")
    rewards: list[dict[str, Any]] | None = None
    loaded_addresses: dict[str, Any] | None = Field(default = None, alias = "loadedAddresses")
    return_data: dict[str, Any] | None = Field(default = None, alias = "returnData")
    compute_units_consumed: int | None = Field(default = None, alias = "computeUnitsConsumed")
    cost_units: int | None = Field(default = None, alias = "costUnits")


class TransactionWithMeta(BaseModel):
    """
    A confirmed transaction returned by `getTransaction`, with its status metadata.

    Attributes:
        slot: slot this transaction was processed in.
        block_time: estimated production time as a Unix timestamp (seconds).
            `None` when the block time is not available.
        version: transaction version: `"legacy"` for legacy transactions, `0` for
            versioned (v0) transactions. `None` when `max_supported_transaction_version`
            was not set in the request.
        transaction_index: zero-based index of the transaction within its block.
            Returned by Helius on top of the standard Solana fields; `None` when the
            node does not report it.
        transaction: the transaction itself (`signatures` and `message`, with account
            keys, recent blockhash and instructions). Kept as a plain dictionary because
            its shape depends on the requested `encoding`: with `"jsonParsed"` the
            account keys are objects and known instructions carry a `parsed` field.
        meta: transaction status metadata — see
            [`TransactionMeta`][cyhole.helius.schema.TransactionMeta]. `None` when the
            node did not record it.
    """
    model_config = ConfigDict(populate_by_name = True)

    slot: int
    block_time: int | None = Field(default = None, alias = "blockTime")
    version: int | str | None = None
    transaction_index: int | None = Field(default = None, alias = "transactionIndex")
    transaction: dict[str, Any]
    meta: TransactionMeta | None = None


class PostGetTransactionResponse(BaseModel):
    """
    JSON-RPC 2.0 response for the `getTransaction` RPC method.

    Attributes:
        jsonrpc: JSON-RPC protocol version (`"2.0"`).
        id: identifier of the request this response answers.
        result: the confirmed transaction, or `None` when the signature is not found
            (unknown signature, or a transaction not yet confirmed at the requested
            commitment). The field is required: a JSON-RPC error answer, which carries
            no `result`, fails validation instead of reading as "not found".
    """
    jsonrpc: str
    id: str | int
    result: TransactionWithMeta | None


# ─── getAccountInfo / getMultipleAccounts schemas ──────────────────────────────

class AccountDataSlice(BaseModel):
    """
    Part of the account data to return, for the `getAccountInfo` and
    `getMultipleAccounts` RPC methods. Only available with the binary encodings.

    Attributes:
        offset: byte offset where the returned data starts.
        length: number of bytes to return.
    """
    offset: int = Field(ge = 0)
    length: int = Field(ge = 0)


class PostGetAccountInfoBody(BaseModel):
    """
    Request body (the `config` object) for the standard Solana `getAccountInfo` and
    `getMultipleAccounts` RPC methods.

    The address (or the list of addresses) is passed as the first positional parameter
    of the JSON-RPC call and is therefore handled separately by the
    [`Helius._post_get_account_info`][cyhole.helius.interaction.Helius._post_get_account_info]
    method; every field of this body model is optional.

    Attributes:
        encoding: encoding of the returned account `data`. Accepts the values of
            [`HeliusAccountEncoding`][cyhole.helius.param.HeliusAccountEncoding]
            (`"base58"`, `"base64"`, `"base64+zstd"`, `"jsonParsed"`). Set it explicitly.
            When `None`, `getAccountInfo` answers in legacy base58 (the data as a plain
            string, and a JSON-RPC error for accounts larger than 128 bytes), while
            `getMultipleAccounts` answers in base64.
        commitment: data commitment level. Accepts the values of
            [`HeliusCommitment`][cyhole.helius.param.HeliusCommitment]. API default:
            `"finalized"`.
        data_slice: return only part of the data — see
            [`AccountDataSlice`][cyhole.helius.schema.AccountDataSlice]. `None` returns
            the whole data. Only available with the binary encodings.
        min_context_slot: minimum slot the request can be evaluated at. `None` if not used.
    """
    model_config = ConfigDict(populate_by_name = True)

    encoding: str | None = None
    commitment: str | None = None
    data_slice: AccountDataSlice | None = Field(default = None, alias = "dataSlice")
    min_context_slot: int | None = Field(default = None, alias = "minContextSlot")


class RpcResponseContext(BaseModel):
    """
    Context of a standard Solana RPC answer: the slot the answer was read at.

    Attributes:
        slot: slot at which the node evaluated the request.
        api_version: version of the node software. `None` when the node does not report it.
    """
    model_config = ConfigDict(populate_by_name = True)

    slot: int
    api_version: str | None = Field(default = None, alias = "apiVersion")


class AccountInfo(BaseModel):
    """
    State of one Solana account, as returned by `getAccountInfo` and `getMultipleAccounts`.

    Attributes:
        lamports: balance of the account in lamports (1 SOL = 10^9 lamports).
        owner: base58-encoded address of the program that owns the account.
        data: the account data. A `[data, encoding]` pair when an encoding is requested
            (`"base58"`, `"base64"`, `"base64+zstd"`); a JSON object with `program`,
            `parsed` and `space` for `"jsonParsed"` when the node can decode the account,
            otherwise the base64 pair. A plain base58 string when `getAccountInfo` is
            called without an encoding.
        executable: whether the account holds a program.
        rent_epoch: epoch at which the account next owes rent. Rent-exempt accounts
            report the u64 maximum (`18446744073709551615`).
        space: size of the account data in bytes. `None` when the node does not report it.
    """
    model_config = ConfigDict(populate_by_name = True)

    lamports: int
    owner: str
    data: list[str] | dict[str, Any] | str
    executable: bool
    rent_epoch: int = Field(alias = "rentEpoch")
    space: int | None = None


class AccountInfoResult(BaseModel):
    """
    Result of the `getAccountInfo` RPC method.

    Attributes:
        context: slot the answer was read at — see
            [`RpcResponseContext`][cyhole.helius.schema.RpcResponseContext].
        value: the account — see [`AccountInfo`][cyhole.helius.schema.AccountInfo] — or
            `None` when the account does not exist (never funded, or closed).
    """
    context: RpcResponseContext
    value: AccountInfo | None


class PostGetAccountInfoResponse(BaseModel):
    """
    JSON-RPC 2.0 response for the `getAccountInfo` RPC method.

    Attributes:
        jsonrpc: JSON-RPC protocol version (`"2.0"`).
        id: identifier of the request this response answers.
        result: context and account — see
            [`AccountInfoResult`][cyhole.helius.schema.AccountInfoResult]. The field is
            required: a JSON-RPC error answer, which carries no `result`, fails validation
            instead of reading as a missing account.
    """
    jsonrpc: str
    id: str | int
    result: AccountInfoResult


class MultipleAccountsResult(BaseModel):
    """
    Result of the `getMultipleAccounts` RPC method.

    Attributes:
        context: slot the answer was read at — see
            [`RpcResponseContext`][cyhole.helius.schema.RpcResponseContext]. All the
            accounts are read at this same slot.
        value: one entry per requested address, in the request's order: the account — see
            [`AccountInfo`][cyhole.helius.schema.AccountInfo] — or `None` when that
            account does not exist (never funded, or closed).
    """
    context: RpcResponseContext
    value: list[AccountInfo | None]


class PostGetMultipleAccountsResponse(BaseModel):
    """
    JSON-RPC 2.0 response for the `getMultipleAccounts` RPC method.

    Attributes:
        jsonrpc: JSON-RPC protocol version (`"2.0"`).
        id: identifier of the request this response answers.
        result: context and accounts — see
            [`MultipleAccountsResult`][cyhole.helius.schema.MultipleAccountsResult]. The
            field is required: a JSON-RPC error answer, which carries no `result`, fails
            validation.
    """
    jsonrpc: str
    id: str | int
    result: MultipleAccountsResult


# ─── getBalance schemas ────────────────────────────────────────────────────────

class PostGetBalanceBody(BaseModel):
    """
    Request body (the `config` object) for the standard Solana `getBalance` RPC method.

    The queried address is passed as the first positional parameter of the JSON-RPC
    call and is therefore handled separately by the
    [`Helius._post_get_balance`][cyhole.helius.interaction.Helius._post_get_balance]
    method; every field of this body model is optional.

    Attributes:
        commitment: data commitment level. Accepts the values of
            [`HeliusCommitment`][cyhole.helius.param.HeliusCommitment]. API default:
            `"finalized"`.
        min_context_slot: minimum slot the request can be evaluated at. `None` if not used.
    """
    model_config = ConfigDict(populate_by_name = True)

    commitment: str | None = None
    min_context_slot: int | None = Field(default = None, alias = "minContextSlot")


class BalanceResult(BaseModel):
    """
    Result of the `getBalance` RPC method.

    Attributes:
        context: slot the balance was read at — see
            [`RpcResponseContext`][cyhole.helius.schema.RpcResponseContext].
        value: balance of the account in lamports (1 SOL = 10^9 lamports). `0` for an
            account that does not exist (never funded, or closed): the RPC does not
            tell a missing account from an empty one.
    """
    context: RpcResponseContext
    value: int


class PostGetBalanceResponse(BaseModel):
    """
    JSON-RPC 2.0 response for the `getBalance` RPC method.

    Attributes:
        jsonrpc: JSON-RPC protocol version (`"2.0"`).
        id: identifier of the request this response answers.
        result: context and balance — see
            [`BalanceResult`][cyhole.helius.schema.BalanceResult]. The field is
            required: a JSON-RPC error answer, which carries no `result`, fails
            validation instead of reading as a zero balance.
    """
    jsonrpc: str
    id: str | int
    result: BalanceResult


# ─── getTokenAccountsByOwner schemas ───────────────────────────────────────────

class PostGetTokenAccountsByOwnerBody(BaseModel):
    """
    Request body for the standard Solana `getTokenAccountsByOwner` RPC method: the
    filter that picks the accounts and the `config` object.

    The owner's address is passed as the first positional parameter of the JSON-RPC
    call and is therefore handled separately by the
    [`Helius._post_get_token_accounts_by_owner`][cyhole.helius.interaction.Helius._post_get_token_accounts_by_owner]
    method. Exactly one of `mint` and `program_id` must be set: the RPC requires a
    filter and takes only one, so the model refuses both or neither with a
    `pydantic.ValidationError`. The other fields form the `config` object.

    Attributes:
        mint: base58-encoded address of a token mint: return only the owner's accounts
            of this token. `None` when filtering by `program_id`.
        program_id: base58-encoded address of a token program: return all the owner's
            accounts of this program. Accepts the values of
            [`HeliusTokenProgram`][cyhole.helius.param.HeliusTokenProgram] (Token or
            Token-2022). `None` when filtering by `mint`.
        encoding: encoding of the returned account `data`. Accepts the values of
            [`HeliusAccountEncoding`][cyhole.helius.param.HeliusAccountEncoding].
            Defaults to `"jsonParsed"`, which decodes every account into a
            [`ParsedTokenAccountData`][cyhole.helius.schema.ParsedTokenAccountData]
            (mint, amount, decimals, state, ...). The binary encodings return the raw
            data as a `[data, encoding]` pair instead. Set it to `None` to send no
            encoding and get the API default, base58.
        commitment: data commitment level. Accepts the values of
            [`HeliusCommitment`][cyhole.helius.param.HeliusCommitment]. API default:
            `"finalized"`.
        data_slice: return only part of the data — see
            [`AccountDataSlice`][cyhole.helius.schema.AccountDataSlice]. `None` returns
            the whole data. Only available with the binary encodings.
        min_context_slot: minimum slot the request can be evaluated at. `None` if not used.
        changed_since_slot: return only the accounts modified at or after this slot, a
            Helius addition to the standard method for incremental reads. `None`
            returns every account.
    """
    model_config = ConfigDict(populate_by_name = True)

    mint: str | None = None
    program_id: str | None = Field(default = None, alias = "programId")
    encoding: str | None = "jsonParsed"
    commitment: str | None = None
    data_slice: AccountDataSlice | None = Field(default = None, alias = "dataSlice")
    min_context_slot: int | None = Field(default = None, alias = "minContextSlot")
    changed_since_slot: int | None = Field(default = None, alias = "changedSinceSlot")

    @model_validator(mode = "after")
    def _check_one_filter(self) -> Self:
        """
        Refuse a body that sets both filters or neither.

        Returns:
            Self: the body itself, when exactly one filter is set.

        Raises:
            ValueError: both `mint` and `program_id` are set, or neither is.
        """
        if (self.mint is None) == (self.program_id is None):
            raise ValueError("getTokenAccountsByOwner takes exactly one filter: set either mint or program_id")
        return self


class UiTokenAmount(BaseModel):
    """
    An amount of tokens as decoded by the node, in raw units and in decimal form.

    Attributes:
        amount: amount in the token's smallest unit, as an integer. The RPC sends it
            as a string, to keep amounts above 2^53 exact; it is read into an `int`.
        decimals: number of decimals of the token's mint: the decimal amount is
            `amount / 10 ** decimals`.
        ui_amount: decimal amount as a float, which can lose precision. `None` when the
            node does not report it (deprecated by Solana in favour of
            `ui_amount_string`).
        ui_amount_string: decimal amount as an exact string, e.g. `"1.5"`.
    """
    model_config = ConfigDict(populate_by_name = True)

    amount: int
    decimals: int
    ui_amount: float | None = Field(default = None, alias = "uiAmount")
    ui_amount_string: str = Field(alias = "uiAmountString")


class ParsedTokenAccountInfo(BaseModel):
    """
    Fields of an SPL token account, decoded by the node with the `jsonParsed` encoding.

    Fields not modelled here are ignored.

    Attributes:
        is_native: whether the account holds wrapped SOL (the native mint
            `So11111111111111111111111111111111111111112`).
        mint: base58-encoded address of the token mint the account holds.
        owner: base58-encoded address of the wallet that owns the tokens (the account's
            authority), not the token program; the program is the account's `owner`
            in [`OwnedTokenAccountInfo`][cyhole.helius.schema.OwnedTokenAccountInfo].
        state: state of the account, one of the values of
            [`HeliusTokenAccountState`][cyhole.helius.param.HeliusTokenAccountState]
            (`"uninitialized"`, `"initialized"`, `"frozen"`).
        token_amount: balance of the account — see
            [`UiTokenAmount`][cyhole.helius.schema.UiTokenAmount]. An empty account has
            an `amount` of `0`.
        delegate: base58-encoded address allowed to spend part of the balance. `None`
            when no delegate is set.
        delegated_amount: amount the delegate may still spend — see
            [`UiTokenAmount`][cyhole.helius.schema.UiTokenAmount]. `None` when no
            delegate is set.
        close_authority: base58-encoded address allowed to close the account in place
            of the owner. `None` when the owner is the only one.
        rent_exempt_reserve: lamports kept for rent in a wrapped SOL account, as a
            [`UiTokenAmount`][cyhole.helius.schema.UiTokenAmount] with 9 decimals.
            `None` for every other account.
        extensions: Token-2022 extensions of the account, one object each with its
            `extension` name and, for some, its `state` (e.g.
            `{"extension": "immutableOwner"}`). `None` for accounts of the original
            Token program.
    """
    model_config = ConfigDict(populate_by_name = True)

    is_native: bool = Field(alias = "isNative")
    mint: str
    owner: str
    state: str
    token_amount: UiTokenAmount = Field(alias = "tokenAmount")
    delegate: str | None = None
    delegated_amount: UiTokenAmount | None = Field(default = None, alias = "delegatedAmount")
    close_authority: str | None = Field(default = None, alias = "closeAuthority")
    rent_exempt_reserve: UiTokenAmount | None = Field(default = None, alias = "rentExemptReserve")
    extensions: list[dict[str, Any]] | None = None


class ParsedTokenAccount(BaseModel):
    """
    The `parsed` object of a token account decoded with the `jsonParsed` encoding.

    Attributes:
        info: the decoded fields — see
            [`ParsedTokenAccountInfo`][cyhole.helius.schema.ParsedTokenAccountInfo].
        type: kind of the decoded account: `"account"` for a token account.
    """
    info: ParsedTokenAccountInfo
    type: str


class ParsedTokenAccountData(BaseModel):
    """
    The `data` of a token account decoded with the `jsonParsed` encoding.

    Attributes:
        program: name of the program that owns the account: `"spl-token"` for the Token
            program, `"spl-token-2022"` for Token-2022.
        parsed: the decoded account — see
            [`ParsedTokenAccount`][cyhole.helius.schema.ParsedTokenAccount].
        space: size of the account data in bytes: 165 for a Token account, more for a
            Token-2022 account with extensions.
    """
    program: str
    parsed: ParsedTokenAccount
    space: int


class OwnedTokenAccountInfo(BaseModel):
    """
    State of one token account, as returned by `getTokenAccountsByOwner`.

    Attributes:
        lamports: balance of the account in lamports (1 SOL = 10^9 lamports): the rent
            deposit, given back to the owner when the account is closed (plus the
            wrapped SOL of a native account).
        owner: base58-encoded address of the token program that owns the account, one
            of the values of [`HeliusTokenProgram`][cyhole.helius.param.HeliusTokenProgram].
            Instructions on the account, closing it for example, go to this program.
        data: the account data. With the `"jsonParsed"` encoding (the body's default) a
            [`ParsedTokenAccountData`][cyhole.helius.schema.ParsedTokenAccountData];
            with a binary encoding a `[data, encoding]` pair; a plain base58 string when
            no encoding is sent.
        executable: whether the account holds a program; always `False` for a token
            account.
        rent_epoch: epoch at which the account next owes rent. Rent-exempt accounts
            report the u64 maximum (`18446744073709551615`).
        space: size of the account data in bytes. `None` when the node does not report it.
    """
    model_config = ConfigDict(populate_by_name = True)

    lamports: int
    owner: str
    data: ParsedTokenAccountData | list[str] | str
    executable: bool
    rent_epoch: int = Field(alias = "rentEpoch")
    space: int | None = None


class OwnedTokenAccount(BaseModel):
    """
    One token account returned by `getTokenAccountsByOwner`: its address and its state.

    Attributes:
        pubkey: base58-encoded address of the token account.
        account: state of the account — see
            [`OwnedTokenAccountInfo`][cyhole.helius.schema.OwnedTokenAccountInfo].
    """
    pubkey: str
    account: OwnedTokenAccountInfo


class TokenAccountsByOwnerResult(BaseModel):
    """
    Result of the `getTokenAccountsByOwner` RPC method.

    Attributes:
        context: slot the accounts were read at — see
            [`RpcResponseContext`][cyhole.helius.schema.RpcResponseContext].
        value: the owner's token accounts matching the filter, empty accounts
            included — see [`OwnedTokenAccount`][cyhole.helius.schema.OwnedTokenAccount].
            Empty when the owner has none. The order is not specified.
    """
    context: RpcResponseContext
    value: list[OwnedTokenAccount]


class PostGetTokenAccountsByOwnerResponse(BaseModel):
    """
    JSON-RPC 2.0 response for the `getTokenAccountsByOwner` RPC method.

    Attributes:
        jsonrpc: JSON-RPC protocol version (`"2.0"`).
        id: identifier of the request this response answers.
        result: context and accounts — see
            [`TokenAccountsByOwnerResult`][cyhole.helius.schema.TokenAccountsByOwnerResult].
            The field is required: a JSON-RPC error answer, which carries no `result`,
            fails validation instead of reading as an owner with no accounts.
    """
    jsonrpc: str
    id: str | int
    result: TokenAccountsByOwnerResult


# ─── simulateTransaction schemas ───────────────────────────────────────────────

class SimulateTransactionAccounts(BaseModel):
    """
    The `accounts` option of `simulateTransaction`: accounts whose state after the
    simulation the node returns in `value.accounts`, in the same order.

    Attributes:
        addresses: base58-encoded addresses of the accounts to return.
        encoding: encoding of the returned account data: `"base64"`, `"base64+zstd"`
            or `"jsonParsed"`. API default: `"base64"`.
    """
    model_config = ConfigDict(populate_by_name = True)

    addresses: list[str]
    encoding: str | None = None


class PostSimulateTransactionBody(BaseModel):
    """
    Request body (the `config` object) for the standard Solana `simulateTransaction`
    RPC method.

    The transaction is passed as the first positional parameter of the JSON-RPC call
    and is therefore handled separately by the
    [`Helius._post_simulate_transaction`][cyhole.helius.interaction.Helius._post_simulate_transaction]
    method; every field of this body model is optional.

    Attributes:
        encoding: encoding of the transaction passed: `"base64"` or `"base58"`
            (deprecated). API default: `"base58"`, so a base64 transaction needs
            `"base64"` here; the method's default body sets it.
        sig_verify: if `True`, the signatures are verified. Conflicts with
            `replace_recent_blockhash`. API default: `False`.
        replace_recent_blockhash: if `True`, the transaction's recent blockhash is
            replaced with the most recent one, so a transaction whose blockhash has
            expired can still be simulated. Conflicts with `sig_verify`. API default:
            `False`.
        commitment: commitment level of the bank the simulation runs on. Accepts the
            values of [`HeliusCommitment`][cyhole.helius.param.HeliusCommitment].
            API default: `"finalized"`.
        min_context_slot: minimum slot the request can be evaluated at. `None` if not used.
        inner_instructions: if `True`, the answer includes the inner instructions.
            API default: `False`.
        accounts: accounts to return after the simulation — see
            [`SimulateTransactionAccounts`][cyhole.helius.schema.SimulateTransactionAccounts].
    """
    model_config = ConfigDict(populate_by_name = True)

    encoding: str | None = None
    sig_verify: bool | None = Field(default = None, alias = "sigVerify")
    replace_recent_blockhash: bool | None = Field(default = None, alias = "replaceRecentBlockhash")
    commitment: str | None = None
    min_context_slot: int | None = Field(default = None, alias = "minContextSlot")
    inner_instructions: bool | None = Field(default = None, alias = "innerInstructions")
    accounts: SimulateTransactionAccounts | None = None

    @model_validator(mode = "after")
    def check_signatures_or_blockhash(self) -> Self:
        if self.sig_verify and self.replace_recent_blockhash:
            raise ValueError("sig_verify and replace_recent_blockhash cannot both be set: the RPC refuses it.")
        return self


class SimulatedTransaction(BaseModel):
    """
    What a simulated transaction would have done: the `value` of the
    `simulateTransaction` answer.

    Balances are in lamports and follow the order of the transaction's account keys,
    the static ones first, then those loaded from address lookup tables (writable, then
    read-only, as in `loaded_addresses`). Fields not modelled here are ignored. Nodes
    older than Agave 2.2 do not return `fee`, the balances and `loaded_addresses`:
    they read `None`.

    Attributes:
        err: why the transaction would fail, or `None` if it would succeed. Its shape
            follows Solana's `TransactionError`: a string such as
            `"InsufficientFundsForFee"` or an object such as
            `{"InstructionError": [4, {"Custom": 1}]}`.
        logs: program log lines. `None` when the transaction could not be run at all.
        accounts: the state of the accounts asked for in the body's `accounts`, in the
            same order; `None` for an account that would not exist. `None` when no
            accounts were asked for, and every entry `None` when the simulation failed.
        units_consumed: compute units the transaction would consume.
        loaded_accounts_data_size: bytes of account data the transaction would load.
        return_data: data returned by the last program that called `set_return_data`.
        inner_instructions: the inner instructions, when asked for.
        replacement_blockhash: the blockhash used, when `replace_recent_blockhash` was
            set, as `{"blockhash": ..., "lastValidBlockHeight": ...}`.
        fee: fee the transaction would pay, in lamports.
        pre_balances: account balances before, in lamports.
        post_balances: account balances after, in lamports.
        pre_token_balances: token balances before, one object per token account touched
            (`accountIndex`, `mint`, `owner`, `programId`, `uiTokenAmount`).
        post_token_balances: token balances after, same shape.
        loaded_addresses: accounts loaded from address lookup tables, as
            `{"writable": [...], "readonly": [...]}`.
    """
    model_config = ConfigDict(populate_by_name = True)

    err: Any | None = None
    logs: list[str] | None = None
    accounts: list[AccountInfo | None] | None = None
    units_consumed: int | None = Field(default = None, alias = "unitsConsumed")
    loaded_accounts_data_size: int | None = Field(default = None, alias = "loadedAccountsDataSize")
    return_data: dict[str, Any] | None = Field(default = None, alias = "returnData")
    inner_instructions: list[dict[str, Any]] | None = Field(default = None, alias = "innerInstructions")
    replacement_blockhash: dict[str, Any] | None = Field(default = None, alias = "replacementBlockhash")
    fee: int | None = None
    pre_balances: list[int] | None = Field(default = None, alias = "preBalances")
    post_balances: list[int] | None = Field(default = None, alias = "postBalances")
    pre_token_balances: list[dict[str, Any]] | None = Field(default = None, alias = "preTokenBalances")
    post_token_balances: list[dict[str, Any]] | None = Field(default = None, alias = "postTokenBalances")
    loaded_addresses: dict[str, Any] | None = Field(default = None, alias = "loadedAddresses")


class SimulateTransactionResult(BaseModel):
    """
    Result of the `simulateTransaction` RPC method.

    Attributes:
        context: slot the simulation ran at — see
            [`RpcResponseContext`][cyhole.helius.schema.RpcResponseContext].
        value: the simulation — see
            [`SimulatedTransaction`][cyhole.helius.schema.SimulatedTransaction].
    """
    context: RpcResponseContext
    value: SimulatedTransaction


class PostSimulateTransactionResponse(BaseModel):
    """
    JSON-RPC 2.0 response for the `simulateTransaction` RPC method.

    A transaction that would fail is not an error answer: `result.value.err` says why.
    A JSON-RPC error answer (a transaction that cannot be decoded, a bad option) carries
    no `result` and raises instead.

    Attributes:
        jsonrpc: JSON-RPC protocol version (`"2.0"`).
        id: identifier of the request this response answers.
        result: context and simulation — see
            [`SimulateTransactionResult`][cyhole.helius.schema.SimulateTransactionResult].
    """
    jsonrpc: str
    id: str | int
    result: SimulateTransactionResult


# ─── sendTransaction schemas ───────────────────────────────────────────────────

class PostSendTransactionBody(BaseModel):
    """
    Request body (the `config` object) for the standard Solana `sendTransaction` RPC
    method.

    The signed transaction is passed as the first positional parameter of the JSON-RPC
    call and is therefore handled separately by the
    [`Helius._post_send_transaction`][cyhole.helius.interaction.Helius._post_send_transaction]
    method; every field of this body model is optional.

    Attributes:
        encoding: encoding of the transaction passed: `"base64"` or `"base58"`
            (deprecated). API default: `"base58"`, so a base64 transaction needs
            `"base64"` here; the method's default body sets it.
        skip_preflight: if `True`, the node does not simulate the transaction before
            forwarding it. API default: `False`.
        preflight_commitment: commitment level of the preflight simulation. Accepts the
            values of [`HeliusCommitment`][cyhole.helius.param.HeliusCommitment].
        max_retries: how many times the node retries sending the transaction to the
            leader. `None` lets the node retry until the transaction lands or its
            blockhash expires.
        min_context_slot: minimum slot at which to perform the preflight simulation.
    """
    model_config = ConfigDict(populate_by_name = True)

    encoding: str | None = None
    skip_preflight: bool | None = Field(default = None, alias = "skipPreflight")
    preflight_commitment: str | None = Field(default = None, alias = "preflightCommitment")
    max_retries: int | None = Field(default = None, alias = "maxRetries", ge = 0)
    min_context_slot: int | None = Field(default = None, alias = "minContextSlot")


class PostSendTransactionResponse(BaseModel):
    """
    JSON-RPC 2.0 response for the `sendTransaction` RPC method.

    The answer comes as soon as the node accepts the transaction: it says nothing about
    whether it lands. Follow it with
    [`_post_get_signature_statuses`][cyhole.helius.interaction.Helius._post_get_signature_statuses].

    Attributes:
        jsonrpc: JSON-RPC protocol version (`"2.0"`).
        id: identifier of the request this response answers.
        result: the transaction's first signature, base58-encoded: its identifier.
    """
    jsonrpc: str
    id: str | int
    result: str


# ─── getSignatureStatuses schemas ──────────────────────────────────────────────

class PostGetSignatureStatusesBody(BaseModel):
    """
    Request body (the `config` object) for the standard Solana `getSignatureStatuses`
    RPC method.

    The signatures are passed as the first positional parameter of the JSON-RPC call
    and are therefore handled separately by the
    [`Helius._post_get_signature_statuses`][cyhole.helius.interaction.Helius._post_get_signature_statuses]
    method.

    Attributes:
        search_transaction_history: if `True`, the node also searches its ledger
            history, beyond the cache of recent statuses. API default: `False`.
    """
    model_config = ConfigDict(populate_by_name = True)

    search_transaction_history: bool | None = Field(default = None, alias = "searchTransactionHistory")


class SignatureStatus(BaseModel):
    """
    The status of one transaction, as `getSignatureStatuses` reports it.

    Attributes:
        slot: slot the transaction was processed in.
        confirmations: blocks confirmed since, or `None` once the block is rooted
            (finalized).
        err: why the transaction failed, or `None` if it succeeded. A failed transaction
            landed all the same: its fee was paid.
        confirmation_status: `"processed"`, `"confirmed"` or `"finalized"`.
        status: the deprecated form of `err`: `{"Ok": None}` or `{"Err": ...}`.
    """
    model_config = ConfigDict(populate_by_name = True)

    slot: int
    confirmations: int | None = None
    err: Any | None = None
    confirmation_status: str | None = Field(default = None, alias = "confirmationStatus")
    status: dict[str, Any] | None = None


class SignatureStatusesResult(BaseModel):
    """
    Result of the `getSignatureStatuses` RPC method.

    Attributes:
        context: slot the statuses were read at — see
            [`RpcResponseContext`][cyhole.helius.schema.RpcResponseContext].
        value: one entry per signature asked, in the same order:
            [`SignatureStatus`][cyhole.helius.schema.SignatureStatus], or `None` for a
            signature the node does not know (not yet seen, never sent, expired, or
            older than its cache when the history was not searched).
    """
    context: RpcResponseContext
    value: list[SignatureStatus | None]


class PostGetSignatureStatusesResponse(BaseModel):
    """
    JSON-RPC 2.0 response for the `getSignatureStatuses` RPC method.

    Attributes:
        jsonrpc: JSON-RPC protocol version (`"2.0"`).
        id: identifier of the request this response answers.
        result: context and statuses — see
            [`SignatureStatusesResult`][cyhole.helius.schema.SignatureStatusesResult].
    """
    jsonrpc: str
    id: str | int
    result: SignatureStatusesResult


# ─── getBlockHeight schemas ────────────────────────────────────────────────────

class PostGetBlockHeightBody(BaseModel):
    """
    Request body (the `config` object) for the standard Solana `getBlockHeight` RPC
    method. Every field is optional.

    Attributes:
        commitment: data commitment level. Accepts the values of
            [`HeliusCommitment`][cyhole.helius.param.HeliusCommitment]. API default:
            `"finalized"`.
        min_context_slot: minimum slot the request can be evaluated at. `None` if not used.
    """
    model_config = ConfigDict(populate_by_name = True)

    commitment: str | None = None
    min_context_slot: int | None = Field(default = None, alias = "minContextSlot")


class PostGetBlockHeightResponse(BaseModel):
    """
    JSON-RPC 2.0 response for the `getBlockHeight` RPC method.

    Attributes:
        jsonrpc: JSON-RPC protocol version (`"2.0"`).
        id: identifier of the request this response answers.
        result: the block height at the requested commitment. A transaction whose
            `lastValidBlockHeight` is below the finalized block height can no longer land.
    """
    jsonrpc: str
    id: str | int
    result: int


# ─── getLatestBlockhash schemas ────────────────────────────────────────────────

class PostGetLatestBlockhashBody(BaseModel):
    """
    Request body (the `config` object) for the standard Solana `getLatestBlockhash` RPC
    method. Every field is optional.

    Attributes:
        commitment: data commitment level. Accepts the values of
            [`HeliusCommitment`][cyhole.helius.param.HeliusCommitment]. API default:
            `"finalized"`.
        min_context_slot: minimum slot the request can be evaluated at. `None` if not used.
    """
    model_config = ConfigDict(populate_by_name = True)

    commitment: str | None = None
    min_context_slot: int | None = Field(default = None, alias = "minContextSlot")


class LatestBlockhash(BaseModel):
    """
    A recent blockhash and the last block height at which a transaction using it is valid.

    Attributes:
        blockhash: base58-encoded blockhash, to put in a transaction's message.
        last_valid_block_height: the last block height at which a transaction with this
            blockhash can be processed.
    """
    model_config = ConfigDict(populate_by_name = True)

    blockhash: str
    last_valid_block_height: int = Field(alias = "lastValidBlockHeight")


class LatestBlockhashResult(BaseModel):
    """
    Result of the `getLatestBlockhash` RPC method.

    Attributes:
        context: slot the blockhash was read at — see
            [`RpcResponseContext`][cyhole.helius.schema.RpcResponseContext].
        value: the blockhash — see [`LatestBlockhash`][cyhole.helius.schema.LatestBlockhash].
    """
    context: RpcResponseContext
    value: LatestBlockhash


class PostGetLatestBlockhashResponse(BaseModel):
    """
    JSON-RPC 2.0 response for the `getLatestBlockhash` RPC method.

    Attributes:
        jsonrpc: JSON-RPC protocol version (`"2.0"`).
        id: identifier of the request this response answers.
        result: context and blockhash — see
            [`LatestBlockhashResult`][cyhole.helius.schema.LatestBlockhashResult].
    """
    jsonrpc: str
    id: str | int
    result: LatestBlockhashResult
