from __future__ import annotations

import re
import abc
import requests
from typing import Any, Coroutine, Self, TYPE_CHECKING

import aiohttp
import requests.structures

from ..core.param import RequestType
from ..core.exception import (
    RequestTypeNotSupported, 
    AuthorizationAPIKeyError, 
    AsyncClientAPISessionNotAvailable
)

if TYPE_CHECKING:
    from ..core.interaction import Interaction

# query parameters that carry a credential; their values never leave the client
_SECRET_PARAM = re.compile(r"(?i)\b(api-key|api_key|apikey|x-api-key|key|token|access_token)=([^&\s'\"]+)")

def redact(text: str) -> str:
    """
        Mask the values of credential query parameters (`api-key`, `apikey`,
        `token`, ...) found in `text`, so that URLs and error messages can be
        logged without exposing API keys.

        Parameters:
            text: any text, typically a URL or an exception message.

        Return:
            the same text with every credential value replaced by `***`.
    """
    return _SECRET_PARAM.sub(r"\1=***", text)

def _raise_for_status(response: requests.Response) -> None:
    """
        Raise `requests.HTTPError` for an error status, as `raise_for_status` does,
        after masking the credentials in the URLs the error carries.
    """
    if response.status_code >= 400:
        if response.url:
            response.url = redact(response.url)
        if response.request is not None and response.request.url:
            response.request.url = redact(response.request.url)
    response.raise_for_status()

class APIClientInterface(metaclass = abc.ABCMeta):
    """
        The following abstract class defines a general Client API. 
        A client is used in order to connect and interact with an external API.

        The key method of an API client is the `api` function that is used 
        to execute the actual requests.
    """
    @classmethod
    def __subclasshook__(cls, subclass):
        return (
                hasattr(subclass, 'api') and callable(subclass.api)
            or NotImplemented
        )

    @abc.abstractmethod
    def api(self, type: str, url: str, *args: tuple, **kwargs: dict[str, Any]) -> requests.Response  | Coroutine[None, None, requests.Response]:
        """
            Function in charge to execute a request to an API endpoint.

            Parameters:
                type: request's type ([`RequestType`][cyhole.core.param.RequestType]).
                url: API endpoint.
                args: additional input parameters to provided.
                kwargs: additional input parameters to provided.

            Returns:
                The response object structured as `request` library. Observe that the return type could be a `Coroutine` in case of implementation  of an `async` client.

            Raises:
                RequestTypeNotSupported: if the request type is not a valid value of [`RequestType`][cyhole.core.param.RequestType].
                AuthorizationAPIKeyError: if the response return a 401 code.
        """
        raise NotImplementedError

class APIClient(APIClientInterface):
    """
        This client is designed to manage all the REST calls to an external API by using `requests` module.

        !!! info
            As a conseguence of using `requests` module, this client can be used to perform 
            the API requests in **synchronous** logic and achieve the parallelism by using threads.

        Use this class as middlelayer to manage all the requests to an external API. 
        By default, all new `Interaction` should have the synchronous client that inherits from this class.

        During the creation of the object is possible to specify some global configurations.

        Parameters:
            headers: headers used globally in all API requests.
    """
    def __init__(self, interaction: Interaction, headers: Any | None = None) -> None:
        self._interaction = interaction
        self.headers = headers
        return

    def api(self, type: str, url: str, *args: tuple, **kwargs: dict[str, Any]) -> requests.Response:

        # check for headers
        if self.headers:
            kwargs["headers"] = self.headers

        # execute request
        match type:
            case RequestType.GET.value:
                request = requests.get
            case RequestType.POST.value:
                request = requests.post
            case _:
                raise RequestTypeNotSupported(f"Request '{type}' not supported.")

        # a connection error quotes the URL: raise it again without the credentials
        # and without chaining the original, which would print them anyway
        try:
            response = request(url, *args, **kwargs)
        except requests.RequestException as error:
            raise error.__class__(redact(str(error))) from None

        # check response
        match response.status_code:
            case 401:
                raise AuthorizationAPIKeyError("Check API Key")
            case _:
                _raise_for_status(response)
                return response

