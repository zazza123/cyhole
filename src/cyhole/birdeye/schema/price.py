from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from ._base import UnknownTokenResponse

# classes used on GET "Price" endpoint
class GetPriceData(BaseModel):
    value: float
    liquidity: float | None = None
    update_human_time: datetime = Field(alias = "updateHumanTime")
    update_unix_time: int = Field(alias = "updateUnixTime")

    @field_validator("update_human_time")
    def parse_update_human_time(cls, update_human_time_raw: str | datetime) -> datetime:
        if isinstance(update_human_time_raw, str):
            return datetime.strptime(update_human_time_raw, "%Y-%m-%dT%H:%M:%S")
        return update_human_time_raw

class GetPriceResponse(UnknownTokenResponse):
    """
        Model used to represent the **Price** endpoint from birdeye API.

        Attributes:
            data: price of the token; `None` when Birdeye does not know the token.
            success: `True` when the API call completed without errors.
    """
    data: GetPriceData | None
    success: bool

# classes used on GET "Price - Multiple" endpoint
class GetPriceMultipleData(GetPriceData):
    price_change_24h: float = Field(alias = "priceChange24h")

class GetPriceMultipleResponse(BaseModel):
    """
        Model used to represent the **Price - Multiple** endpoint from birdeye API.

        Attributes:
            data: dictionary keyed by token contract address; each value is the price of that token,
                or `None` when Birdeye does not know it.
            success: `True` when the API call completed without errors.
    """
    data: dict[str, GetPriceMultipleData | None]
    success: bool

# classes used on GET "Price - Historical" endpoint
class GetPriceHistoricalMeasure(BaseModel):
    unix_time: int = Field(alias = "unixTime")
    value: float

class GetPriceHistoricalData(BaseModel):
    items: list[GetPriceHistoricalMeasure]

class GetPriceHistoricalResponse(BaseModel):
    """
        Model used to represent the **Price - Historical** endpoint from birdeye API.
    """
    data: GetPriceHistoricalData
    success: bool

# classes used on GET "Price Volume - Single Token" endpoint
class GetPriceVolumeSingleData(BaseModel):
    """
        Price and traded volume of a token over the time frame of the request.

        Attributes:
            price: latest known price of the token in USD.
            update_unix_time: unix-second timestamp of the last update (alias `updateUnixTime`).
            update_human_time: timestamp matching `update_unix_time` (alias `updateHumanTime`).
            volume_usd: volume traded in the time frame, in USD (alias `volumeUSD`); `None` when the
                token had no trades in it.
            volume_change_percent: percent change of the volume from the time frame before (alias
                `volumeChangePercent`); `None` when there is nothing to compare with.
            price_change_percent: percent change of the price in the time frame (alias
                `priceChangePercent`); `None` when the token had no trades in it.
    """
    price: float
    update_unix_time: int = Field(alias = "updateUnixTime")
    update_human_time: datetime = Field(alias = "updateHumanTime")
    volume_usd: float | None = Field(alias = "volumeUSD", default = None)
    volume_change_percent: float | None = Field(alias = "volumeChangePercent", default = None)
    price_change_percent: float | None = Field(alias = "priceChangePercent", default = None)

    @field_validator("update_human_time")
    def parse_update_human_time(cls, update_human_time_raw: str | datetime) -> datetime:
        if isinstance(update_human_time_raw, str):
            return datetime.strptime(update_human_time_raw, "%Y-%m-%dT%H:%M:%S")
        return update_human_time_raw

class GetPriceVolumeSingleResponse(UnknownTokenResponse):
    """
        Model used to represent the **Price Volume - Single Token** endpoint from birdeye API.

        Attributes:
            data: price and volume of the token; `None` when Birdeye does not know the token.
            success: `True` when the API call completed without errors.
    """
    data: GetPriceVolumeSingleData | None
    success: bool

# classes used on POST "Price Volume - Multiple Token" endpoint
class PostPriceVolumeMultiData(GetPriceVolumeSingleData):
    """
        Price and traded volume of one of the tokens requested, with the same fields as the
        endpoint for a single token.
    """

class PostPriceVolumeMultiResponse(BaseModel):
    """
        Model used to represent the **Price Volume - Multiple Token** endpoint from birdeye API.

        Attributes:
            data: dictionary keyed by token contract address; each value is the price and volume of
                that token, or `None` when Birdeye does not know it.
            success: `True` when the API call completed without errors.
    """
    data: dict[str, PostPriceVolumeMultiData | None]

