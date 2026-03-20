from __future__ import annotations

import logging
import time

from fastapi import FastAPI, Request

from app.api.links import router as links_router
from app.api.ui import router as ui_router
from app.db.settings import LOG_LEVEL


logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

logger = logging.getLogger("app")

app = FastAPI(title="URL Shortener", version="1.0.0")

app.include_router(ui_router)
app.include_router(links_router)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = None
    try:
        response = await call_next(request)
        return response
    finally:
        duration_ms = (time.perf_counter() - start) * 1000
        status_code = getattr(response, "status_code", None)
        logger.info("%s %s -> %s (%.2fms)", request.method, request.url.path, status_code, duration_ms)

