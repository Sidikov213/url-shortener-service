from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, HttpUrl


class ShortenRequest(BaseModel):
    url: HttpUrl


class ShortenResponse(BaseModel):
    short_id: str


class LinkStatsResponse(BaseModel):
    original_url: str
    click_count: int
    created_at: datetime

