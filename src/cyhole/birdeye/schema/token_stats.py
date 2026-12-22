from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from ._base import UnknownTokenResponse

# classes used on GET "Token - Overview" endpoint
class GetTokenOverviewData(BaseModel):
    """
        Token-level analytics payload returned by the Birdeye **Token - Overview** endpoint.

        The payload bundles identity (address, symbol, name, social links), pricing (current
        price plus history snapshots at 1m, 5m, 30m, 1h, 2h, 4h, 6h, 8h, 12h and 24h),
        liquidity, supply (total, circulating, number of holders), unique-wallet counts and
        per-side trade activity (sell, buy, volume both in token UI units and USD) for the
        trailing 1m, 5m, 30m, 1h, 2h, 4h, 8h and 24h windows. For every activity window
        Birdeye also returns the equivalent metric over the immediately preceding window
        (the `*_history` fields) and a precomputed percent change between the two.

        Attributes:
            address: contract address of the token.
            decimals: number of decimal places used by the token; `None` when Birdeye does not know the token.
            symbol: ticker symbol of the token; `None` when Birdeye does not know the token.
            name: human-readable name of the token; `None` when Birdeye does not know the token.
            market_cap: current market capitalisation of the token in USD; `None` when Birdeye cannot compute it. (alias `marketCap`)
            fdv: fully-diluted valuation of the token in USD; `None` when Birdeye cannot compute it.
            extensions: free-form dictionary of optional metadata (CoinGecko id, website, social links, etc.); individual values may be `None`, and the whole dict can be `None` when Birdeye has no extra metadata for the token.
            logo_uri: URL of the token logo; `None` if Birdeye does not have a logo for the token. (alias `logoURI`)
            liquidity: total on-chain liquidity of the token expressed in USD; `None` when Birdeye does not know the token.
            last_trade_unix_time: unix-second timestamp of the last observed trade involving the token; `None` if no trades have been recorded. (alias `lastTradeUnixTime`)
            last_trade_human_time: ISO-8601 timestamp of the last observed trade involving the token; `None` if no trades have been recorded. (alias `lastTradeHumanTime`)
            price: latest known price of the token expressed in USD; `None` if no price datapoint is available.
            history_1m_price: snapshot price of the token in USD at the start of the trailing 1m window; `None` if the API has no price datapoint for the start of that window. (alias `history1mPrice`)
            price_change_1m_percent: price change versus the start of the trailing 1m window, expressed in percent; `None` if the change cannot be computed. (alias `priceChange1mPercent`)
            history_5m_price: snapshot price of the token in USD at the start of the trailing 5m window; `None` if the API has no price datapoint for the start of that window. (alias `history5mPrice`)
            price_change_5m_percent: price change versus the start of the trailing 5m window, expressed in percent; `None` if the change cannot be computed. (alias `priceChange5mPercent`)
            history_30m_price: snapshot price of the token in USD at the start of the trailing 30m window; `None` if the API has no price datapoint for the start of that window. (alias `history30mPrice`)
            price_change_30m_percent: price change versus the start of the trailing 30m window, expressed in percent; `None` if the change cannot be computed. (alias `priceChange30mPercent`)
            history_1h_price: snapshot price of the token in USD at the start of the trailing 1h window; `None` if the API has no price datapoint for the start of that window. (alias `history1hPrice`)
            price_change_1h_percent: price change versus the start of the trailing 1h window, expressed in percent; `None` if the change cannot be computed. (alias `priceChange1hPercent`)
            history_2h_price: snapshot price of the token in USD at the start of the trailing 2h window; `None` if the API has no price datapoint for the start of that window. (alias `history2hPrice`)
            price_change_2h_percent: price change versus the start of the trailing 2h window, expressed in percent; `None` if the change cannot be computed. (alias `priceChange2hPercent`)
            history_4h_price: snapshot price of the token in USD at the start of the trailing 4h window; `None` if the API has no price datapoint for the start of that window. (alias `history4hPrice`)
            price_change_4h_percent: price change versus the start of the trailing 4h window, expressed in percent; `None` if the change cannot be computed. (alias `priceChange4hPercent`)
            history_6h_price: snapshot price of the token in USD at the start of the trailing 6h window; `None` if the API has no price datapoint for the start of that window. (alias `history6hPrice`)
            price_change_6h_percent: price change versus the start of the trailing 6h window, expressed in percent; `None` if the change cannot be computed. (alias `priceChange6hPercent`)
            history_8h_price: snapshot price of the token in USD at the start of the trailing 8h window; `None` if the API has no price datapoint for the start of that window. (alias `history8hPrice`)
            price_change_8h_percent: price change versus the start of the trailing 8h window, expressed in percent; `None` if the change cannot be computed. (alias `priceChange8hPercent`)
            history_12h_price: snapshot price of the token in USD at the start of the trailing 12h window; `None` if the API has no price datapoint for the start of that window. (alias `history12hPrice`)
            price_change_12h_percent: price change versus the start of the trailing 12h window, expressed in percent; `None` if the change cannot be computed. (alias `priceChange12hPercent`)
            history_24h_price: snapshot price of the token in USD at the start of the trailing 24h window; `None` if the API has no price datapoint for the start of that window. (alias `history24hPrice`)
            price_change_24h_percent: price change versus the start of the trailing 24h window, expressed in percent; `None` if the change cannot be computed. (alias `priceChange24hPercent`)
            unique_wallet_1m: count of unique wallets that traded the token during the trailing 1m window; `None` if Birdeye has not computed the metric for that window. (alias `uniqueWallet1m`)
            unique_wallet_history_1m: count of unique wallets that traded the token during the previous 1m window; `None` if not available. (alias `uniqueWalletHistory1m`)
            unique_wallet_1m_change_percent: percent change of unique wallets between the current and previous 1m windows; `None` if either window is missing. (alias `uniqueWallet1mChangePercent`)
            unique_wallet_5m: count of unique wallets that traded the token during the trailing 5m window; `None` if Birdeye has not computed the metric for that window. (alias `uniqueWallet5m`)
            unique_wallet_history_5m: count of unique wallets that traded the token during the previous 5m window; `None` if not available. (alias `uniqueWalletHistory5m`)
            unique_wallet_5m_change_percent: percent change of unique wallets between the current and previous 5m windows; `None` if either window is missing. (alias `uniqueWallet5mChangePercent`)
            unique_wallet_30m: count of unique wallets that traded the token during the trailing 30m window; `None` if Birdeye has not computed the metric for that window. (alias `uniqueWallet30m`)
            unique_wallet_history_30m: count of unique wallets that traded the token during the previous 30m window; `None` if not available. (alias `uniqueWalletHistory30m`)
            unique_wallet_30m_change_percent: percent change of unique wallets between the current and previous 30m windows; `None` if either window is missing. (alias `uniqueWallet30mChangePercent`)
            unique_wallet_1h: count of unique wallets that traded the token during the trailing 1h window; `None` if Birdeye has not computed the metric for that window. (alias `uniqueWallet1h`)
            unique_wallet_history_1h: count of unique wallets that traded the token during the previous 1h window; `None` if not available. (alias `uniqueWalletHistory1h`)
            unique_wallet_1h_change_percent: percent change of unique wallets between the current and previous 1h windows; `None` if either window is missing. (alias `uniqueWallet1hChangePercent`)
            unique_wallet_2h: count of unique wallets that traded the token during the trailing 2h window; `None` if Birdeye has not computed the metric for that window. (alias `uniqueWallet2h`)
            unique_wallet_history_2h: count of unique wallets that traded the token during the previous 2h window; `None` if not available. (alias `uniqueWalletHistory2h`)
            unique_wallet_2h_change_percent: percent change of unique wallets between the current and previous 2h windows; `None` if either window is missing. (alias `uniqueWallet2hChangePercent`)
            unique_wallet_4h: count of unique wallets that traded the token during the trailing 4h window; `None` if Birdeye has not computed the metric for that window. (alias `uniqueWallet4h`)
            unique_wallet_history_4h: count of unique wallets that traded the token during the previous 4h window; `None` if not available. (alias `uniqueWalletHistory4h`)
            unique_wallet_4h_change_percent: percent change of unique wallets between the current and previous 4h windows; `None` if either window is missing. (alias `uniqueWallet4hChangePercent`)
            unique_wallet_8h: count of unique wallets that traded the token during the trailing 8h window; `None` if Birdeye has not computed the metric for that window. (alias `uniqueWallet8h`)
            unique_wallet_history_8h: count of unique wallets that traded the token during the previous 8h window; `None` if not available. (alias `uniqueWalletHistory8h`)
            unique_wallet_8h_change_percent: percent change of unique wallets between the current and previous 8h windows; `None` if either window is missing. (alias `uniqueWallet8hChangePercent`)
            unique_wallet_24h: count of unique wallets that traded the token during the trailing 24h window; `None` if Birdeye has not computed the metric for that window. (alias `uniqueWallet24h`)
            unique_wallet_history_24h: count of unique wallets that traded the token during the previous 24h window; `None` if not available. (alias `uniqueWalletHistory24h`)
            unique_wallet_24h_change_percent: percent change of unique wallets between the current and previous 24h windows; `None` if either window is missing. (alias `uniqueWallet24hChangePercent`)
            total_supply: total on-chain supply of the token in UI units; `None` if undetermined. (alias `totalSupply`)
            circulating_supply: currently circulating supply of the token in UI units; `None` if undetermined. (alias `circulatingSupply`)
            holder: number of distinct holders of the token on the chain; `None` if undetermined.
            trade_1m: total number of trades involving the token during the trailing 1m window. (alias `trade1m`)
            trade_history_1m: total number of trades during the previous 1m window. (alias `tradeHistory1m`)
            trade_1m_change_percent: percent change of trade count between the current and previous 1m windows. (alias `trade1mChangePercent`)
            sell_1m: number of sell trades during the trailing 1m window. (alias `sell1m`)
            sell_history_1m: number of sell trades during the previous 1m window. (alias `sellHistory1m`)
            sell_1m_change_percent: percent change of sell count between the current and previous 1m windows. (alias `sell1mChangePercent`)
            buy_1m: number of buy trades during the trailing 1m window. (alias `buy1m`)
            buy_history_1m: number of buy trades during the previous 1m window. (alias `buyHistory1m`)
            buy_1m_change_percent: percent change of buy count between the current and previous 1m windows. (alias `buy1mChangePercent`)
            volume_1m: traded volume during the trailing 1m window, expressed in the token UI units. (alias `v1m`)
            volume_1m_usd: traded volume during the trailing 1m window, expressed in USD. (alias `v1mUSD`)
            volume_history_1m: traded volume during the previous 1m window, expressed in the token UI units. (alias `vHistory1m`)
            volume_history_1m_usd: traded volume during the previous 1m window, expressed in USD. (alias `vHistory1mUSD`)
            volume_1m_change_percent: percent change of traded volume between the current and previous 1m windows. (alias `v1mChangePercent`)
            volume_buy_1m: buy-side traded volume during the trailing 1m window, in the token UI units. (alias `vBuy1m`)
            volume_buy_1m_usd: buy-side traded volume during the trailing 1m window, in USD. (alias `vBuy1mUSD`)
            volume_buy_history_1m: buy-side traded volume during the previous 1m window, in the token UI units. (alias `vBuyHistory1m`)
            volume_buy_history_1m_usd: buy-side traded volume during the previous 1m window, in USD. (alias `vBuyHistory1mUSD`)
            volume_buy_1m_change_percent: percent change of buy-side traded volume between the current and previous 1m windows. (alias `vBuy1mChangePercent`)
            volume_sell_1m: sell-side traded volume during the trailing 1m window, in the token UI units. (alias `vSell1m`)
            volume_sell_1m_usd: sell-side traded volume during the trailing 1m window, in USD. (alias `vSell1mUSD`)
            volume_sell_history_1m: sell-side traded volume during the previous 1m window, in the token UI units. (alias `vSellHistory1m`)
            volume_sell_history_1m_usd: sell-side traded volume during the previous 1m window, in USD. (alias `vSellHistory1mUSD`)
            volume_sell_1m_change_percent: percent change of sell-side traded volume between the current and previous 1m windows. (alias `vSell1mChangePercent`)
            trade_5m: total number of trades involving the token during the trailing 5m window. (alias `trade5m`)
            trade_history_5m: total number of trades during the previous 5m window. (alias `tradeHistory5m`)
            trade_5m_change_percent: percent change of trade count between the current and previous 5m windows. (alias `trade5mChangePercent`)
            sell_5m: number of sell trades during the trailing 5m window. (alias `sell5m`)
            sell_history_5m: number of sell trades during the previous 5m window. (alias `sellHistory5m`)
            sell_5m_change_percent: percent change of sell count between the current and previous 5m windows. (alias `sell5mChangePercent`)
            buy_5m: number of buy trades during the trailing 5m window. (alias `buy5m`)
            buy_history_5m: number of buy trades during the previous 5m window. (alias `buyHistory5m`)
            buy_5m_change_percent: percent change of buy count between the current and previous 5m windows. (alias `buy5mChangePercent`)
            volume_5m: traded volume during the trailing 5m window, expressed in the token UI units. (alias `v5m`)
            volume_5m_usd: traded volume during the trailing 5m window, expressed in USD. (alias `v5mUSD`)
            volume_history_5m: traded volume during the previous 5m window, expressed in the token UI units. (alias `vHistory5m`)
            volume_history_5m_usd: traded volume during the previous 5m window, expressed in USD. (alias `vHistory5mUSD`)
            volume_5m_change_percent: percent change of traded volume between the current and previous 5m windows. (alias `v5mChangePercent`)
            volume_buy_5m: buy-side traded volume during the trailing 5m window, in the token UI units. (alias `vBuy5m`)
            volume_buy_5m_usd: buy-side traded volume during the trailing 5m window, in USD. (alias `vBuy5mUSD`)
            volume_buy_history_5m: buy-side traded volume during the previous 5m window, in the token UI units. (alias `vBuyHistory5m`)
            volume_buy_history_5m_usd: buy-side traded volume during the previous 5m window, in USD. (alias `vBuyHistory5mUSD`)
            volume_buy_5m_change_percent: percent change of buy-side traded volume between the current and previous 5m windows. (alias `vBuy5mChangePercent`)
            volume_sell_5m: sell-side traded volume during the trailing 5m window, in the token UI units. (alias `vSell5m`)
            volume_sell_5m_usd: sell-side traded volume during the trailing 5m window, in USD. (alias `vSell5mUSD`)
            volume_sell_history_5m: sell-side traded volume during the previous 5m window, in the token UI units. (alias `vSellHistory5m`)
            volume_sell_history_5m_usd: sell-side traded volume during the previous 5m window, in USD. (alias `vSellHistory5mUSD`)
            volume_sell_5m_change_percent: percent change of sell-side traded volume between the current and previous 5m windows. (alias `vSell5mChangePercent`)
            trade_30m: total number of trades involving the token during the trailing 30m window. (alias `trade30m`)
            trade_history_30m: total number of trades during the previous 30m window. (alias `tradeHistory30m`)
            trade_30m_change_percent: percent change of trade count between the current and previous 30m windows. (alias `trade30mChangePercent`)
            sell_30m: number of sell trades during the trailing 30m window. (alias `sell30m`)
            sell_history_30m: number of sell trades during the previous 30m window. (alias `sellHistory30m`)
            sell_30m_change_percent: percent change of sell count between the current and previous 30m windows. (alias `sell30mChangePercent`)
            buy_30m: number of buy trades during the trailing 30m window. (alias `buy30m`)
            buy_history_30m: number of buy trades during the previous 30m window. (alias `buyHistory30m`)
            buy_30m_change_percent: percent change of buy count between the current and previous 30m windows. (alias `buy30mChangePercent`)
            volume_30m: traded volume during the trailing 30m window, expressed in the token UI units. (alias `v30m`)
            volume_30m_usd: traded volume during the trailing 30m window, expressed in USD. (alias `v30mUSD`)
            volume_history_30m: traded volume during the previous 30m window, expressed in the token UI units. (alias `vHistory30m`)
            volume_history_30m_usd: traded volume during the previous 30m window, expressed in USD. (alias `vHistory30mUSD`)
            volume_30m_change_percent: percent change of traded volume between the current and previous 30m windows. (alias `v30mChangePercent`)
            volume_buy_30m: buy-side traded volume during the trailing 30m window, in the token UI units. (alias `vBuy30m`)
            volume_buy_30m_usd: buy-side traded volume during the trailing 30m window, in USD. (alias `vBuy30mUSD`)
            volume_buy_history_30m: buy-side traded volume during the previous 30m window, in the token UI units. (alias `vBuyHistory30m`)
            volume_buy_history_30m_usd: buy-side traded volume during the previous 30m window, in USD. (alias `vBuyHistory30mUSD`)
            volume_buy_30m_change_percent: percent change of buy-side traded volume between the current and previous 30m windows. (alias `vBuy30mChangePercent`)
            volume_sell_30m: sell-side traded volume during the trailing 30m window, in the token UI units. (alias `vSell30m`)
            volume_sell_30m_usd: sell-side traded volume during the trailing 30m window, in USD. (alias `vSell30mUSD`)
            volume_sell_history_30m: sell-side traded volume during the previous 30m window, in the token UI units. (alias `vSellHistory30m`)
            volume_sell_history_30m_usd: sell-side traded volume during the previous 30m window, in USD. (alias `vSellHistory30mUSD`)
            volume_sell_30m_change_percent: percent change of sell-side traded volume between the current and previous 30m windows. (alias `vSell30mChangePercent`)
            trade_1h: total number of trades involving the token during the trailing 1h window. (alias `trade1h`)
            trade_history_1h: total number of trades during the previous 1h window. (alias `tradeHistory1h`)
            trade_1h_change_percent: percent change of trade count between the current and previous 1h windows. (alias `trade1hChangePercent`)
            sell_1h: number of sell trades during the trailing 1h window. (alias `sell1h`)
            sell_history_1h: number of sell trades during the previous 1h window. (alias `sellHistory1h`)
            sell_1h_change_percent: percent change of sell count between the current and previous 1h windows. (alias `sell1hChangePercent`)
            buy_1h: number of buy trades during the trailing 1h window. (alias `buy1h`)
            buy_history_1h: number of buy trades during the previous 1h window. (alias `buyHistory1h`)
            buy_1h_change_percent: percent change of buy count between the current and previous 1h windows. (alias `buy1hChangePercent`)
            volume_1h: traded volume during the trailing 1h window, expressed in the token UI units. (alias `v1h`)
            volume_1h_usd: traded volume during the trailing 1h window, expressed in USD. (alias `v1hUSD`)
            volume_history_1h: traded volume during the previous 1h window, expressed in the token UI units. (alias `vHistory1h`)
            volume_history_1h_usd: traded volume during the previous 1h window, expressed in USD. (alias `vHistory1hUSD`)
            volume_1h_change_percent: percent change of traded volume between the current and previous 1h windows. (alias `v1hChangePercent`)
            volume_buy_1h: buy-side traded volume during the trailing 1h window, in the token UI units. (alias `vBuy1h`)
            volume_buy_1h_usd: buy-side traded volume during the trailing 1h window, in USD. (alias `vBuy1hUSD`)
            volume_buy_history_1h: buy-side traded volume during the previous 1h window, in the token UI units. (alias `vBuyHistory1h`)
            volume_buy_history_1h_usd: buy-side traded volume during the previous 1h window, in USD. (alias `vBuyHistory1hUSD`)
            volume_buy_1h_change_percent: percent change of buy-side traded volume between the current and previous 1h windows. (alias `vBuy1hChangePercent`)
            volume_sell_1h: sell-side traded volume during the trailing 1h window, in the token UI units. (alias `vSell1h`)
            volume_sell_1h_usd: sell-side traded volume during the trailing 1h window, in USD. (alias `vSell1hUSD`)
            volume_sell_history_1h: sell-side traded volume during the previous 1h window, in the token UI units. (alias `vSellHistory1h`)
            volume_sell_history_1h_usd: sell-side traded volume during the previous 1h window, in USD. (alias `vSellHistory1hUSD`)
            volume_sell_1h_change_percent: percent change of sell-side traded volume between the current and previous 1h windows. (alias `vSell1hChangePercent`)
            trade_2h: total number of trades involving the token during the trailing 2h window. (alias `trade2h`)
            trade_history_2h: total number of trades during the previous 2h window. (alias `tradeHistory2h`)
            trade_2h_change_percent: percent change of trade count between the current and previous 2h windows. (alias `trade2hChangePercent`)
            sell_2h: number of sell trades during the trailing 2h window. (alias `sell2h`)
            sell_history_2h: number of sell trades during the previous 2h window. (alias `sellHistory2h`)
            sell_2h_change_percent: percent change of sell count between the current and previous 2h windows. (alias `sell2hChangePercent`)
            buy_2h: number of buy trades during the trailing 2h window. (alias `buy2h`)
            buy_history_2h: number of buy trades during the previous 2h window. (alias `buyHistory2h`)
            buy_2h_change_percent: percent change of buy count between the current and previous 2h windows. (alias `buy2hChangePercent`)
            volume_2h: traded volume during the trailing 2h window, expressed in the token UI units. (alias `v2h`)
            volume_2h_usd: traded volume during the trailing 2h window, expressed in USD. (alias `v2hUSD`)
            volume_history_2h: traded volume during the previous 2h window, expressed in the token UI units. (alias `vHistory2h`)
            volume_history_2h_usd: traded volume during the previous 2h window, expressed in USD. (alias `vHistory2hUSD`)
            volume_2h_change_percent: percent change of traded volume between the current and previous 2h windows. (alias `v2hChangePercent`)
            volume_buy_2h: buy-side traded volume during the trailing 2h window, in the token UI units. (alias `vBuy2h`)
            volume_buy_2h_usd: buy-side traded volume during the trailing 2h window, in USD. (alias `vBuy2hUSD`)
            volume_buy_history_2h: buy-side traded volume during the previous 2h window, in the token UI units. (alias `vBuyHistory2h`)
            volume_buy_history_2h_usd: buy-side traded volume during the previous 2h window, in USD. (alias `vBuyHistory2hUSD`)
            volume_buy_2h_change_percent: percent change of buy-side traded volume between the current and previous 2h windows. (alias `vBuy2hChangePercent`)
            volume_sell_2h: sell-side traded volume during the trailing 2h window, in the token UI units. (alias `vSell2h`)
            volume_sell_2h_usd: sell-side traded volume during the trailing 2h window, in USD. (alias `vSell2hUSD`)
            volume_sell_history_2h: sell-side traded volume during the previous 2h window, in the token UI units. (alias `vSellHistory2h`)
            volume_sell_history_2h_usd: sell-side traded volume during the previous 2h window, in USD. (alias `vSellHistory2hUSD`)
            volume_sell_2h_change_percent: percent change of sell-side traded volume between the current and previous 2h windows. (alias `vSell2hChangePercent`)
            trade_4h: total number of trades involving the token during the trailing 4h window. (alias `trade4h`)
            trade_history_4h: total number of trades during the previous 4h window. (alias `tradeHistory4h`)
            trade_4h_change_percent: percent change of trade count between the current and previous 4h windows. (alias `trade4hChangePercent`)
            sell_4h: number of sell trades during the trailing 4h window. (alias `sell4h`)
            sell_history_4h: number of sell trades during the previous 4h window. (alias `sellHistory4h`)
            sell_4h_change_percent: percent change of sell count between the current and previous 4h windows. (alias `sell4hChangePercent`)
            buy_4h: number of buy trades during the trailing 4h window. (alias `buy4h`)
            buy_history_4h: number of buy trades during the previous 4h window. (alias `buyHistory4h`)
            buy_4h_change_percent: percent change of buy count between the current and previous 4h windows. (alias `buy4hChangePercent`)
            volume_4h: traded volume during the trailing 4h window, expressed in the token UI units. (alias `v4h`)
            volume_4h_usd: traded volume during the trailing 4h window, expressed in USD. (alias `v4hUSD`)
            volume_history_4h: traded volume during the previous 4h window, expressed in the token UI units. (alias `vHistory4h`)
            volume_history_4h_usd: traded volume during the previous 4h window, expressed in USD. (alias `vHistory4hUSD`)
            volume_4h_change_percent: percent change of traded volume between the current and previous 4h windows. (alias `v4hChangePercent`)
            volume_buy_4h: buy-side traded volume during the trailing 4h window, in the token UI units. (alias `vBuy4h`)
            volume_buy_4h_usd: buy-side traded volume during the trailing 4h window, in USD. (alias `vBuy4hUSD`)
            volume_buy_history_4h: buy-side traded volume during the previous 4h window, in the token UI units. (alias `vBuyHistory4h`)
            volume_buy_history_4h_usd: buy-side traded volume during the previous 4h window, in USD. (alias `vBuyHistory4hUSD`)
            volume_buy_4h_change_percent: percent change of buy-side traded volume between the current and previous 4h windows. (alias `vBuy4hChangePercent`)
            volume_sell_4h: sell-side traded volume during the trailing 4h window, in the token UI units. (alias `vSell4h`)
            volume_sell_4h_usd: sell-side traded volume during the trailing 4h window, in USD. (alias `vSell4hUSD`)
            volume_sell_history_4h: sell-side traded volume during the previous 4h window, in the token UI units. (alias `vSellHistory4h`)
            volume_sell_history_4h_usd: sell-side traded volume during the previous 4h window, in USD. (alias `vSellHistory4hUSD`)
            volume_sell_4h_change_percent: percent change of sell-side traded volume between the current and previous 4h windows. (alias `vSell4hChangePercent`)
            trade_8h: total number of trades involving the token during the trailing 8h window. (alias `trade8h`)
            trade_history_8h: total number of trades during the previous 8h window. (alias `tradeHistory8h`)
            trade_8h_change_percent: percent change of trade count between the current and previous 8h windows. (alias `trade8hChangePercent`)
            sell_8h: number of sell trades during the trailing 8h window. (alias `sell8h`)
            sell_history_8h: number of sell trades during the previous 8h window. (alias `sellHistory8h`)
            sell_8h_change_percent: percent change of sell count between the current and previous 8h windows. (alias `sell8hChangePercent`)
            buy_8h: number of buy trades during the trailing 8h window. (alias `buy8h`)
            buy_history_8h: number of buy trades during the previous 8h window. (alias `buyHistory8h`)
            buy_8h_change_percent: percent change of buy count between the current and previous 8h windows. (alias `buy8hChangePercent`)
            volume_8h: traded volume during the trailing 8h window, expressed in the token UI units. (alias `v8h`)
            volume_8h_usd: traded volume during the trailing 8h window, expressed in USD. (alias `v8hUSD`)
            volume_history_8h: traded volume during the previous 8h window, expressed in the token UI units. (alias `vHistory8h`)
            volume_history_8h_usd: traded volume during the previous 8h window, expressed in USD. (alias `vHistory8hUSD`)
            volume_8h_change_percent: percent change of traded volume between the current and previous 8h windows. (alias `v8hChangePercent`)
            volume_buy_8h: buy-side traded volume during the trailing 8h window, in the token UI units. (alias `vBuy8h`)
            volume_buy_8h_usd: buy-side traded volume during the trailing 8h window, in USD. (alias `vBuy8hUSD`)
            volume_buy_history_8h: buy-side traded volume during the previous 8h window, in the token UI units. (alias `vBuyHistory8h`)
            volume_buy_history_8h_usd: buy-side traded volume during the previous 8h window, in USD. (alias `vBuyHistory8hUSD`)
            volume_buy_8h_change_percent: percent change of buy-side traded volume between the current and previous 8h windows. (alias `vBuy8hChangePercent`)
            volume_sell_8h: sell-side traded volume during the trailing 8h window, in the token UI units. (alias `vSell8h`)
            volume_sell_8h_usd: sell-side traded volume during the trailing 8h window, in USD. (alias `vSell8hUSD`)
            volume_sell_history_8h: sell-side traded volume during the previous 8h window, in the token UI units. (alias `vSellHistory8h`)
            volume_sell_history_8h_usd: sell-side traded volume during the previous 8h window, in USD. (alias `vSellHistory8hUSD`)
            volume_sell_8h_change_percent: percent change of sell-side traded volume between the current and previous 8h windows. (alias `vSell8hChangePercent`)
            trade_24h: total number of trades involving the token during the trailing 24h window. (alias `trade24h`)
            trade_history_24h: total number of trades during the previous 24h window. (alias `tradeHistory24h`)
            trade_24h_change_percent: percent change of trade count between the current and previous 24h windows. (alias `trade24hChangePercent`)
            sell_24h: number of sell trades during the trailing 24h window. (alias `sell24h`)
            sell_history_24h: number of sell trades during the previous 24h window. (alias `sellHistory24h`)
            sell_24h_change_percent: percent change of sell count between the current and previous 24h windows. (alias `sell24hChangePercent`)
            buy_24h: number of buy trades during the trailing 24h window. (alias `buy24h`)
            buy_history_24h: number of buy trades during the previous 24h window. (alias `buyHistory24h`)
            buy_24h_change_percent: percent change of buy count between the current and previous 24h windows. (alias `buy24hChangePercent`)
            volume_24h: traded volume during the trailing 24h window, expressed in the token UI units. (alias `v24h`)
            volume_24h_usd: traded volume during the trailing 24h window, expressed in USD. (alias `v24hUSD`)
            volume_history_24h: traded volume during the previous 24h window, expressed in the token UI units. (alias `vHistory24h`)
            volume_history_24h_usd: traded volume during the previous 24h window, expressed in USD. (alias `vHistory24hUSD`)
            volume_24h_change_percent: percent change of traded volume between the current and previous 24h windows. (alias `v24hChangePercent`)
            volume_buy_24h: buy-side traded volume during the trailing 24h window, in the token UI units. (alias `vBuy24h`)
            volume_buy_24h_usd: buy-side traded volume during the trailing 24h window, in USD. (alias `vBuy24hUSD`)
            volume_buy_history_24h: buy-side traded volume during the previous 24h window, in the token UI units. (alias `vBuyHistory24h`)
            volume_buy_history_24h_usd: buy-side traded volume during the previous 24h window, in USD. (alias `vBuyHistory24hUSD`)
            volume_buy_24h_change_percent: percent change of buy-side traded volume between the current and previous 24h windows. (alias `vBuy24hChangePercent`)
            volume_sell_24h: sell-side traded volume during the trailing 24h window, in the token UI units. (alias `vSell24h`)
            volume_sell_24h_usd: sell-side traded volume during the trailing 24h window, in USD. (alias `vSell24hUSD`)
            volume_sell_history_24h: sell-side traded volume during the previous 24h window, in the token UI units. (alias `vSellHistory24h`)
            volume_sell_history_24h_usd: sell-side traded volume during the previous 24h window, in USD. (alias `vSellHistory24hUSD`)
            volume_sell_24h_change_percent: percent change of sell-side traded volume between the current and previous 24h windows. (alias `vSell24hChangePercent`)
            number_markets: number of active markets (trading pairs) Birdeye tracks for the token; `None` if undetermined. (alias `numberMarkets`)
            is_scaled_ui_token: `True` when the token is a scaled-UI-amount SPL token (Solana only); `None` outside Solana or when undetermined. (alias `isScaledUiToken`)
            multiplier: scaling multiplier applied by the API to UI amounts of scaled-UI-amount tokens; `None` when not applicable.
    """
    address: str
    decimals: int | None = None
    symbol: str | None = None
    name: str | None = None
    market_cap: float | None = Field(alias = "marketCap", default = None)
    fdv: float | None = None
    extensions: dict[str, str | None] | None = None
    logo_uri: str | None = Field(alias = "logoURI", default = None)
    liquidity: float | None = None
    last_trade_unix_time: int | None = Field(alias = "lastTradeUnixTime", default = None)
    last_trade_human_time: datetime | None = Field(alias = "lastTradeHumanTime", default = None)
    price: float | None = None
    history_1m_price: float | None = Field(alias = "history1mPrice", default = None)
    price_change_1m_percent: float | None = Field(alias = "priceChange1mPercent", default = None)
    history_5m_price: float | None = Field(alias = "history5mPrice", default = None)
    price_change_5m_percent: float | None = Field(alias = "priceChange5mPercent", default = None)
    history_30m_price: float | None = Field(alias = "history30mPrice", default = None)
    price_change_30m_percent: float | None = Field(alias = "priceChange30mPercent", default = None)
    history_1h_price: float | None = Field(alias = "history1hPrice", default = None)
    price_change_1h_percent: float | None = Field(alias = "priceChange1hPercent", default = None)
    history_2h_price: float | None = Field(alias = "history2hPrice", default = None)
    price_change_2h_percent: float | None = Field(alias = "priceChange2hPercent", default = None)
    history_4h_price: float | None = Field(alias = "history4hPrice", default = None)
    price_change_4h_percent: float | None = Field(alias = "priceChange4hPercent", default = None)
    history_6h_price: float | None = Field(alias = "history6hPrice", default = None)
    price_change_6h_percent: float | None = Field(alias = "priceChange6hPercent", default = None)
    history_8h_price: float | None = Field(alias = "history8hPrice", default = None)
    price_change_8h_percent: float | None = Field(alias = "priceChange8hPercent", default = None)
    history_12h_price: float | None = Field(alias = "history12hPrice", default = None)
    price_change_12h_percent: float | None = Field(alias = "priceChange12hPercent", default = None)
    history_24h_price: float | None = Field(alias = "history24hPrice", default = None)
    price_change_24h_percent: float | None = Field(alias = "priceChange24hPercent", default = None)
    unique_wallet_1m: int | None = Field(alias = "uniqueWallet1m", default = None)
    unique_wallet_history_1m: int | None = Field(alias = "uniqueWalletHistory1m", default = None)
    unique_wallet_1m_change_percent: float | None = Field(alias = "uniqueWallet1mChangePercent", default = None)
    unique_wallet_5m: int | None = Field(alias = "uniqueWallet5m", default = None)
    unique_wallet_history_5m: int | None = Field(alias = "uniqueWalletHistory5m", default = None)
    unique_wallet_5m_change_percent: float | None = Field(alias = "uniqueWallet5mChangePercent", default = None)
    unique_wallet_30m: int | None = Field(alias = "uniqueWallet30m", default = None)
    unique_wallet_history_30m: int | None = Field(alias = "uniqueWalletHistory30m", default = None)
    unique_wallet_30m_change_percent: float | None = Field(alias = "uniqueWallet30mChangePercent", default = None)
    unique_wallet_1h: int | None = Field(alias = "uniqueWallet1h", default = None)
    unique_wallet_history_1h: int | None = Field(alias = "uniqueWalletHistory1h", default = None)
    unique_wallet_1h_change_percent: float | None = Field(alias = "uniqueWallet1hChangePercent", default = None)
    unique_wallet_2h: int | None = Field(alias = "uniqueWallet2h", default = None)
    unique_wallet_history_2h: int | None = Field(alias = "uniqueWalletHistory2h", default = None)
    unique_wallet_2h_change_percent: float | None = Field(alias = "uniqueWallet2hChangePercent", default = None)
    unique_wallet_4h: int | None = Field(alias = "uniqueWallet4h", default = None)
    unique_wallet_history_4h: int | None = Field(alias = "uniqueWalletHistory4h", default = None)
    unique_wallet_4h_change_percent: float | None = Field(alias = "uniqueWallet4hChangePercent", default = None)
    unique_wallet_8h: int | None = Field(alias = "uniqueWallet8h", default = None)
    unique_wallet_history_8h: int | None = Field(alias = "uniqueWalletHistory8h", default = None)
    unique_wallet_8h_change_percent: float | None = Field(alias = "uniqueWallet8hChangePercent", default = None)
    unique_wallet_24h: int | None = Field(alias = "uniqueWallet24h", default = None)
    unique_wallet_history_24h: int | None = Field(alias = "uniqueWalletHistory24h", default = None)
    unique_wallet_24h_change_percent: float | None = Field(alias = "uniqueWallet24hChangePercent", default = None)
    total_supply: float | None = Field(alias = "totalSupply", default = None)
    circulating_supply: float | None = Field(alias = "circulatingSupply", default = None)
    holder: int | None = None
    trade_1m: int | None = Field(alias = "trade1m", default = None)
    trade_history_1m: int | None = Field(alias = "tradeHistory1m", default = None)
    trade_1m_change_percent: float | None = Field(alias = "trade1mChangePercent", default = None)
    sell_1m: int | None = Field(alias = "sell1m", default = None)
    sell_history_1m: int | None = Field(alias = "sellHistory1m", default = None)
    sell_1m_change_percent: float | None = Field(alias = "sell1mChangePercent", default = None)
    buy_1m: int | None = Field(alias = "buy1m", default = None)
    buy_history_1m: int | None = Field(alias = "buyHistory1m", default = None)
    buy_1m_change_percent: float | None = Field(alias = "buy1mChangePercent", default = None)
    volume_1m: float | None = Field(alias = "v1m", default = None)
    volume_1m_usd: float | None = Field(alias = "v1mUSD", default = None)
    volume_history_1m: float | None = Field(alias = "vHistory1m", default = None)
    volume_history_1m_usd: float | None = Field(alias = "vHistory1mUSD", default = None)
    volume_1m_change_percent: float | None = Field(alias = "v1mChangePercent", default = None)
    volume_buy_1m: float | None = Field(alias = "vBuy1m", default = None)
    volume_buy_1m_usd: float | None = Field(alias = "vBuy1mUSD", default = None)
    volume_buy_history_1m: float | None = Field(alias = "vBuyHistory1m", default = None)
    volume_buy_history_1m_usd: float | None = Field(alias = "vBuyHistory1mUSD", default = None)
    volume_buy_1m_change_percent: float | None = Field(alias = "vBuy1mChangePercent", default = None)
    volume_sell_1m: float | None = Field(alias = "vSell1m", default = None)
    volume_sell_1m_usd: float | None = Field(alias = "vSell1mUSD", default = None)
    volume_sell_history_1m: float | None = Field(alias = "vSellHistory1m", default = None)
    volume_sell_history_1m_usd: float | None = Field(alias = "vSellHistory1mUSD", default = None)
    volume_sell_1m_change_percent: float | None = Field(alias = "vSell1mChangePercent", default = None)
    trade_5m: int | None = Field(alias = "trade5m", default = None)
    trade_history_5m: int | None = Field(alias = "tradeHistory5m", default = None)
    trade_5m_change_percent: float | None = Field(alias = "trade5mChangePercent", default = None)
    sell_5m: int | None = Field(alias = "sell5m", default = None)
    sell_history_5m: int | None = Field(alias = "sellHistory5m", default = None)
    sell_5m_change_percent: float | None = Field(alias = "sell5mChangePercent", default = None)
    buy_5m: int | None = Field(alias = "buy5m", default = None)
    buy_history_5m: int | None = Field(alias = "buyHistory5m", default = None)
    buy_5m_change_percent: float | None = Field(alias = "buy5mChangePercent", default = None)
    volume_5m: float | None = Field(alias = "v5m", default = None)
    volume_5m_usd: float | None = Field(alias = "v5mUSD", default = None)
    volume_history_5m: float | None = Field(alias = "vHistory5m", default = None)
    volume_history_5m_usd: float | None = Field(alias = "vHistory5mUSD", default = None)
    volume_5m_change_percent: float | None = Field(alias = "v5mChangePercent", default = None)
    volume_buy_5m: float | None = Field(alias = "vBuy5m", default = None)
    volume_buy_5m_usd: float | None = Field(alias = "vBuy5mUSD", default = None)
    volume_buy_history_5m: float | None = Field(alias = "vBuyHistory5m", default = None)
    volume_buy_history_5m_usd: float | None = Field(alias = "vBuyHistory5mUSD", default = None)
    volume_buy_5m_change_percent: float | None = Field(alias = "vBuy5mChangePercent", default = None)
    volume_sell_5m: float | None = Field(alias = "vSell5m", default = None)
    volume_sell_5m_usd: float | None = Field(alias = "vSell5mUSD", default = None)
    volume_sell_history_5m: float | None = Field(alias = "vSellHistory5m", default = None)
    volume_sell_history_5m_usd: float | None = Field(alias = "vSellHistory5mUSD", default = None)
    volume_sell_5m_change_percent: float | None = Field(alias = "vSell5mChangePercent", default = None)
    trade_30m: int | None = Field(alias = "trade30m", default = None)
    trade_history_30m: int | None = Field(alias = "tradeHistory30m", default = None)
    trade_30m_change_percent: float | None = Field(alias = "trade30mChangePercent", default = None)
    sell_30m: int | None = Field(alias = "sell30m", default = None)
    sell_history_30m: int | None = Field(alias = "sellHistory30m", default = None)
    sell_30m_change_percent: float | None = Field(alias = "sell30mChangePercent", default = None)
    buy_30m: int | None = Field(alias = "buy30m", default = None)
    buy_history_30m: int | None = Field(alias = "buyHistory30m", default = None)
    buy_30m_change_percent: float | None = Field(alias = "buy30mChangePercent", default = None)
    volume_30m: float | None = Field(alias = "v30m", default = None)
    volume_30m_usd: float | None = Field(alias = "v30mUSD", default = None)
    volume_history_30m: float | None = Field(alias = "vHistory30m", default = None)
    volume_history_30m_usd: float | None = Field(alias = "vHistory30mUSD", default = None)
    volume_30m_change_percent: float | None = Field(alias = "v30mChangePercent", default = None)
    volume_buy_30m: float | None = Field(alias = "vBuy30m", default = None)
    volume_buy_30m_usd: float | None = Field(alias = "vBuy30mUSD", default = None)
    volume_buy_history_30m: float | None = Field(alias = "vBuyHistory30m", default = None)
    volume_buy_history_30m_usd: float | None = Field(alias = "vBuyHistory30mUSD", default = None)
    volume_buy_30m_change_percent: float | None = Field(alias = "vBuy30mChangePercent", default = None)
    volume_sell_30m: float | None = Field(alias = "vSell30m", default = None)
    volume_sell_30m_usd: float | None = Field(alias = "vSell30mUSD", default = None)
    volume_sell_history_30m: float | None = Field(alias = "vSellHistory30m", default = None)
    volume_sell_history_30m_usd: float | None = Field(alias = "vSellHistory30mUSD", default = None)
    volume_sell_30m_change_percent: float | None = Field(alias = "vSell30mChangePercent", default = None)
    trade_1h: int | None = Field(alias = "trade1h", default = None)
    trade_history_1h: int | None = Field(alias = "tradeHistory1h", default = None)
    trade_1h_change_percent: float | None = Field(alias = "trade1hChangePercent", default = None)
    sell_1h: int | None = Field(alias = "sell1h", default = None)
    sell_history_1h: int | None = Field(alias = "sellHistory1h", default = None)
    sell_1h_change_percent: float | None = Field(alias = "sell1hChangePercent", default = None)
    buy_1h: int | None = Field(alias = "buy1h", default = None)
    buy_history_1h: int | None = Field(alias = "buyHistory1h", default = None)
    buy_1h_change_percent: float | None = Field(alias = "buy1hChangePercent", default = None)
    volume_1h: float | None = Field(alias = "v1h", default = None)
    volume_1h_usd: float | None = Field(alias = "v1hUSD", default = None)
    volume_history_1h: float | None = Field(alias = "vHistory1h", default = None)
    volume_history_1h_usd: float | None = Field(alias = "vHistory1hUSD", default = None)
    volume_1h_change_percent: float | None = Field(alias = "v1hChangePercent", default = None)
    volume_buy_1h: float | None = Field(alias = "vBuy1h", default = None)
    volume_buy_1h_usd: float | None = Field(alias = "vBuy1hUSD", default = None)
    volume_buy_history_1h: float | None = Field(alias = "vBuyHistory1h", default = None)
    volume_buy_history_1h_usd: float | None = Field(alias = "vBuyHistory1hUSD", default = None)
    volume_buy_1h_change_percent: float | None = Field(alias = "vBuy1hChangePercent", default = None)
    volume_sell_1h: float | None = Field(alias = "vSell1h", default = None)
    volume_sell_1h_usd: float | None = Field(alias = "vSell1hUSD", default = None)
    volume_sell_history_1h: float | None = Field(alias = "vSellHistory1h", default = None)
    volume_sell_history_1h_usd: float | None = Field(alias = "vSellHistory1hUSD", default = None)
    volume_sell_1h_change_percent: float | None = Field(alias = "vSell1hChangePercent", default = None)
    trade_2h: int | None = Field(alias = "trade2h", default = None)
    trade_history_2h: int | None = Field(alias = "tradeHistory2h", default = None)
    trade_2h_change_percent: float | None = Field(alias = "trade2hChangePercent", default = None)
    sell_2h: int | None = Field(alias = "sell2h", default = None)
    sell_history_2h: int | None = Field(alias = "sellHistory2h", default = None)
    sell_2h_change_percent: float | None = Field(alias = "sell2hChangePercent", default = None)
    buy_2h: int | None = Field(alias = "buy2h", default = None)
    buy_history_2h: int | None = Field(alias = "buyHistory2h", default = None)
    buy_2h_change_percent: float | None = Field(alias = "buy2hChangePercent", default = None)
    volume_2h: float | None = Field(alias = "v2h", default = None)
    volume_2h_usd: float | None = Field(alias = "v2hUSD", default = None)
    volume_history_2h: float | None = Field(alias = "vHistory2h", default = None)
    volume_history_2h_usd: float | None = Field(alias = "vHistory2hUSD", default = None)
    volume_2h_change_percent: float | None = Field(alias = "v2hChangePercent", default = None)
    volume_buy_2h: float | None = Field(alias = "vBuy2h", default = None)
    volume_buy_2h_usd: float | None = Field(alias = "vBuy2hUSD", default = None)
    volume_buy_history_2h: float | None = Field(alias = "vBuyHistory2h", default = None)
    volume_buy_history_2h_usd: float | None = Field(alias = "vBuyHistory2hUSD", default = None)
    volume_buy_2h_change_percent: float | None = Field(alias = "vBuy2hChangePercent", default = None)
    volume_sell_2h: float | None = Field(alias = "vSell2h", default = None)
    volume_sell_2h_usd: float | None = Field(alias = "vSell2hUSD", default = None)
    volume_sell_history_2h: float | None = Field(alias = "vSellHistory2h", default = None)
    volume_sell_history_2h_usd: float | None = Field(alias = "vSellHistory2hUSD", default = None)
    volume_sell_2h_change_percent: float | None = Field(alias = "vSell2hChangePercent", default = None)
    trade_4h: int | None = Field(alias = "trade4h", default = None)
    trade_history_4h: int | None = Field(alias = "tradeHistory4h", default = None)
    trade_4h_change_percent: float | None = Field(alias = "trade4hChangePercent", default = None)
    sell_4h: int | None = Field(alias = "sell4h", default = None)
    sell_history_4h: int | None = Field(alias = "sellHistory4h", default = None)
    sell_4h_change_percent: float | None = Field(alias = "sell4hChangePercent", default = None)
    buy_4h: int | None = Field(alias = "buy4h", default = None)
    buy_history_4h: int | None = Field(alias = "buyHistory4h", default = None)
    buy_4h_change_percent: float | None = Field(alias = "buy4hChangePercent", default = None)
    volume_4h: float | None = Field(alias = "v4h", default = None)
    volume_4h_usd: float | None = Field(alias = "v4hUSD", default = None)
    volume_history_4h: float | None = Field(alias = "vHistory4h", default = None)
    volume_history_4h_usd: float | None = Field(alias = "vHistory4hUSD", default = None)
    volume_4h_change_percent: float | None = Field(alias = "v4hChangePercent", default = None)
    volume_buy_4h: float | None = Field(alias = "vBuy4h", default = None)
    volume_buy_4h_usd: float | None = Field(alias = "vBuy4hUSD", default = None)
    volume_buy_history_4h: float | None = Field(alias = "vBuyHistory4h", default = None)
    volume_buy_history_4h_usd: float | None = Field(alias = "vBuyHistory4hUSD", default = None)
    volume_buy_4h_change_percent: float | None = Field(alias = "vBuy4hChangePercent", default = None)
    volume_sell_4h: float | None = Field(alias = "vSell4h", default = None)
    volume_sell_4h_usd: float | None = Field(alias = "vSell4hUSD", default = None)
    volume_sell_history_4h: float | None = Field(alias = "vSellHistory4h", default = None)
    volume_sell_history_4h_usd: float | None = Field(alias = "vSellHistory4hUSD", default = None)
    volume_sell_4h_change_percent: float | None = Field(alias = "vSell4hChangePercent", default = None)
    trade_8h: int | None = Field(alias = "trade8h", default = None)
    trade_history_8h: int | None = Field(alias = "tradeHistory8h", default = None)
    trade_8h_change_percent: float | None = Field(alias = "trade8hChangePercent", default = None)
    sell_8h: int | None = Field(alias = "sell8h", default = None)
    sell_history_8h: int | None = Field(alias = "sellHistory8h", default = None)
    sell_8h_change_percent: float | None = Field(alias = "sell8hChangePercent", default = None)
    buy_8h: int | None = Field(alias = "buy8h", default = None)
    buy_history_8h: int | None = Field(alias = "buyHistory8h", default = None)
    buy_8h_change_percent: float | None = Field(alias = "buy8hChangePercent", default = None)
    volume_8h: float | None = Field(alias = "v8h", default = None)
    volume_8h_usd: float | None = Field(alias = "v8hUSD", default = None)
    volume_history_8h: float | None = Field(alias = "vHistory8h", default = None)
    volume_history_8h_usd: float | None = Field(alias = "vHistory8hUSD", default = None)
    volume_8h_change_percent: float | None = Field(alias = "v8hChangePercent", default = None)
    volume_buy_8h: float | None = Field(alias = "vBuy8h", default = None)
    volume_buy_8h_usd: float | None = Field(alias = "vBuy8hUSD", default = None)
    volume_buy_history_8h: float | None = Field(alias = "vBuyHistory8h", default = None)
    volume_buy_history_8h_usd: float | None = Field(alias = "vBuyHistory8hUSD", default = None)
    volume_buy_8h_change_percent: float | None = Field(alias = "vBuy8hChangePercent", default = None)
    volume_sell_8h: float | None = Field(alias = "vSell8h", default = None)
    volume_sell_8h_usd: float | None = Field(alias = "vSell8hUSD", default = None)
    volume_sell_history_8h: float | None = Field(alias = "vSellHistory8h", default = None)
    volume_sell_history_8h_usd: float | None = Field(alias = "vSellHistory8hUSD", default = None)
    volume_sell_8h_change_percent: float | None = Field(alias = "vSell8hChangePercent", default = None)
    trade_24h: int | None = Field(alias = "trade24h", default = None)
    trade_history_24h: int | None = Field(alias = "tradeHistory24h", default = None)
    trade_24h_change_percent: float | None = Field(alias = "trade24hChangePercent", default = None)
    sell_24h: int | None = Field(alias = "sell24h", default = None)
    sell_history_24h: int | None = Field(alias = "sellHistory24h", default = None)
    sell_24h_change_percent: float | None = Field(alias = "sell24hChangePercent", default = None)
    buy_24h: int | None = Field(alias = "buy24h", default = None)
    buy_history_24h: int | None = Field(alias = "buyHistory24h", default = None)
    buy_24h_change_percent: float | None = Field(alias = "buy24hChangePercent", default = None)
    volume_24h: float | None = Field(alias = "v24h", default = None)
    volume_24h_usd: float | None = Field(alias = "v24hUSD", default = None)
    volume_history_24h: float | None = Field(alias = "vHistory24h", default = None)
    volume_history_24h_usd: float | None = Field(alias = "vHistory24hUSD", default = None)
    volume_24h_change_percent: float | None = Field(alias = "v24hChangePercent", default = None)
    volume_buy_24h: float | None = Field(alias = "vBuy24h", default = None)
    volume_buy_24h_usd: float | None = Field(alias = "vBuy24hUSD", default = None)
    volume_buy_history_24h: float | None = Field(alias = "vBuyHistory24h", default = None)
    volume_buy_history_24h_usd: float | None = Field(alias = "vBuyHistory24hUSD", default = None)
    volume_buy_24h_change_percent: float | None = Field(alias = "vBuy24hChangePercent", default = None)
    volume_sell_24h: float | None = Field(alias = "vSell24h", default = None)
    volume_sell_24h_usd: float | None = Field(alias = "vSell24hUSD", default = None)
    volume_sell_history_24h: float | None = Field(alias = "vSellHistory24h", default = None)
    volume_sell_history_24h_usd: float | None = Field(alias = "vSellHistory24hUSD", default = None)
    volume_sell_24h_change_percent: float | None = Field(alias = "vSell24hChangePercent", default = None)
    number_markets: int | None = Field(alias = "numberMarkets", default = None)
    is_scaled_ui_token: bool | None = Field(alias = "isScaledUiToken", default = None)
    multiplier: float | None = None

    @field_validator("last_trade_human_time")
    def parse_last_trade_human_time(cls, dt_raw: str | datetime) -> datetime:
        if isinstance(dt_raw, str):
            return datetime.fromisoformat(dt_raw.replace("Z", "+00:00"))
        return dt_raw

