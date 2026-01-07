from fastapi import APIRouter
# from fastapi.security import APIKeyHeader
# from .health.views import router as health_router
from .plannings.views import router as plannings_router
from .catalogs.views import router as catalogs_router
from .catalog_items.views import router as catalog_items_router
from .items.views import router as items_router
from .tags.views import router as tags_router

# async def get_api_key(
#     api_key_header: str = Security(APIKeyHeader(
#         name='APP-API-KEY', auto_error=True)),
# ) -> str:
#     if api_key_header != 'DUMMY-KEY':
#         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)
#     return api_key_header
# router = APIRouter(dependencies=[Depends(get_api_key)])

router = APIRouter()

# router.include_router(health_router)
router.include_router(plannings_router)
router.include_router(catalogs_router)
router.include_router(catalog_items_router)
router.include_router(items_router)
router.include_router(tags_router)
