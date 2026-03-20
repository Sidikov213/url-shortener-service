from __future__ import annotations

import re

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.links import LinkStatsResponse, ShortenRequest, ShortenResponse
from app.services.url_shortener import (
    LinkNotFoundError,
    create_short_link,
    get_link_stats,
    increment_clicks_and_get_url,
    normalize_original_url,
)

router = APIRouter()


SHORT_ID_PATTERN = r"^[A-Za-z0-9]{6,8}$"


def _validate_short_id_or_404(short_id: str) -> None:
    if re.fullmatch(SHORT_ID_PATTERN, short_id) is None:
        raise HTTPException(status_code=404, detail="Short link not found")


@router.post("/shorten", response_model=ShortenResponse, status_code=201)
def shorten(req: ShortenRequest, db: Session = Depends(get_db)) -> ShortenResponse:
    original_url = normalize_original_url(str(req.url))
    short_id = create_short_link(db, original_url)
    return ShortenResponse(short_id=short_id)

@router.get("/stats/{short_id}", response_model=LinkStatsResponse)
def link_stats(
    short_id: str,
    db: Session = Depends(get_db),
) -> LinkStatsResponse:
    _validate_short_id_or_404(short_id)
    try:
        stats = get_link_stats(db, short_id)
    except LinkNotFoundError:
        raise HTTPException(status_code=404, detail="Short link not found")

    return LinkStatsResponse(
        original_url=stats.original_url,
        click_count=stats.click_count,
        created_at=stats.created_at,
    )


@router.get("/{short_id}")
def redirect_short(
    short_id: str,
    db: Session = Depends(get_db),
) -> RedirectResponse:
    _validate_short_id_or_404(short_id)
    try:
        original_url, _, _ = increment_clicks_and_get_url(db, short_id)
    except LinkNotFoundError:
        raise HTTPException(status_code=404, detail="Short link not found")

    # 302 redirect as requested.
    return RedirectResponse(url=original_url, status_code=302)