class GetTokenOverviewResponse(BaseModel):
    """
        Model used to represent the **Token - Overview** endpoint from birdeye API.

        Attributes:
            data: token analytics payload (identity, price, liquidity, supply, per-window
                trade/volume activity, etc.).
            success: `True` when the API call completed without errors.
    """
    data: GetTokenOverviewData
    success: bool



# classes used on GET "Token - Metadata (Single)" and "Token - Metadata (Multiple)" endpoints
class GetV3TokenMetaDataItem(BaseModel):
    """
        Metadata payload of a single token returned by the v3 Token - Metadata endpoint
        (whether the single-address or multiple-address variant was called).

        Attributes:
            address: contract address of the token on the selected chain.
            symbol: ticker symbol of the token; `None` if unknown.
            name: human-readable name of the token; `None` if unknown.
            decimals: number of decimal places used by the token.
            extensions: free-form metadata bag (CoinGecko id, website, social links, ...);
                individual values may be `None`. `None` itself when Birdeye has no extra metadata.
            logo_uri: URL of the token logo; `None` if Birdeye has no logo for the token.
    """
    address: str
    symbol: str | None = None
    name: str | None = None
    decimals: int
    extensions: dict[str, str | None] | None = None
    logo_uri: str | None = None

class GetV3TokenMetaDataResponse(UnknownTokenResponse):
    """
        Model used to represent the **Token - Metadata (Single)** endpoint from birdeye API.

        Attributes:
            data: metadata of the requested token; `None` when Birdeye does not know the token.
            success: `True` when the API call completed without errors.
    """
    data: GetV3TokenMetaDataItem | None
    success: bool

