---
title: Home
hide:
  - navigation
---

<div class="cy-hero">
  <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m12 6.7l1.45 3.85L17.3 12l-3.85 1.45L12 17.3l-1.45-3.85L6.7 12l3.85-1.45zM12 1L9 9l-8 3l8 3l3 8l3-8l8-3l-8-3z"/></svg>
  <div class="cy-hero__text">
    <h1 id="cyhole">cyhole</h1>
    <p>One Python interface to the crypto APIs you use.</p>
    <div class="cy-badges">
      <a href="https://pypi.org/project/cyhole"><img src="https://img.shields.io/pypi/pyversions/cyhole.svg?color=%2334D058" alt="Supported Python versions" height="20"></a>
      <a href="https://pypi.org/project/cyhole"><img src="https://img.shields.io/pypi/v/cyhole?color=%2334D058&amp;label=pypi" alt="PyPI version" height="20"></a>
      <a href="https://github.com/zazza123/cyhole/actions/workflows/execute-tests.yml?query=branch%3Amain+event%3Apush"><img src="https://github.com/zazza123/cyhole/actions/workflows/execute-tests.yml/badge.svg?branch=main&amp;event=push" alt="Tests" height="20"></a>
      <a href="https://coverage-badge.samuelcolvin.workers.dev/redirect/zazza123/cyhole"><img src="https://coverage-badge.samuelcolvin.workers.dev/zazza123/cyhole.svg" alt="Coverage" height="20"></a>
      <a href="https://pepy.tech/project/cyhole"><img src="https://static.pepy.tech/badge/cyhole/month" alt="Downloads per month" height="20"></a>
      <a href="https://github.com/zazza123/cyhole/blob/main/LICENSE"><img src="https://img.shields.io/github/license/zazza123/cyhole.svg" alt="License" height="20"></a>
    </div>
  </div>
</div>

`cyhole` turns the most popular crypto APIs into Python objects. Each API is an [`Interaction`](interactions/index.md): every endpoint is a method, and every response is a typed [pydantic](https://docs.pydantic.dev) model that your editor can complete.

- **Synchronous and asynchronous**: every endpoint is available in both, with the same name and the same parameters.
- **Typed responses**: prices, trades, holders and transactions arrive as documented fields, not as raw dictionaries.
- **The same shape everywhere**: once you know one interaction you know them all.
- **Clear errors**: a wrong key, a rate limit or a refused request raises its own exception.

## Installation

`cyhole` needs Python 3.12 or newer.

```sh
pip install cyhole
```

## Quickstart

The price of SOL from DexScreener, which needs no API key:

=== "Synchronous"

    ```python
    from cyhole.dex_screener import DexScreener

    SOL = "So11111111111111111111111111111111111111112"

    api = DexScreener()
    pairs = api.client.get_tokens("solana", SOL)

    pair = pairs.root[0]
    print(pair.dex_id, pair.base_token.symbol, pair.price_usd)
    ```

=== "Asynchronous"

    ```python
    import asyncio

    from cyhole.dex_screener import DexScreener

    SOL = "So11111111111111111111111111111111111111112"


    async def main() -> None:
        api = DexScreener()
        async with api.async_client as client:
            pairs = await client.get_tokens("solana", SOL)

        pair = pairs.root[0]
        print(pair.dex_id, pair.base_token.symbol, pair.price_usd)


    asyncio.run(main())
    ```

## Interactions

| Interaction | What it gives you | API key |
|-------------|-------------------|---------|
| [`Birdeye`](interactions/birdeye/index.md) | Token data and prices in real time, on several blockchains | Required |
| [`DexScreener`](interactions/dex_screener/index.md) | Trading pairs, liquidity and volumes across decentralized exchanges | Not needed |
| [`Gecko`](interactions/gecko/index.md) | GeckoTerminal's pools, candles, trades and holders on more than 250 chains | Optional, for higher limits and more endpoints |
| [`Helius`](interactions/helius/index.md) | Solana's digital assets, transactions and live updates through WebSocket | Required |
| [`Jupiter`](interactions/jupiter/index.md) | Quotes, swaps and orders on Solana | Depends on the plan |
| [`Rugcheck`](interactions/rugcheck/index.md) | Security reports of Solana tokens | Only for authenticated endpoints |
| Solscan, [`v1`](interactions/solscan/v1/index.md) and [`v2`](interactions/solscan/v2/index.md) | Accounts, tokens and transactions of the Solana blockchain | Required |

## Where to go next

- [Interactions](interactions/index.md): how an interaction is built, and the reference of each one.
- [Development](development/index.md): add an API or work on the library.
- [Changelog](changelog.md): what changed in each version.
- [Discussions](https://github.com/zazza123/cyhole/discussions): questions and ideas.
