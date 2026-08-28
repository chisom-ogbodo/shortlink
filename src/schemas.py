from typing import Any
import datetime
from pydantic import BaseModel, EmailStr, ConfigDict, HttpUrl

class UrlBase(BaseModel):
    original_url: str
    expires_at: datetime.datetime | None = None


class UrlCreate(UrlBase):
    id: int
    short_code: str
    clicks: int
    created_at: datetime.datetime
    updated_at: datetime.datetime


class UrlResponse(BaseModel):
    short_code: str | None
    short_url: str
    clicks: int
    created_at: datetime.datetime
    expires_at: datetime.datetime | None = None


class UrlClicks(BaseModel):
    short_code: str
    total_clicks: int
    referers: dict[str, Any]
    operating_systems: dict[str, Any]
    browsers: dict[str, Any]
    # ip_address: str
    unique_visitors: int | None

