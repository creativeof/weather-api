from pydantic import BaseModel, Field

from app.schemas.error import ErrorResponse
from app.schemas.weather import WeatherResponse


class ComparisonRequest(BaseModel):
    cities: list[str] = Field(..., min_length=1, max_length=10)
    lang: str = Field(default="ja", pattern="^[a-z]{2}$")


class ComparisonResponse(BaseModel):
    cities: list[WeatherResponse]
    errors: list[ErrorResponse]
