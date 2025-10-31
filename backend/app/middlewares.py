import logging
from fastapi import Request, Response
from app.utils.datetime import utcnow

logger = logging.getLogger(__name__)


def init_middlewares(app) -> None:
    @app.middleware("http")
    async def log_middleware(request, call_next):
        st = utcnow()
        response = await call_next(request)
        et = utcnow()
        logger.info("processing time: %f", (et - st).total_seconds())
        return response

    @app.middleware("http")
    async def add_security_headers(request: Request, call_next):
        response: Response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Content-Security-Policy"] = "frame-ancestors 'none';"
        return response
