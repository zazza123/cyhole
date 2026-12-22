from requests import HTTPError

from ..core.exception import CyholeException, CyholeRateLimitError

class JupiterException(CyholeException):
    """General Exception for Jupiter API."""

    status_code: int | None = None
    """HTTP status of the answer that raised it, when it came from one."""

class JupiterResponseError(JupiterException, HTTPError):
    """
        Jupiter answered with an HTTP error.

        It is also a `requests.HTTPError` carrying the answer, so code that catches the
        HTTP error keeps working. The more specific errors below inherit from it.

        Attributes:
            status_code: HTTP status of the answer; `None` when the error came without one.
    """

    def __init__(self, description: str, error: HTTPError | None = None) -> None:
        """
            Parameters:
                description: the message of the error.
                error: the HTTP error it comes from, whose request and response it keeps.
        """
        response = error.response if error is not None else None
        request = error.request if error is not None else None
        # the two bases take different arguments: set each one up explicitly
        HTTPError.__init__(self, description, request = request, response = response)
        self.description = description
        self.status_code = response.status_code if response is not None else None

class JupiterRateLimitError(JupiterResponseError, CyholeRateLimitError):
    """Jupiter answered 429: the account's rate limit was hit. Jupiter gives no wait, so `retry_after` is `None`."""
    pass

class JupiterApiTierError(JupiterException):
    pass

class JupiterNoRouteFoundError(JupiterResponseError):
    pass

class JupiterInvalidRequest(JupiterResponseError):
    pass

class JupiterComputeAmountThresholdError(JupiterResponseError):
    pass
