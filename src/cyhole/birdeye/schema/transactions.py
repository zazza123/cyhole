
from pydantic import BaseModel, Field

# classes used on GET "Trades - Token" endpoint
class GetTradesTokenTradeToken(BaseModel):
    """
        One of the tokens of a trade, with the amount that moved.

        Attributes:
            symbol: ticker symbol of the token; `None` if unknown.
            decimals: number of decimal places used by the token.
            address: contract address of the token.
            amount: amount in the token's smallest units.
            ui_amount: amount in UI units (alias `uiAmount`).
            price: price of the token in USD in this trade; `None` when it cannot be computed.
            nearest_price: price of the token in USD closest in time to the trade (alias
                `nearestPrice`); `None` if not available.
            change_amount: change of the balance of the owner, in the token's smallest units and
                negative for what is paid (alias `changeAmount`); `None` for the trades that add or
                remove liquidity.
            ui_change_amount: same as `change_amount`, in UI units (alias `uiChangeAmount`).
            icon: URL of the token logo; `None` if not available.
            is_scaled_ui_token: `True` when the token is a scaled-UI-amount SPL token (alias
                `isScaledUiToken`); `None` if undetermined.
            multiplier: scaling multiplier of a scaled-UI-amount token; `None` when not applicable.
    """
    symbol: str | None = None
    decimals: int
    address: str
    amount: int
    ui_amount: float = Field(alias = "uiAmount")
    price: float | None = None
    nearest_price: float | None = Field(alias = "nearestPrice", default = None)
    change_amount: float | None = Field(alias = "changeAmount", default = None)
    ui_change_amount: float | None = Field(alias = "uiChangeAmount", default = None)
    icon: str | None = None
    is_scaled_ui_token: bool | None = Field(alias = "isScaledUiToken", default = None)
    multiplier: float | None = None

class GetTradesTokenTrade(BaseModel):
    """
        Single trade of a token. A swap has the two sides of the exchange (`trade_from` and
        `trade_to`, the same tokens as `base` and `quote`); a trade that adds or removes liquidity
        has `tokens` in their place.

        Attributes:
            trade_hash: signature of the transaction (alias `txHash`).
            tx_index: position of the transaction in its block (alias `txIndex`); `None` if not
                available.
            source: exchange where the trade happened.
            block_unix_time: unix-second timestamp of the block (alias `blockUnixTime`).
            trade_type: kind of trade, for example `swap`, `add` or `remove` (alias `txType`).
            owner: wallet that made the trade.
            pool_id: address of the pool used (alias `poolId`); `None` if not available.
            alias: label of the owner wallet; `None` if it has none.
            side: `buy` or `sell`, seen from the requested token; `None` when it is not a swap.
            base: base token of the pair; `None` when the trade is not a swap.
            quote: quote token of the pair; `None` when the trade is not a swap.
            trade_from: token paid by the owner (alias `from`); `None` when the trade is not a swap.
            trade_to: token received by the owner (alias `to`); `None` when the trade is not a swap.
            tokens: tokens added to the pool or removed from it; `None` for a swap.
            base_price: price of the base token in USD (alias `basePrice`); `None` if not available.
            quote_price: price of the quote token in USD (alias `quotePrice`); `None` if not
                available.
            price_pair: price of the pair, from the amounts traded (alias `pricePair`);
                `None` when the trade is not a swap.
            token_price: price of the requested token in USD (alias `tokenPrice`); `None` if not
                available.
    """
    trade_hash: str = Field(alias = "txHash")
    tx_index: int | None = Field(alias = "txIndex", default = None)
    source: str
    block_unix_time: int = Field(alias = "blockUnixTime")
    trade_type: str = Field(alias = "txType")
    owner: str
    pool_id: str | None = Field(alias = "poolId", default = None)
    alias: str | None = None
    side: str | None = None
    base: GetTradesTokenTradeToken | None = None
    quote: GetTradesTokenTradeToken | None = None
    trade_from: GetTradesTokenTradeToken | None = Field(alias = "from", default = None)
    trade_to: GetTradesTokenTradeToken | None = Field(alias = "to", default = None)
    tokens: list[GetTradesTokenTradeToken] | None = None
    base_price: float | None = Field(alias = "basePrice", default = None)
    quote_price: float | None = Field(alias = "quotePrice", default = None)
    price_pair: float | None = Field(alias = "pricePair", default = None)
    token_price: float | None = Field(alias = "tokenPrice", default = None)

class GetTradesTokenData(BaseModel):
    items: list[GetTradesTokenTrade]
    has_next: bool = Field(alias = "hasNext")

class GetTradesTokenResponse(BaseModel):
    """
        Model used to represent the **Trades - Token** endpoint from birdeye API.
    """
    data: GetTradesTokenData
    success: bool

# classes used on GET "Trades - Pair" endpoint
class GetTradesPairTradeToken(GetTradesTokenTradeToken):
    """
        One of the tokens of a trade in a pair. It has the fields of
        [`GetTradesTokenTradeToken`][cyhole.birdeye.schema.GetTradesTokenTradeToken] and the
        direction of the transfer.

        Attributes:
            type: kind of transfer, for example `transferChecked`; `None` for the trades that add or
                remove liquidity.
            type_swap: `from` for the token paid and `to` for the token received (alias
                `typeSwap`); `None` for the trades that add or remove liquidity.
    """
    type: str | None = None
    type_swap: str | None = Field(alias = "typeSwap", default = None)

