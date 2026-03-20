from __future__ import annotations

import logging
import secrets
import string
from dataclasses import dataclass
from datetime import datetime
from urllib.parse import urlsplit, urlunsplit

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.link import Link

logger = logging.getLogger(__name__)

ALPHANUM = string.ascii_letters + string.digits


class LinkNotFoundError(Exception):
    pass


@dataclass(frozen=True)
class LinkStats:
    original_url: str
    click_count: int
    created_at: datetime


def generate_short_id(min_len: int = 6, max_len: int = 8) -> str:
    if min_len > max_len:
        raise ValueError("min_len must be <= max_len")
    length = secrets.randbelow(max_len - min_len + 1) + min_len
    return "".join(secrets.choice(ALPHANUM) for _ in range(length))


def normalize_original_url(url: str) -> str:
    """
    Normalize URL for storage so trivial differences (like a trailing slash on
    the root path) don't affect what the client gets back.
    """
    parts = urlsplit(url)
    if parts.path in ("", "/") and not parts.query and not parts.fragment:
        # Keep scheme + host only (no trailing slash).
        return urlunsplit((parts.scheme, parts.netloc, "", "", ""))
    return url


def create_short_link(db: Session, original_url: str, *, max_retries: int = 8) -> str:
    """
    Creates a link with a unique short_id.

    Retries on collisions (handled by the DB unique constraint).
    """
    for attempt in range(1, max_retries + 1):
        short_id = generate_short_id()
        try:
            db.add(Link(original_url=original_url, short_id=short_id))
            db.commit()
            return short_id
        except IntegrityError:
            db.rollback()
            logger.warning("short_id collision on attempt %s/%s", attempt, max_retries)
    raise RuntimeError("Failed to generate a unique short_id; please retry")


def increment_clicks_and_get_url(db: Session, short_id: str) -> tuple[str, int, datetime]:
    # Portable: works on SQLite (unit tests) and Postgres (production).
    link = db.execute(select(Link).where(Link.short_id == short_id)).scalar_one_or_none()
    if link is None:
        raise LinkNotFoundError()

    link.clicks += 1
    db.commit()
    db.refresh(link)
    return link.original_url, int(link.clicks), link.created_at


def get_link_stats(db: Session, short_id: str) -> LinkStats:
    link = db.execute(select(Link).where(Link.short_id == short_id)).scalar_one_or_none()
    if link is None:
        raise LinkNotFoundError()

    return LinkStats(
        original_url=str(link.original_url),
        click_count=int(link.clicks),
        created_at=link.created_at,
    )