class AsyncAPIClient(APIClientInterface):
    """
        This client is designed to manage all the REST calls to an external API by using `aiohttp` module.

        !!! info
            As a conseguence of using `aiohttp` module, this client can be used to perform 
            the API requests in **asynchronous** logic of `async` paradigm.

        Use this class as middlelayer to manage all the requests to an external API. 
        By default, all new `Interaction` should have the asynchronous client that inherits from this class.

        During the creation of the object is possible to specify some global configurations.

        Parameters:
            headers: headers used globally in all API requests.
    """
    def __init__(self, interaction: Interaction, headers: Any | None = None) -> None:
        self._session: aiohttp.ClientSession | None = None
        self._interaction = interaction
        self.headers = headers
        return

    async def __aenter__(self) -> Self:
        """Open a new session."""
        self.connect()
        return self

    async def __aexit__(self, exc_type, exc_value, exc_traceback) -> None:
        """Exits from the session."""
        await self.close()
        return

    def is_connected(self) -> bool:
        """Check if the session is available."""
        if self._session is None:
            return False
        return not self._session.closed

    def connect(self) -> None:
        """Init a new session."""
        if self._session is None:
            self._session = aiohttp.ClientSession()
        return

    async def close(self) -> None:
        """Close current available session."""

        if self._session is None:
            raise AsyncClientAPISessionNotAvailable("No session currently available.")

        # close and reset
        await self._session.close()
        self._session = None
        return

    async def api(self, type: str, url: str, *args: tuple, **kwargs: dict[str, Any]) -> requests.Response:

        # check session availability
        if self._session is None:
            raise AsyncClientAPISessionNotAvailable("No session currently available.")

        # check for headers
        if self.headers:
            kwargs["headers"] = self.headers

        # clean params
        if "params" in kwargs:
            kwargs["params"] = self._clean_params(kwargs["params"].copy())

        # execute request
        match type:
            case RequestType.GET.value:
                async with self._session.get(url, *args, **kwargs) as resp:
                    response = await self._to_requests_response(resp)
            case RequestType.POST.value:
                async with self._session.post(url, *args, **kwargs) as resp:
                    response = await self._to_requests_response(resp)
            case _:
                raise RequestTypeNotSupported(f"Request '{type}' not supported.")

        # check response
        match response.status_code:
            case 401:
                raise AuthorizationAPIKeyError("Check API Key")
            case _:
                _raise_for_status(response)
                return response

    async def _to_requests_response(self, response: aiohttp.ClientResponse) -> requests.Response:
        """
            This internal function is used to convert a response obtained 
            from `aiohttp` to the one from `requests` library.

            Parameters:
                response: response from `aiohttp`.

            Return:
                response from `requests`.
        """
        _response = requests.Response()
        _response.url = str(response.url)
        _response.headers = requests.structures.CaseInsensitiveDict(response.headers)
        _response.status_code = response.status
        _response.reason = response.reason if response.reason else "Not Found"
        # read first: without a charset aiohttp guesses the encoding from the body
        _response._content = await response.read()
        _response.encoding = response.get_encoding()

        return _response

    def _clean_params(self, params: dict[str, Any]) -> dict[str, Any]:
        """
            Normalise the query-params dict for `aiohttp`.

            Two transformations are applied:

            1. Drop entries whose value is `None` — `aiohttp` would otherwise
               raise `TypeError: ... should be str, int or float, got None`.
            2. Coerce `bool` values to the lowercase strings `"true"` / `"false"`.
               `aiohttp`'s URL builder rejects raw `bool` values
               (`Invalid variable type: value should be str, int or float, got True
               of type <class 'bool'>`), and REST servers conventionally accept
               the lowercase string form.

            Parameters:
                params: original params.

            Return:
                new params with `None`s removed and `bool`s coerced.
        """
        cleaned: dict[str, Any] = {}
        for key, value in params.items():
            if value is None:
                continue
            if isinstance(value, bool):
                cleaned[key] = "true" if value else "false"
                continue
            cleaned[key] = value
        return cleaned