class GetV3TokenMetaDataMultipleResponse(BaseModel):
    """
        Model used to represent the **Token - Metadata (Multiple)** endpoint from birdeye API.

        Attributes:
            data: dictionary keyed by token contract address; each value is the metadata payload
                for that token, or `None` when Birdeye does not know it.
            success: `True` when the API call completed without errors.
    """
    data: dict[str, GetV3TokenMetaDataItem | None]
    success: bool


# classes used on GET "Token - Market Data (Single)" and "Token - Market Data (Multiple)" endpoints
class GetV3TokenMarketDataItem(BaseModel):
    """
        Per-token market snapshot returned by the v3 Token - Market Data endpoints.

        Attributes:
            address: contract address of the token on the selected chain.
            price: latest known price of the token in USD; `None` if no price datapoint is available.
            liquidity: total on-chain liquidity of the token in USD; `None` if undetermined.
            total_supply: total on-chain supply of the token in UI units; `None` if undetermined.
            circulating_supply: currently circulating supply of the token in UI units; `None` if undetermined.
            fdv: fully-diluted valuation in USD; `None` when Birdeye cannot compute it.
            market_cap: current market capitalisation in USD; `None` when Birdeye cannot compute it.
            holder: number of distinct holders of the token; `None` if undetermined.
            is_scaled_ui_token: `True` when the token is a scaled-UI-amount SPL token (Solana only);
                `None` outside Solana or when undetermined.
            multiplier: scaling multiplier applied by the API to UI amounts of scaled-UI-amount tokens;
                `None` when not applicable.
    """
    address: str
    price: float | None = None
    liquidity: float | None = None
    total_supply: float | None = None
    circulating_supply: float | None = None
    fdv: float | None = None
    market_cap: float | None = None
    holder: int | None = None
    is_scaled_ui_token: bool | None = None
    multiplier: float | None = None

