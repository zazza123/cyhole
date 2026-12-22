from typing import Any

from pydantic import BaseModel, field_validator


class UnknownTokenResponse(BaseModel):
    """
        Response of an endpoint that reads one token and that has no `data` when Birdeye does not
        know the token. Birdeye says it with `null` or with an empty object: both become `None`.
    """

    @field_validator("data", mode = "before", check_fields = False)
    @classmethod
    def empty_data_is_none(cls, data: Any) -> Any:
        return data or None
