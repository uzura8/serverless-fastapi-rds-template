import os
from contextlib import asynccontextmanager
from app.api import router
from app.core.auth.firebase import init_firebase
from app.core.config import settings
from app.log import init_log
from app.middlewares import init_middlewares
from app.db.session import create_database_if_not_exist
from app.http_exception_handlers import register_http_exception_handlers
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi_pagination import add_pagination
from fastapi import FastAPI
from mangum import Mangum


@asynccontextmanager
async def lifespan(app_: FastAPI):
    init_firebase()
    await create_database_if_not_exist()
    yield

api_label = os.environ.get('API_LABEL', '')
stage = os.environ.get('STAGE', 'prd')
app_title = f"{api_label} ({stage})" if stage == 'dev' else f"{api_label}"

app = FastAPI(
    title=app_title,
    lifespan=lifespan
)

cors_str = (os.environ.get("CORS_ACCEPT_ORIGINS") or "").strip()
if cors_str:
    allow_origins = [s.strip() for s in cors_str.split(",") if s.strip()]
    allow_credentials = True
else:
    allow_origins = ["*"]
    allow_credentials = False

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=allow_credentials,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    # expose_headers=["X-Total-Count"], #  Set this if you want to expose custom headers
    max_age=settings.CORS_PREFLIGHT_MAX_AGE,  # seconds to cache preflight response
)


register_http_exception_handlers(app)
add_pagination(app)
init_log()
init_middlewares(app)
app.include_router(router, prefix=settings.API_V1_STR)
handler = Mangum(app)