class GetTradesPairTrade(BaseModel):
    """
        Single trade of a pair. A swap has `trade_from` and `trade_to`; a trade that adds or removes
        liquidity has `tokens` in their place.

        Attributes:
            trade_hash: signature of the transaction (alias `txHash`).
            tx_index: position of the transaction in its block (alias `txIndex`); `None` if not
                available.
            source: exchange where the trade happened.
            block_unix_time: unix-second timestamp of the block (alias `blockUnixTime`).
            trade_type: kind of trade, for example `swap`, `add` or `remove` (alias `txType`);
                `None` if not available.
            address: address of the pair.
            owner: wallet that made the trade.
            trade_from: token paid by the owner (alias `from`); `None` when the trade is not a swap.
            trade_to: token received by the owner (alias `to`); `None` when the trade is not a swap.
            tokens: tokens added to the pool or removed from it; `None` for a swap.
    """
    trade_hash: str = Field(alias = "txHash")
    tx_index: int | None = Field(alias = "txIndex", default = None)
    source: str
    block_unix_time: int = Field(alias = "blockUnixTime")
    trade_type: str | None = Field(alias = "txType", default = None)
    address: str
    owner: str
    trade_from: GetTradesPairTradeToken | None = Field(alias = "from", default = None)
    trade_to: GetTradesPairTradeToken | None = Field(alias = "to", default = None)
    tokens: list[GetTradesPairTradeToken] | None = None

class GetTradesPairData(BaseModel):
    items: list[GetTradesPairTrade]
    has_next: bool = Field(alias = "hasNext")

class GetTradesPairResponse(BaseModel):
    """
        Model used to represent the **Trades - Pair** endpoint from birdeye API.
    """
    data: GetTradesPairData
    success: bool

# classes used on GET "OHLCV - Token/Pair" endpoint
class GetOHLCVInterval(BaseModel):
    close: float = Field(alias = "c")
    high: float  = Field(alias = "h")
    low: float  = Field(alias = "l")
    open: float  = Field(alias = "o")
    unix_time: int  = Field(alias = "unixTime")

class GetOHLCVTokenPairInterval(GetOHLCVInterval):
    type: str
    address: str
    volume: float  = Field(alias = "v")

class GetOHLCVTokenPairData(BaseModel):
    items: list[GetOHLCVTokenPairInterval]

class GetOHLCVTokenPairResponse(BaseModel):
    """
        Model used to represent the **OHLCV - Token/Pair** endpoint from birdeye API.
    """
    data: GetOHLCVTokenPairData
    success: bool

# classes used on GET "OHLCV - Base/Quote" endpoint
class GetOHLCVBaseQuoteInterval(GetOHLCVInterval):
    """
        Candle of a base/quote pair.

        Attributes:
            open: price of the base token in quote tokens at the start of the interval (alias `o`).
            high: highest price in the interval (alias `h`).
            low: lowest price in the interval (alias `l`).
            close: price at the end of the interval (alias `c`).
            unix_time: unix-second timestamp of the start of the interval (alias `unixTime`).
            base_volume: volume traded in base tokens (alias `vBase`).
            quote_volume: volume traded in quote tokens (alias `vQuote`).
    """
    base_volume: float = Field(alias = "vBase")
    quote_volume: float = Field(alias = "vQuote")

class GetOHLCVBaseQuoteData(BaseModel):
    """
        Payload of the OHLCV - Base/Quote response.

        Attributes:
            items: candles of the pair, from the oldest.
            base_address: contract address of the base token (alias `baseAddress`).
            quote_address: contract address of the quote token (alias `quoteAddress`).
            type: length of the intervals, for example `15m` or `1H`.
    """
    items: list[GetOHLCVBaseQuoteInterval]
    base_address: str = Field(alias = "baseAddress")
    quote_address: str = Field(alias = "quoteAddress")
    type: str

class GetOHLCVBaseQuoteResponse(BaseModel):
    """
        Model used to represent the **OHLCV - Base/Quote** endpoint from birdeye API.

        Attributes:
            data: candles of the pair.
    """
    data: GetOHLCVBaseQuoteData



# classes used on GET "Token - Mint/Burn" endpoint
class GetV3TokenMintBurnTxsItem(BaseModel):
    """
        Single mint or burn transaction returned by the v3 Token - Mint/Burn endpoint.

        Attributes:
            common_type: kind of supply change, either `"mint"` or `"burn"`.
            tx_hash: signature of the on-chain transaction that performed the mint/burn.
            slot: Solana slot at which the transaction was processed.
            block_time: unix-second timestamp of the block containing the transaction.
            block_human_time: ISO-8601 timestamp of the same block as `block_time`.
            mint: contract address of the affected SPL token mint.
            program_id: address of the on-chain program that emitted the mint/burn instruction
                (usually the SPL Token program).
            amount: raw amount minted or burned, expressed in the token's smallest units (string).
            decimals: number of decimal places used by the token.
            ui_amount: UI-formatted amount (i.e. `amount` divided by `10 ** decimals`) as a number.
            ui_amount_string: UI-formatted amount as a string (preserves precision for very large values).
    """
    common_type: str
    tx_hash: str
    slot: int
    block_time: int
    block_human_time: str
    mint: str
    program_id: str
    amount: str
    decimals: int
    ui_amount: float
    ui_amount_string: str

class GetV3TokenMintBurnTxsData(BaseModel):
    """
        Payload of the v3 Token - Mint/Burn response.

        Attributes:
            items: list of mint/burn transactions matching the request, ranked per `sort_by` /
                `sort_type` (default: most recent first).
    """
    items: list[GetV3TokenMintBurnTxsItem]

class GetV3TokenMintBurnTxsResponse(BaseModel):
    """
        Model used to represent the **Token - Mint/Burn** endpoint from birdeye API.

        Attributes:
            data: payload containing the list of mint/burn transactions.
            success: `True` when the API call completed without errors.
    """
    data: GetV3TokenMintBurnTxsData
    success: bool
