import os
from contextlib import asynccontextmanager
from app.api import router
from app.core.config import settings
from app.exceptions import init_exception_handler
from app.log import init_log
from app.middlewares import init_middlewares
from app.db.session import create_database_if_not_exist
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum


from fastapi_pagination import add_pagination


@asynccontextmanager
async def lifespan(app_: FastAPI):
    await create_database_if_not_exist()
    yield

api_label = os.environ.get('API_LABEL', '')
stage = os.environ.get('STAGE', 'prd')
app_title = f"{api_label} ({stage})" if stage == 'dev' else f"{api_label}"

app = FastAPI(
    title=app_title,
    lifespan=lifespan
)

cors_str = os.environ.get('CORS_ACCEPT_ORIGINS', '')
CORS_ACCEPT_ORIGINS = cors_str.split(',') if cors_str else []

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ACCEPT_ORIGINS,
    allow_credentials=True,  # Accepts header for Cookie / Authorization
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    # expose_headers=["X-Total-Count"], #  Set this if you want to expose custom headers
    max_age=settings.CORS_PREFLIGHT_MAX_AGE,  # seconds to cache preflight response
)


add_pagination(app)
init_log()
init_exception_handler(app)
init_middlewares(app)
app.include_router(router, prefix=settings.API_V1_STR)
handler = Mangum(app)
