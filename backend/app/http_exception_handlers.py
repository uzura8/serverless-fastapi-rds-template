from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from app.core.errors import AppError
from app.db.error_translate import translate_sa_error


def register_http_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error_handler(_: Request, exc: AppError):
        body = {"message": exc.message}
        if getattr(exc, "details", None):
            body["details"] = exc.details
        return JSONResponse(status_code=exc.status_code, content=body)

    @app.exception_handler(SQLAlchemyError)
    async def sa_error_handler(_: Request, exc: SQLAlchemyError):
        mapped = translate_sa_error(exc)
        if mapped:
            # 同一フォーマットに統一：AppError ハンドラへ委譲
            raise mapped

        # マッピング不能 → 500（詳細は出さない方が無難。必要ならログで）
        return JSONResponse(status_code=500, content={"message": "Database error"})
