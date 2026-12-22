---
title: Jupiter
---

# :simple-hal: - Jupiter { #-jupiter }

Jupiter ([https://jup.ag](https://jup.ag)) is one of the most popular DEX on Solana ecosystem with an active community, the cats! The platform provides many useful services directly from the site, but it also gives the possibility to other developers to create new powerful tools via the many **open to use** API endopints. Jupiter's documentation is well written and can be access from [here](https://station.jup.ag/docs).

The API connector is [`Jupiter`](../jupiter/interaction.md) class imported from `cyhole.jupiter` path.

## Quick Examples

### Get Latest Token Price

Extract the latest `JUP` buy price over `USDC` in few lines of code by using [`get_price`](../jupiter/interaction.md#cyhole.jupiter.Jupiter._get_price) in **asynchronous** logic.

```py
import asyncio
from cyhole.jupiter import Jupiter
from cyhole.core.token.solana import JUP

# get current price of JUP on Solana
async def main() -> None:
    jupiter = Jupiter()
    async with jupiter.async_client as client:
        response = await client.get_price([JUP.address])
        print("Current JUP/USD:", response.data[JUP.address].usd_price)

asyncio.run(main())
```

### Create Limit Order Transaction

Get the transaction for the creation of a new Limit Order by using `post_limit_order_create` in **synchronous** logic.

```py
from solders.keypair import Keypair

from cyhole.jupiter import Jupiter
from cyhole.jupiter.schema import PostLimitOrderCreateBody
from cyhole.core.token.solana import JUP, USDC

jupiter = Jupiter()

# create body for the request
key = Keypair()
body = PostLimitOrderCreateBody(
    user_public_key = "YOUR-WALLET-PUBLIC-KEY",
    input_amount = 100_000,
    output_amount = 100_000,
    input_token = USDC.address,
    output_token = JUP.address,
    base = str(key.pubkey())
)

# send request
response = jupiter.client.post_limit_order_create(body)
print("Transaction:", response.transaction)
```

!!! info
    The transaction should be then signed and sent on RPC to be validated and executed.

## Content

The documentation follows the library's structure by providing all the technical details required to use it.

<div class="grid cards" markdown>

-   :material-connection:{ .lg .middle } __Connector__

    ---

    `cyhole.jupiter` - Explore the [`Jupiter`](../jupiter/interaction.md) API connector and all its methods. 

    [:octicons-arrow-right-24: Reference](../jupiter/interaction.md)

-   :material-list-status:{ .lg .middle } __API Parameters__

    ---

    `cyhole.jupiter.param` - Ensure to use the correct parameters during the API calls.

    [:octicons-arrow-right-24: Reference](../jupiter/param.md)

-   :material-graph:{ .lg .middle } __Response Schema__

    ---

    `cyhole.jupiter.schema` - Extract only what is necessary by exploiting reponse mapping thanks to `pydantic` schemes.

    [:octicons-arrow-right-24: Reference](../jupiter/schema.md)

-   :octicons-stop-24:{ .lg .middle } __Exceptions__

    ---

    `cyhole.jupiter.exception` - Make sure you intercept all exceptions correctly.

    [:octicons-arrow-right-24: Reference](../jupiter/exception.md)

</div>

## Endpoints

| Endpoint  | Type      | Method    | `cyhole` Release  | Deprecated    |
| ---       | ---       | ---       | ---               | ---           |
| Price | `GET` | [`get_price`](../jupiter/interaction.md#cyhole.jupiter.Jupiter._get_price) | `0.1.0` | - |
| Quote | `GET` | `get_quote` | `0.1.0` | `0.3.0` |
| Quote Tokens | `GET` | `get_quote_tokens` | `0.1.0` | `0.2.5` |
| Quote Program ID to Label | `GET` | `get_quote_program_id_label` | `0.1.0` | `0.3.0` |
| Swap | `POST` | `post_swap` | `0.1.0` | `0.3.0` |
| Swap - Order | `GET` | [`get_swap_order`](../jupiter/interaction.md#cyhole.jupiter.Jupiter._get_swap_order) | `0.3.0` | - |
| Swap - Execute | `POST` | [`post_swap_execute`](../jupiter/interaction.md#cyhole.jupiter.Jupiter._post_swap_execute) | `0.3.0` | - |
| Swap - Build | `GET` | [`get_swap_build`](../jupiter/interaction.md#cyhole.jupiter.Jupiter._get_swap_build) | `0.3.0` | - |
| Swap - Submit | `POST` | [`post_swap_submit`](../jupiter/interaction.md#cyhole.jupiter.Jupiter._post_swap_submit) | `0.3.0` | - |
| Token Search | `GET` | [`get_token_search`](../jupiter/interaction.md#cyhole.jupiter.Jupiter._get_token_search) | `0.2.5` | - |
| Token Tag | `GET` | [`get_token_tag`](../jupiter/interaction.md#cyhole.jupiter.Jupiter._get_token_tag) | `0.2.5` | - |
| Token Category | `GET` | [`get_token_category`](../jupiter/interaction.md#cyhole.jupiter.Jupiter._get_token_category) | `0.2.5` | - |
| Token Recent | `GET` | [`get_token_recent`](../jupiter/interaction.md#cyhole.jupiter.Jupiter._get_token_recent) | `0.2.5` | - |
| Token Verify - Check Eligibility | `GET` | [`get_token_verify_check_eligibility`](../jupiter/interaction.md#cyhole.jupiter.Jupiter._get_token_verify_check_eligibility) | `0.3.0` | - |
| Token Verify - Craft Transaction | `GET` | [`get_token_verify_craft_txn`](../jupiter/interaction.md#cyhole.jupiter.Jupiter._get_token_verify_craft_txn) | `0.3.0` | - |
| Token Verify - Execute | `POST` | [`post_token_verify_execute`](../jupiter/interaction.md#cyhole.jupiter.Jupiter._post_token_verify_execute) | `0.3.0` | - |
| Token List | `GET` | `get_token_list` | `0.1.0` | `0.2.5` |
| Limit Order - Create | `POST` | `post_limit_order_create` | `0.1.0` | `0.3.0` |
| Limit Order - Cancel | `POST` | `post_limit_order_cancel` | `0.1.0` | `0.3.0` |
| Limit Order - Open | `GET` | `get_limit_order_open` | `0.1.0` | `0.3.0` |
| Limit Order - History | `GET` | `get_limit_order_history` | `0.1.0` | `0.3.0` |
| Limit Order - Trade History | `GET` | `get_limit_order_trade_history` | `0.1.0` | `0.3.0` |
| Ultra - Order | `GET` | `get_ultra_order` | `0.3.0` | `0.3.0` |
| Ultra - Execute | `POST` | `post_ultra_execute_order` | `0.3.0` | `0.3.0` |
| Recurring - Create Order | `POST` | [`post_recurring_create_order`](../jupiter/interaction.md#cyhole.jupiter.Jupiter._post_recurring_create_order) | `0.3.0` | - |
| Recurring - Orders | `GET` | [`get_recurring_orders`](../jupiter/interaction.md#cyhole.jupiter.Jupiter._get_recurring_orders) | `0.3.0` | - |
| Recurring - Withdraw Price | `POST` | `post_recurring_withdraw_price` | `0.3.0` | `0.3.0` |
| Recurring - Deposit Price | `POST` | `post_recurring_deposit_price` | `0.3.0` | `0.3.0` |
| Recurring - Cancel Order | `POST` | [`post_recurring_cancel_order`](../jupiter/interaction.md#cyhole.jupiter.Jupiter._post_recurring_cancel_order) | `0.3.0` | - |
| Recurring - Execute | `POST` | [`post_recurring_execute`](../jupiter/interaction.md#cyhole.jupiter.Jupiter._post_recurring_execute) | `0.3.0` | - |
| Ultra - Holdings | `GET` | `get_ultra_holdings` | `0.3.0` | `0.3.0` |
| Ultra - Shield | `GET` | `get_ultra_shield` | `0.3.0` | `0.3.0` |
