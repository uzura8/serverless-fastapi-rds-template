# app/api/health/views.py
import os
from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
async def health():
    return {
        "ok": True,
        "stage": os.getenv("STAGE"),
        "disable_db": os.getenv("DISABLE_DB"),
    }