class GetV3TokenMarketDataResponse(UnknownTokenResponse):
    """
        Model used to represent the **Token - Market Data (Single)** endpoint from birdeye API.

        Attributes:
            data: market snapshot of the requested token.
            success: `True` when the API call completed without errors.
    """
    data: GetV3TokenMarketDataItem | None
    success: bool

class GetV3TokenMarketDataMultipleResponse(BaseModel):
    """
        Model used to represent the **Token - Market Data (Multiple)** endpoint from birdeye API.

        Attributes:
            data: dictionary keyed by token contract address; each value is the market snapshot for
                that token, or `None` when Birdeye does not know it.
            success: `True` when the API call completed without errors.
    """
    data: dict[str, GetV3TokenMarketDataItem | None]
    success: bool


# classes used on GET "Token - Trade Data (Single)" and "Token - Trade Data (Multiple)" endpoints
class GetV3TokenTradeDataItem(BaseModel):
    """
        Per-token trading-activity snapshot returned by the v3 Token - Trade Data endpoints.

        Bundles holder count, market count, latest price, price history at 1m/5m/30m/1h/2h/4h/6h/8h/12h/24h
        windows together with per-window (1m/5m/30m/1h/2h/4h/8h/24h) unique-wallet counts and full
        sell/buy/volume breakdowns vs the previous window. All field names are snake_case to mirror
        the API's JSON shape; no aliases are needed.

        Attributes:
            address: contract address of the token on the selected chain; `None` if the API omits it.
            holder: number of distinct holders of the token; `None` if undetermined.
            market: number of active markets (trading pairs) Birdeye tracks for the token; `None` if undetermined.
            last_trade_unix_time: unix-second timestamp of the last observed trade; `None` if no trades have been recorded.
            last_trade_human_time: ISO-8601 timestamp of the last observed trade; `None` if no trades have been recorded.
            price: latest known price of the token in USD; `None` if no price datapoint is available.
            history_1m_price: snapshot price of the token in USD at the start of the trailing 1m window; `None` if no datapoint for that window.
            price_change_1m_percent: price change vs the start of the trailing 1m window expressed in percent; `None` if the change cannot be computed.
            history_5m_price: snapshot price of the token in USD at the start of the trailing 5m window; `None` if no datapoint for that window.
            price_change_5m_percent: price change vs the start of the trailing 5m window expressed in percent; `None` if the change cannot be computed.
            history_30m_price: snapshot price of the token in USD at the start of the trailing 30m window; `None` if no datapoint for that window.
            price_change_30m_percent: price change vs the start of the trailing 30m window expressed in percent; `None` if the change cannot be computed.
            history_1h_price: snapshot price of the token in USD at the start of the trailing 1h window; `None` if no datapoint for that window.
            price_change_1h_percent: price change vs the start of the trailing 1h window expressed in percent; `None` if the change cannot be computed.
            history_2h_price: snapshot price of the token in USD at the start of the trailing 2h window; `None` if no datapoint for that window.
            price_change_2h_percent: price change vs the start of the trailing 2h window expressed in percent; `None` if the change cannot be computed.
            history_4h_price: snapshot price of the token in USD at the start of the trailing 4h window; `None` if no datapoint for that window.
            price_change_4h_percent: price change vs the start of the trailing 4h window expressed in percent; `None` if the change cannot be computed.
            history_6h_price: snapshot price of the token in USD at the start of the trailing 6h window; `None` if no datapoint for that window.
            price_change_6h_percent: price change vs the start of the trailing 6h window expressed in percent; `None` if the change cannot be computed.
            history_8h_price: snapshot price of the token in USD at the start of the trailing 8h window; `None` if no datapoint for that window.
            price_change_8h_percent: price change vs the start of the trailing 8h window expressed in percent; `None` if the change cannot be computed.
            history_12h_price: snapshot price of the token in USD at the start of the trailing 12h window; `None` if no datapoint for that window.
            price_change_12h_percent: price change vs the start of the trailing 12h window expressed in percent; `None` if the change cannot be computed.
            history_24h_price: snapshot price of the token in USD at the start of the trailing 24h window; `None` if no datapoint for that window.
            price_change_24h_percent: price change vs the start of the trailing 24h window expressed in percent; `None` if the change cannot be computed.
            unique_wallet_1m: count of unique wallets that traded the token during the trailing 1m window.
            unique_wallet_history_1m: count of unique wallets that traded the token during the previous 1m window.
            unique_wallet_1m_change_percent: percent change of unique wallets between the current and previous 1m windows; `None` if it cannot be computed.
            unique_wallet_5m: count of unique wallets that traded the token during the trailing 5m window.
            unique_wallet_history_5m: count of unique wallets that traded the token during the previous 5m window.
            unique_wallet_5m_change_percent: percent change of unique wallets between the current and previous 5m windows; `None` if it cannot be computed.
            unique_wallet_30m: count of unique wallets that traded the token during the trailing 30m window.
            unique_wallet_history_30m: count of unique wallets that traded the token during the previous 30m window.
            unique_wallet_30m_change_percent: percent change of unique wallets between the current and previous 30m windows; `None` if it cannot be computed.
            unique_wallet_1h: count of unique wallets that traded the token during the trailing 1h window.
            unique_wallet_history_1h: count of unique wallets that traded the token during the previous 1h window.
            unique_wallet_1h_change_percent: percent change of unique wallets between the current and previous 1h windows; `None` if it cannot be computed.
            unique_wallet_2h: count of unique wallets that traded the token during the trailing 2h window.
            unique_wallet_history_2h: count of unique wallets that traded the token during the previous 2h window.
            unique_wallet_2h_change_percent: percent change of unique wallets between the current and previous 2h windows; `None` if it cannot be computed.
            unique_wallet_4h: count of unique wallets that traded the token during the trailing 4h window.
            unique_wallet_history_4h: count of unique wallets that traded the token during the previous 4h window.
            unique_wallet_4h_change_percent: percent change of unique wallets between the current and previous 4h windows; `None` if it cannot be computed.
            unique_wallet_8h: count of unique wallets that traded the token during the trailing 8h window.
            unique_wallet_history_8h: count of unique wallets that traded the token during the previous 8h window.
            unique_wallet_8h_change_percent: percent change of unique wallets between the current and previous 8h windows; `None` if it cannot be computed.
            unique_wallet_24h: count of unique wallets that traded the token during the trailing 24h window.
            unique_wallet_history_24h: count of unique wallets that traded the token during the previous 24h window.
            unique_wallet_24h_change_percent: percent change of unique wallets between the current and previous 24h windows; `None` if it cannot be computed.
            trade_1m: total number of trades during the trailing 1m window.
            trade_history_1m: total number of trades during the previous 1m window.
            trade_1m_change_percent: percent change of trade count between the current and previous 1m windows.
            sell_1m: number of sell trades during the trailing 1m window.
            sell_history_1m: number of sell trades during the previous 1m window.
            sell_1m_change_percent: percent change of sell count between the current and previous 1m windows.
            buy_1m: number of buy trades during the trailing 1m window.
            buy_history_1m: number of buy trades during the previous 1m window.
            buy_1m_change_percent: percent change of buy count between the current and previous 1m windows.
            volume_1m: traded volume during the trailing 1m window in token UI units.
            volume_1m_usd: traded volume during the trailing 1m window in USD.
            volume_history_1m: traded volume during the previous 1m window in token UI units.
            volume_history_1m_usd: traded volume during the previous 1m window in USD.
            volume_1m_change_percent: percent change of traded volume between the current and previous 1m windows.
            volume_buy_1m: buy-side traded volume during the trailing 1m window in token UI units.
            volume_buy_1m_usd: buy-side traded volume during the trailing 1m window in USD.
            volume_buy_history_1m: buy-side traded volume during the previous 1m window in token UI units.
            volume_buy_history_1m_usd: buy-side traded volume during the previous 1m window in USD.
            volume_buy_1m_change_percent: percent change of buy-side traded volume between the current and previous 1m windows.
            volume_sell_1m: sell-side traded volume during the trailing 1m window in token UI units.
            volume_sell_1m_usd: sell-side traded volume during the trailing 1m window in USD.
            volume_sell_history_1m: sell-side traded volume during the previous 1m window in token UI units.
            volume_sell_history_1m_usd: sell-side traded volume during the previous 1m window in USD.
            volume_sell_1m_change_percent: percent change of sell-side traded volume between the current and previous 1m windows.
            trade_5m: total number of trades during the trailing 5m window.
            trade_history_5m: total number of trades during the previous 5m window.
            trade_5m_change_percent: percent change of trade count between the current and previous 5m windows.
            sell_5m: number of sell trades during the trailing 5m window.
            sell_history_5m: number of sell trades during the previous 5m window.
            sell_5m_change_percent: percent change of sell count between the current and previous 5m windows.
            buy_5m: number of buy trades during the trailing 5m window.
            buy_history_5m: number of buy trades during the previous 5m window.
            buy_5m_change_percent: percent change of buy count between the current and previous 5m windows.
            volume_5m: traded volume during the trailing 5m window in token UI units.
            volume_5m_usd: traded volume during the trailing 5m window in USD.
            volume_history_5m: traded volume during the previous 5m window in token UI units.
            volume_history_5m_usd: traded volume during the previous 5m window in USD.
            volume_5m_change_percent: percent change of traded volume between the current and previous 5m windows.
            volume_buy_5m: buy-side traded volume during the trailing 5m window in token UI units.
            volume_buy_5m_usd: buy-side traded volume during the trailing 5m window in USD.
            volume_buy_history_5m: buy-side traded volume during the previous 5m window in token UI units.
            volume_buy_history_5m_usd: buy-side traded volume during the previous 5m window in USD.
            volume_buy_5m_change_percent: percent change of buy-side traded volume between the current and previous 5m windows.
            volume_sell_5m: sell-side traded volume during the trailing 5m window in token UI units.
            volume_sell_5m_usd: sell-side traded volume during the trailing 5m window in USD.
            volume_sell_history_5m: sell-side traded volume during the previous 5m window in token UI units.
            volume_sell_history_5m_usd: sell-side traded volume during the previous 5m window in USD.
            volume_sell_5m_change_percent: percent change of sell-side traded volume between the current and previous 5m windows.
            trade_30m: total number of trades during the trailing 30m window.
            trade_history_30m: total number of trades during the previous 30m window.
            trade_30m_change_percent: percent change of trade count between the current and previous 30m windows.
            sell_30m: number of sell trades during the trailing 30m window.
            sell_history_30m: number of sell trades during the previous 30m window.
            sell_30m_change_percent: percent change of sell count between the current and previous 30m windows.
            buy_30m: number of buy trades during the trailing 30m window.
            buy_history_30m: number of buy trades during the previous 30m window.
            buy_30m_change_percent: percent change of buy count between the current and previous 30m windows.
            volume_30m: traded volume during the trailing 30m window in token UI units.
            volume_30m_usd: traded volume during the trailing 30m window in USD.
            volume_history_30m: traded volume during the previous 30m window in token UI units.
            volume_history_30m_usd: traded volume during the previous 30m window in USD.
            volume_30m_change_percent: percent change of traded volume between the current and previous 30m windows.
            volume_buy_30m: buy-side traded volume during the trailing 30m window in token UI units.
            volume_buy_30m_usd: buy-side traded volume during the trailing 30m window in USD.
            volume_buy_history_30m: buy-side traded volume during the previous 30m window in token UI units.
            volume_buy_history_30m_usd: buy-side traded volume during the previous 30m window in USD.
            volume_buy_30m_change_percent: percent change of buy-side traded volume between the current and previous 30m windows.
            volume_sell_30m: sell-side traded volume during the trailing 30m window in token UI units.
            volume_sell_30m_usd: sell-side traded volume during the trailing 30m window in USD.
            volume_sell_history_30m: sell-side traded volume during the previous 30m window in token UI units.
            volume_sell_history_30m_usd: sell-side traded volume during the previous 30m window in USD.
            volume_sell_30m_change_percent: percent change of sell-side traded volume between the current and previous 30m windows.
            trade_1h: total number of trades during the trailing 1h window.
            trade_history_1h: total number of trades during the previous 1h window.
            trade_1h_change_percent: percent change of trade count between the current and previous 1h windows.
            sell_1h: number of sell trades during the trailing 1h window.
            sell_history_1h: number of sell trades during the previous 1h window.
            sell_1h_change_percent: percent change of sell count between the current and previous 1h windows.
            buy_1h: number of buy trades during the trailing 1h window.
            buy_history_1h: number of buy trades during the previous 1h window.
            buy_1h_change_percent: percent change of buy count between the current and previous 1h windows.
            volume_1h: traded volume during the trailing 1h window in token UI units.
            volume_1h_usd: traded volume during the trailing 1h window in USD.
            volume_history_1h: traded volume during the previous 1h window in token UI units.
            volume_history_1h_usd: traded volume during the previous 1h window in USD.
            volume_1h_change_percent: percent change of traded volume between the current and previous 1h windows.
            volume_buy_1h: buy-side traded volume during the trailing 1h window in token UI units.
            volume_buy_1h_usd: buy-side traded volume during the trailing 1h window in USD.
            volume_buy_history_1h: buy-side traded volume during the previous 1h window in token UI units.
            volume_buy_history_1h_usd: buy-side traded volume during the previous 1h window in USD.
            volume_buy_1h_change_percent: percent change of buy-side traded volume between the current and previous 1h windows.
            volume_sell_1h: sell-side traded volume during the trailing 1h window in token UI units.
            volume_sell_1h_usd: sell-side traded volume during the trailing 1h window in USD.
            volume_sell_history_1h: sell-side traded volume during the previous 1h window in token UI units.
            volume_sell_history_1h_usd: sell-side traded volume during the previous 1h window in USD.
            volume_sell_1h_change_percent: percent change of sell-side traded volume between the current and previous 1h windows.
            trade_2h: total number of trades during the trailing 2h window.
            trade_history_2h: total number of trades during the previous 2h window.
            trade_2h_change_percent: percent change of trade count between the current and previous 2h windows.
            sell_2h: number of sell trades during the trailing 2h window.
            sell_history_2h: number of sell trades during the previous 2h window.
            sell_2h_change_percent: percent change of sell count between the current and previous 2h windows.
            buy_2h: number of buy trades during the trailing 2h window.
            buy_history_2h: number of buy trades during the previous 2h window.
            buy_2h_change_percent: percent change of buy count between the current and previous 2h windows.
            volume_2h: traded volume during the trailing 2h window in token UI units.
            volume_2h_usd: traded volume during the trailing 2h window in USD.
            volume_history_2h: traded volume during the previous 2h window in token UI units.
            volume_history_2h_usd: traded volume during the previous 2h window in USD.
            volume_2h_change_percent: percent change of traded volume between the current and previous 2h windows.
            volume_buy_2h: buy-side traded volume during the trailing 2h window in token UI units.
            volume_buy_2h_usd: buy-side traded volume during the trailing 2h window in USD.
            volume_buy_history_2h: buy-side traded volume during the previous 2h window in token UI units.
            volume_buy_history_2h_usd: buy-side traded volume during the previous 2h window in USD.
            volume_buy_2h_change_percent: percent change of buy-side traded volume between the current and previous 2h windows.
            volume_sell_2h: sell-side traded volume during the trailing 2h window in token UI units.
            volume_sell_2h_usd: sell-side traded volume during the trailing 2h window in USD.
            volume_sell_history_2h: sell-side traded volume during the previous 2h window in token UI units.
            volume_sell_history_2h_usd: sell-side traded volume during the previous 2h window in USD.
            volume_sell_2h_change_percent: percent change of sell-side traded volume between the current and previous 2h windows.
            trade_4h: total number of trades during the trailing 4h window.
            trade_history_4h: total number of trades during the previous 4h window.
            trade_4h_change_percent: percent change of trade count between the current and previous 4h windows.
            sell_4h: number of sell trades during the trailing 4h window.
            sell_history_4h: number of sell trades during the previous 4h window.
            sell_4h_change_percent: percent change of sell count between the current and previous 4h windows.
            buy_4h: number of buy trades during the trailing 4h window.
            buy_history_4h: number of buy trades during the previous 4h window.
            buy_4h_change_percent: percent change of buy count between the current and previous 4h windows.
            volume_4h: traded volume during the trailing 4h window in token UI units.
            volume_4h_usd: traded volume during the trailing 4h window in USD.
            volume_history_4h: traded volume during the previous 4h window in token UI units.
            volume_history_4h_usd: traded volume during the previous 4h window in USD.
            volume_4h_change_percent: percent change of traded volume between the current and previous 4h windows.
            volume_buy_4h: buy-side traded volume during the trailing 4h window in token UI units.
            volume_buy_4h_usd: buy-side traded volume during the trailing 4h window in USD.
            volume_buy_history_4h: buy-side traded volume during the previous 4h window in token UI units.
            volume_buy_history_4h_usd: buy-side traded volume during the previous 4h window in USD.
            volume_buy_4h_change_percent: percent change of buy-side traded volume between the current and previous 4h windows.
            volume_sell_4h: sell-side traded volume during the trailing 4h window in token UI units.
            volume_sell_4h_usd: sell-side traded volume during the trailing 4h window in USD.
            volume_sell_history_4h: sell-side traded volume during the previous 4h window in token UI units.
            volume_sell_history_4h_usd: sell-side traded volume during the previous 4h window in USD.
            volume_sell_4h_change_percent: percent change of sell-side traded volume between the current and previous 4h windows.
            trade_8h: total number of trades during the trailing 8h window.
            trade_history_8h: total number of trades during the previous 8h window.
            trade_8h_change_percent: percent change of trade count between the current and previous 8h windows.
            sell_8h: number of sell trades during the trailing 8h window.
            sell_history_8h: number of sell trades during the previous 8h window.
            sell_8h_change_percent: percent change of sell count between the current and previous 8h windows.
            buy_8h: number of buy trades during the trailing 8h window.
            buy_history_8h: number of buy trades during the previous 8h window.
            buy_8h_change_percent: percent change of buy count between the current and previous 8h windows.
            volume_8h: traded volume during the trailing 8h window in token UI units.
            volume_8h_usd: traded volume during the trailing 8h window in USD.
            volume_history_8h: traded volume during the previous 8h window in token UI units.
            volume_history_8h_usd: traded volume during the previous 8h window in USD.
            volume_8h_change_percent: percent change of traded volume between the current and previous 8h windows.
            volume_buy_8h: buy-side traded volume during the trailing 8h window in token UI units.
            volume_buy_8h_usd: buy-side traded volume during the trailing 8h window in USD.
            volume_buy_history_8h: buy-side traded volume during the previous 8h window in token UI units.
            volume_buy_history_8h_usd: buy-side traded volume during the previous 8h window in USD.
            volume_buy_8h_change_percent: percent change of buy-side traded volume between the current and previous 8h windows.
            volume_sell_8h: sell-side traded volume during the trailing 8h window in token UI units.
            volume_sell_8h_usd: sell-side traded volume during the trailing 8h window in USD.
            volume_sell_history_8h: sell-side traded volume during the previous 8h window in token UI units.
            volume_sell_history_8h_usd: sell-side traded volume during the previous 8h window in USD.
            volume_sell_8h_change_percent: percent change of sell-side traded volume between the current and previous 8h windows.
            trade_24h: total number of trades during the trailing 24h window.
            trade_history_24h: total number of trades during the previous 24h window.
            trade_24h_change_percent: percent change of trade count between the current and previous 24h windows.
            sell_24h: number of sell trades during the trailing 24h window.
            sell_history_24h: number of sell trades during the previous 24h window.
            sell_24h_change_percent: percent change of sell count between the current and previous 24h windows.
            buy_24h: number of buy trades during the trailing 24h window.
            buy_history_24h: number of buy trades during the previous 24h window.
            buy_24h_change_percent: percent change of buy count between the current and previous 24h windows.
            volume_24h: traded volume during the trailing 24h window in token UI units.
            volume_24h_usd: traded volume during the trailing 24h window in USD.
            volume_history_24h: traded volume during the previous 24h window in token UI units.
            volume_history_24h_usd: traded volume during the previous 24h window in USD.
            volume_24h_change_percent: percent change of traded volume between the current and previous 24h windows.
            volume_buy_24h: buy-side traded volume during the trailing 24h window in token UI units.
            volume_buy_24h_usd: buy-side traded volume during the trailing 24h window in USD.
            volume_buy_history_24h: buy-side traded volume during the previous 24h window in token UI units.
            volume_buy_history_24h_usd: buy-side traded volume during the previous 24h window in USD.
            volume_buy_24h_change_percent: percent change of buy-side traded volume between the current and previous 24h windows.
            volume_sell_24h: sell-side traded volume during the trailing 24h window in token UI units.
            volume_sell_24h_usd: sell-side traded volume during the trailing 24h window in USD.
            volume_sell_history_24h: sell-side traded volume during the previous 24h window in token UI units.
            volume_sell_history_24h_usd: sell-side traded volume during the previous 24h window in USD.
            volume_sell_24h_change_percent: percent change of sell-side traded volume between the current and previous 24h windows.
            is_scaled_ui_token: `True` when the token is a scaled-UI-amount SPL token (Solana only); `None` outside Solana or when undetermined.
            multiplier: scaling multiplier applied by the API to UI amounts of scaled-UI-amount tokens; `None` when not applicable.
    """
    address: str | None = None
    holder: int | None = None
    market: int | None = None
    last_trade_unix_time: int | None = None
    last_trade_human_time: datetime | None = None
    price: float | None = None
    history_1m_price: float | None = None
    price_change_1m_percent: float | None = None
    history_5m_price: float | None = None
    price_change_5m_percent: float | None = None
    history_30m_price: float | None = None
    price_change_30m_percent: float | None = None
    history_1h_price: float | None = None
    price_change_1h_percent: float | None = None
    history_2h_price: float | None = None
    price_change_2h_percent: float | None = None
    history_4h_price: float | None = None
    price_change_4h_percent: float | None = None
    history_6h_price: float | None = None
    price_change_6h_percent: float | None = None
    history_8h_price: float | None = None
    price_change_8h_percent: float | None = None
    history_12h_price: float | None = None
    price_change_12h_percent: float | None = None
    history_24h_price: float | None = None
    price_change_24h_percent: float | None = None
    unique_wallet_1m: int | None = None
    unique_wallet_history_1m: int | None = None
    unique_wallet_1m_change_percent: float | None = None
    unique_wallet_5m: int | None = None
    unique_wallet_history_5m: int | None = None
    unique_wallet_5m_change_percent: float | None = None
    unique_wallet_30m: int | None = None
    unique_wallet_history_30m: int | None = None
    unique_wallet_30m_change_percent: float | None = None
    unique_wallet_1h: int | None = None
    unique_wallet_history_1h: int | None = None
    unique_wallet_1h_change_percent: float | None = None
    unique_wallet_2h: int | None = None
    unique_wallet_history_2h: int | None = None
    unique_wallet_2h_change_percent: float | None = None
    unique_wallet_4h: int | None = None
    unique_wallet_history_4h: int | None = None
    unique_wallet_4h_change_percent: float | None = None
    unique_wallet_8h: int | None = None
    unique_wallet_history_8h: int | None = None
    unique_wallet_8h_change_percent: float | None = None
    unique_wallet_24h: int | None = None
    unique_wallet_history_24h: int | None = None
    unique_wallet_24h_change_percent: float | None = None
    trade_1m: int | None = None
    trade_history_1m: int | None = None
    trade_1m_change_percent: float | None = None
    sell_1m: int | None = None
    sell_history_1m: int | None = None
    sell_1m_change_percent: float | None = None
    buy_1m: int | None = None
    buy_history_1m: int | None = None
    buy_1m_change_percent: float | None = None
    volume_1m: float | None = None
    volume_1m_usd: float | None = None
    volume_history_1m: float | None = None
    volume_history_1m_usd: float | None = None
    volume_1m_change_percent: float | None = None
    volume_buy_1m: float | None = None
    volume_buy_1m_usd: float | None = None
    volume_buy_history_1m: float | None = None
    volume_buy_history_1m_usd: float | None = None
    volume_buy_1m_change_percent: float | None = None
    volume_sell_1m: float | None = None
    volume_sell_1m_usd: float | None = None
    volume_sell_history_1m: float | None = None
    volume_sell_history_1m_usd: float | None = None
    volume_sell_1m_change_percent: float | None = None
    trade_5m: int | None = None
    trade_history_5m: int | None = None
    trade_5m_change_percent: float | None = None
    sell_5m: int | None = None
    sell_history_5m: int | None = None
    sell_5m_change_percent: float | None = None
    buy_5m: int | None = None
    buy_history_5m: int | None = None
    buy_5m_change_percent: float | None = None
    volume_5m: float | None = None
    volume_5m_usd: float | None = None
    volume_history_5m: float | None = None
    volume_history_5m_usd: float | None = None
    volume_5m_change_percent: float | None = None
    volume_buy_5m: float | None = None
    volume_buy_5m_usd: float | None = None
    volume_buy_history_5m: float | None = None
    volume_buy_history_5m_usd: float | None = None
    volume_buy_5m_change_percent: float | None = None
    volume_sell_5m: float | None = None
    volume_sell_5m_usd: float | None = None
    volume_sell_history_5m: float | None = None
    volume_sell_history_5m_usd: float | None = None
    volume_sell_5m_change_percent: float | None = None
    trade_30m: int | None = None
    trade_history_30m: int | None = None
    trade_30m_change_percent: float | None = None
    sell_30m: int | None = None
    sell_history_30m: int | None = None
    sell_30m_change_percent: float | None = None
    buy_30m: int | None = None
    buy_history_30m: int | None = None
    buy_30m_change_percent: float | None = None
    volume_30m: float | None = None
    volume_30m_usd: float | None = None
    volume_history_30m: float | None = None
    volume_history_30m_usd: float | None = None
    volume_30m_change_percent: float | None = None
    volume_buy_30m: float | None = None
    volume_buy_30m_usd: float | None = None
    volume_buy_history_30m: float | None = None
    volume_buy_history_30m_usd: float | None = None
    volume_buy_30m_change_percent: float | None = None
    volume_sell_30m: float | None = None
    volume_sell_30m_usd: float | None = None
    volume_sell_history_30m: float | None = None
    volume_sell_history_30m_usd: float | None = None
    volume_sell_30m_change_percent: float | None = None
    trade_1h: int | None = None
    trade_history_1h: int | None = None
    trade_1h_change_percent: float | None = None
    sell_1h: int | None = None
    sell_history_1h: int | None = None
    sell_1h_change_percent: float | None = None
    buy_1h: int | None = None
    buy_history_1h: int | None = None
    buy_1h_change_percent: float | None = None
    volume_1h: float | None = None
    volume_1h_usd: float | None = None
    volume_history_1h: float | None = None
    volume_history_1h_usd: float | None = None
    volume_1h_change_percent: float | None = None
    volume_buy_1h: float | None = None
    volume_buy_1h_usd: float | None = None
    volume_buy_history_1h: float | None = None
    volume_buy_history_1h_usd: float | None = None
    volume_buy_1h_change_percent: float | None = None
    volume_sell_1h: float | None = None
    volume_sell_1h_usd: float | None = None
    volume_sell_history_1h: float | None = None
    volume_sell_history_1h_usd: float | None = None
    volume_sell_1h_change_percent: float | None = None
    trade_2h: int | None = None
    trade_history_2h: int | None = None
    trade_2h_change_percent: float | None = None
    sell_2h: int | None = None
    sell_history_2h: int | None = None
    sell_2h_change_percent: float | None = None
    buy_2h: int | None = None
    buy_history_2h: int | None = None
    buy_2h_change_percent: float | None = None
    volume_2h: float | None = None
    volume_2h_usd: float | None = None
    volume_history_2h: float | None = None
    volume_history_2h_usd: float | None = None
    volume_2h_change_percent: float | None = None
    volume_buy_2h: float | None = None
    volume_buy_2h_usd: float | None = None
    volume_buy_history_2h: float | None = None
    volume_buy_history_2h_usd: float | None = None
    volume_buy_2h_change_percent: float | None = None
    volume_sell_2h: float | None = None
    volume_sell_2h_usd: float | None = None
    volume_sell_history_2h: float | None = None
    volume_sell_history_2h_usd: float | None = None
    volume_sell_2h_change_percent: float | None = None
    trade_4h: int | None = None
    trade_history_4h: int | None = None
    trade_4h_change_percent: float | None = None
    sell_4h: int | None = None
    sell_history_4h: int | None = None
    sell_4h_change_percent: float | None = None
    buy_4h: int | None = None
    buy_history_4h: int | None = None
    buy_4h_change_percent: float | None = None
    volume_4h: float | None = None
    volume_4h_usd: float | None = None
    volume_history_4h: float | None = None
    volume_history_4h_usd: float | None = None
    volume_4h_change_percent: float | None = None
    volume_buy_4h: float | None = None
    volume_buy_4h_usd: float | None = None
    volume_buy_history_4h: float | None = None
    volume_buy_history_4h_usd: float | None = None
    volume_buy_4h_change_percent: float | None = None
    volume_sell_4h: float | None = None
    volume_sell_4h_usd: float | None = None
    volume_sell_history_4h: float | None = None
    volume_sell_history_4h_usd: float | None = None
    volume_sell_4h_change_percent: float | None = None
    trade_8h: int | None = None
    trade_history_8h: int | None = None
    trade_8h_change_percent: float | None = None
    sell_8h: int | None = None
    sell_history_8h: int | None = None
    sell_8h_change_percent: float | None = None
    buy_8h: int | None = None
    buy_history_8h: int | None = None
    buy_8h_change_percent: float | None = None
    volume_8h: float | None = None
    volume_8h_usd: float | None = None
    volume_history_8h: float | None = None
    volume_history_8h_usd: float | None = None
    volume_8h_change_percent: float | None = None
    volume_buy_8h: float | None = None
    volume_buy_8h_usd: float | None = None
    volume_buy_history_8h: float | None = None
    volume_buy_history_8h_usd: float | None = None
    volume_buy_8h_change_percent: float | None = None
    volume_sell_8h: float | None = None
    volume_sell_8h_usd: float | None = None
    volume_sell_history_8h: float | None = None
    volume_sell_history_8h_usd: float | None = None
    volume_sell_8h_change_percent: float | None = None
    trade_24h: int | None = None
    trade_history_24h: int | None = None
    trade_24h_change_percent: float | None = None
    sell_24h: int | None = None
    sell_history_24h: int | None = None
    sell_24h_change_percent: float | None = None
    buy_24h: int | None = None
    buy_history_24h: int | None = None
    buy_24h_change_percent: float | None = None
    volume_24h: float | None = None
    volume_24h_usd: float | None = None
    volume_history_24h: float | None = None
    volume_history_24h_usd: float | None = None
    volume_24h_change_percent: float | None = None
    volume_buy_24h: float | None = None
    volume_buy_24h_usd: float | None = None
    volume_buy_history_24h: float | None = None
    volume_buy_history_24h_usd: float | None = None
    volume_buy_24h_change_percent: float | None = None
    volume_sell_24h: float | None = None
    volume_sell_24h_usd: float | None = None
    volume_sell_history_24h: float | None = None
    volume_sell_history_24h_usd: float | None = None
    volume_sell_24h_change_percent: float | None = None
    is_scaled_ui_token: bool | None = None
    multiplier: float | None = None

    @field_validator("last_trade_human_time")
    def parse_last_trade_human_time(cls, dt_raw: str | datetime | None) -> datetime | None:
        if isinstance(dt_raw, str):
            return datetime.fromisoformat(dt_raw.replace("Z", "+00:00"))
        return dt_raw

