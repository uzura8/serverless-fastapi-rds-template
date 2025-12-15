import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from app.core.errors import AppError
from app.db.error_translate import translate_sa_error

logger = logging.getLogger(__name__)


def register_http_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error_handler(_: Request, exc: AppError):
        if 500 <= exc.status_code:
            logger.error("AppError: %s", exc, exc_info=True)
        else:
            logger.warning("AppError: %s", exc)

        body = {"message": exc.message}
        if getattr(exc, "details", None):
            body["details"] = exc.details
        return JSONResponse(status_code=exc.status_code, content=body)

    @app.exception_handler(SQLAlchemyError)
    async def sa_error_handler(_: Request, exc: SQLAlchemyError):
        mapped = translate_sa_error(exc)
        if mapped:
            # 同一フォーマットに統一：AppError ハンドラへ委譲
            # logger.warning("SQLAlchemyError mapped: %s", exc, exc_info=True)
            raise mapped

        # マッピング不能 → 500（詳細は出さない方が無難。必要ならログで）
        logger.error("Unmapped SQLAlchemyError", exc_info=exc)
        return JSONResponse(status_code=500, content={"message": "Database error"})
