# Interactions

An `Interaction` is the most important element of the `cyhole` library: it performs all the requests to an external API.
Every external API implemented in `cyhole` has its own dedicated class, which inherits from [`cyhole.core.interaction.Interaction`](../development/core/interaction.md#cyhole.core.interaction.Interaction).

The structure of a standard `Interaction` is described by the diagram below:

```mermaid
flowchart TB
    subgraph interaction["Interaction"]
        client["client"]
        private["_get_...(sync)<br/>_post_...(sync)"]
        async_client["async_client"]
    end
    subgraph api_client["APIClient"]
        public["get_...()<br/>post_...()"]
    end
    subgraph async_api_client["AsyncAPIClient"]
        async_public["async get_...()<br/>async post_...()"]
    end
    client --> api_client
    async_client --> async_api_client
    private -. "sync = True" .-> api_client
    private -. "sync = False" .-> async_api_client
```

The solid arrows are the two attributes that hold the clients. The dashed arrows connect each private method to the public ones with the same name, which run it in the mode of their client.

Inside an `Interaction` there are two attributes identifying the clients responsible for the API calls:

- `client`: object used for **synchronous** logic calls. This attribute is an object created by a class that inherits from [`cyhole.core.client.APIClient`](../development/core/client.md#cyhole.core.client.APIClient).
- `async_client`: object used for **asynchronous** logic calls. This attribute is an object created by a class that inherits from [`cyhole.core.client.AsyncAPIClient`](../development/core/client.md#cyhole.core.client.AsyncAPIClient).

The `Interaction` class also has a set of **private** methods, one for each implemented endpoint. All these methods are then available in `client` and `async_client`, without the leading underscore.

The idea behind this architecture is to minimise the code repetition: every endpoint is identified by a **private** method of the `Interaction` class, which has all the logic required to handle the call. The method can be executed in `sync` or `async` mode, so each client only has to call it in its own mode.

## Example

Consider the [`Jupiter`](jupiter/interaction.md#cyhole.jupiter.Jupiter) interaction and its GET endpoint **Price**.

The main class inherits from [`Interaction`](../development/core/interaction.md#cyhole.core.interaction.Interaction) class and it has:

- `client`: object created by [`JupiterClient`](jupiter/client.md#cyhole.jupiter.client.JupiterClient) class that inherits from [`APIClient`](../development/core/client.md#cyhole.core.client.APIClient).
- `async_client`: object created by [`JupiterAsyncClient`](jupiter/client.md#cyhole.jupiter.client.JupiterAsyncClient) class that inherits from [`AsyncAPIClient`](../development/core/client.md#cyhole.core.client.AsyncAPIClient).

The GET "Price" endpoint is available as:

- [`Jupiter._get_price`](jupiter/interaction.md#cyhole.jupiter.Jupiter._get_price): **private** version of the endpoint with all the logic.
- [`JupiterClient.get_price`](jupiter/client.md#cyhole.jupiter.client.JupiterClient.get_price): **synchronous** logic call.
- [`JupiterAsyncClient.get_price`](jupiter/client.md#cyhole.jupiter.client.JupiterAsyncClient.get_price): **asynchronous** logic call.

This is the path of a call to `client.get_price`, from your code to the typed response:

```mermaid
sequenceDiagram
    participant you as Your code
    participant client as JupiterClient
    participant jupiter as Jupiter
    participant api as Jupiter API
    you->>client: get_price(address)
    client->>jupiter: _get_price(sync = True, address)
    Note over jupiter: prepares the URL<br/>and the parameters
    jupiter->>client: api("GET", url, params)
    client->>api: HTTP request
    api-->>client: JSON
    client-->>jupiter: response
    Note over jupiter: checks the JSON against<br/>GetPriceResponse
    jupiter-->>client: GetPriceResponse
    client-->>you: GetPriceResponse
```

With `async_client` the path is the same: `JupiterAsyncClient` takes the place of `JupiterClient` and calls `_get_price` with `sync = False`, so your code waits for the response with `await`.

## When a Request Fails

What you can catch depends on how far the request went:

```mermaid
flowchart TB
    answered(["Did the API answer?"])
    answered -- "no" --> connection["requests.RequestException<br/>aiohttp.ClientError (async)"]
    answered -- "yes" --> status(["Is the HTTP status<br/>a success?"])
    status -- "yes" --> body(["Is the content<br/>the expected one?"])
    status -- "no" --> http["It depends on the API:<br/>see the table"]
    body -- "no" --> validation["pydantic.ValidationError"]
    body -- "yes" --> response["Typed response"]
```

Every exception defined by `cyhole` inherits from [`CyholeException`](../development/core/exception.md#cyhole.core.exception.CyholeException). For an HTTP error, what you catch depends on the API and on the status:

| API | Status 401 | Status 429 | Other HTTP errors |
| --- | --- | --- | --- |
| Birdeye | `BirdeyeAuthorisationError` | `requests.HTTPError` | `requests.HTTPError` |
| DexScreener, Helius, Rugcheck | `AuthorizationAPIKeyError` | `requests.HTTPError` | `requests.HTTPError` |
| Gecko | `AuthorizationAPIKeyError` | `GeckoRateLimitError` | `requests.HTTPError` |
| Jupiter, swap and recurring orders | `AuthorizationAPIKeyError` | `JupiterRateLimitError` | `JupiterException` |
| Jupiter, price and token search | `AuthorizationAPIKeyError` | `requests.HTTPError` | `requests.HTTPError` |
| Solscan | `AuthorizationAPIKeyError` | `SolscanException` | `SolscanException` |

`GeckoRateLimitError` and `JupiterRateLimitError` are both a [`CyholeRateLimitError`](../development/core/exception.md#cyhole.core.exception.CyholeRateLimitError). Helius also reports some errors inside a successful answer: they raise [`HeliusRPCError`](helius/exception.md#cyhole.helius.exception.HeliusRPCError).