class GetV3TokenTradeDataResponse(BaseModel):
    """
        Model used to represent the **Token - Trade Data (Single)** endpoint from birdeye API.

        Attributes:
            data: trading-activity snapshot of the requested token.
            success: `True` when the API call completed without errors.
    """
    data: GetV3TokenTradeDataItem
    success: bool

class GetV3TokenTradeDataMultipleResponse(BaseModel):
    """
        Model used to represent the **Token - Trade Data (Multiple)** endpoint from birdeye API.

        Attributes:
            data: dictionary keyed by token contract address; each value is the trading-activity
                snapshot for that token, or `None` when Birdeye does not know it.
            success: `True` when the API call completed without errors.
    """
    data: dict[str, GetV3TokenTradeDataItem | None]
    success: bool

# classes used on GET "Token - Liquidity (Single)" and "Token - Liquidity (Multiple)" endpoints
class GetV3TokenExitLiquidityPrice(BaseModel):
    """
        Latest price datapoint used by the Birdeye exit-liquidity computation.

        Attributes:
            value: the price expressed in the response's `currency` (typically USD).
            update_unix_time: unix-second timestamp at which Birdeye last refreshed the price.
            update_human_time: ISO-8601 timestamp matching `update_unix_time`.
            update_in_slot: chain slot at which the price was observed.
    """
    value: float
    update_unix_time: int
    update_human_time: str
    update_in_slot: int

