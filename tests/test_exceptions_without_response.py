"""An HTTP error that carries no answer still becomes the interaction's exception."""

import pytest
from requests import HTTPError

from cyhole.jupiter import Jupiter
from cyhole.jupiter.exception import JupiterException
from cyhole.solscan import SolscanV1, SolscanV2
from cyhole.solscan.v1.exception import SolscanException as SolscanV1Exception
from cyhole.solscan.v2.exception import SolscanException as SolscanV2Exception


@pytest.mark.parametrize(
    ("interaction", "expected"),
    [
        pytest.param(Jupiter(), JupiterException, id = "jupiter"),
        pytest.param(SolscanV1(api_key = "test"), SolscanV1Exception, id = "solscan-v1"),
        pytest.param(SolscanV2(api_key = "test"), SolscanV2Exception, id = "solscan-v2"),
    ],
)
def test_an_http_error_without_a_response_keeps_its_message(interaction, expected):
    exception = interaction._raise(HTTPError("connection lost"))
    assert isinstance(exception, expected)
    assert "connection lost" in str(exception)