class GetV3TokenExitLiquidityItem(BaseModel):
    """
        Single token entry of the Birdeye Token - Liquidity (exit liquidity) endpoint.

        The exit-liquidity figure is Birdeye's estimate of how much value the largest holders could
        realistically extract by selling without crashing the price, computed from the on-chain
        liquidity profile of the token's biggest markets.

        Attributes:
            token: contract address of the token (mirrors `address` and is kept for API compatibility).
            exit_liquidity: estimated value, in `currency`, that the biggest holders could exit without
                wrecking the price.
            liquidity: total on-chain liquidity of the token expressed in `currency`.
            price: latest price datapoint used to derive `exit_liquidity` and `liquidity`.
            currency: ISO-style currency code the numeric fields above are expressed in (typically `USD`).
            address: contract address of the token on the selected chain.
            name: human-readable name of the token; `None` if unknown.
            symbol: ticker symbol of the token; `None` if unknown.
            decimals: number of decimal places used by the token.
            extensions: free-form metadata bag (website, social links, ...); individual values may be
                `None`, and the whole dict can be `None` when Birdeye has no extra metadata.
            logo_uri: URL of the token logo; `None` if Birdeye does not have a logo for the token.
    """
    token: str
    exit_liquidity: float
    liquidity: float
    price: GetV3TokenExitLiquidityPrice
    currency: str
    address: str
    name: str | None = None
    symbol: str | None = None
    decimals: int
    extensions: dict[str, str | None] | None = None
    logo_uri: str | None = None

class GetV3TokenExitLiquidityResponse(BaseModel):
    """
        Model used to represent the **Token - Liquidity (Single)** endpoint from birdeye API.

        Attributes:
            data: exit-liquidity payload of the requested token.
            success: `True` when the API call completed without errors.
    """
    data: GetV3TokenExitLiquidityItem
    success: bool

class GetV3TokenExitLiquidityMultipleData(BaseModel):
    """
        Payload of the Token - Liquidity (Multiple) response.

        Attributes:
            items: list of exit-liquidity entries, one per requested token. Unrecognised addresses are
                omitted from the list.
    """
    items: list[GetV3TokenExitLiquidityItem]

class GetV3TokenExitLiquidityMultipleResponse(BaseModel):
    """
        Model used to represent the **Token - Liquidity (Multiple)** endpoint from birdeye API.

        Attributes:
            data: payload containing the list of exit-liquidity entries.
            success: `True` when the API call completed without errors.
    """
    data: GetV3TokenExitLiquidityMultipleData
    success: bool


# classes used on GET "All-Time Trades (Single)" and POST "All-Time Trades (Multiple)" endpoints
class GetV3AllTimeTradesItem(BaseModel):
    """
        Aggregate trade statistics for a single token over the requested time frame,
        as returned by the Birdeye v3 All-Time Trades endpoints.

        Attributes:
            address: contract address of the token on the selected chain; `None` when the
                address is used as the key of the enclosing dict in the multiple response.
            total_volume: cumulative traded volume in token UI units over the time frame;
                `None` if not available.
            total_volume_usd: cumulative traded volume expressed in USD over the time frame;
                `None` if not available.
            volume_buy: buy-side volume in token UI units over the time frame;
                `None` if not available.
            volume_buy_usd: buy-side volume in USD over the time frame; `None` if not available.
            volume_sell: sell-side volume in token UI units over the time frame;
                `None` if not available.
            volume_sell_usd: sell-side volume in USD over the time frame; `None` if not available.
            total_trade: total number of trades (buys + sells) over the time frame;
                `None` if not available.
            buy: number of buy-side trades over the time frame; `None` if not available.
            sell: number of sell-side trades over the time frame; `None` if not available.
    """
    address: str | None = None
    total_volume: float | None = None
    total_volume_usd: float | None = None
    volume_buy: float | None = None
    volume_buy_usd: float | None = None
    volume_sell: float | None = None
    volume_sell_usd: float | None = None
    total_trade: int | None = None
    buy: int | None = None
    sell: int | None = None

class GetV3AllTimeTradesResponse(BaseModel):
    """
        Model used to represent both the **All-Time Trades (Single)** and
        **All-Time Trades (Multiple)** endpoints from the Birdeye v3 API.
        Both variants return the same envelope: a list of per-token trade-statistics
        items for the selected time frame.

        Attributes:
            data: list of trade-statistics items; one entry per requested token address.
            success: `True` when the API call completed without errors.
    """
    data: list[GetV3AllTimeTradesItem]
    success: bool
