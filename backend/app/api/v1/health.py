from fastapi import APIRouter

from app.core.config import settings
from app.core.database import check_db_connection
from app.services.llm_service import deepseek_service

router = APIRouter(tags=["系统健康检查"])


@router.get("/health")
def health_check():
    db_ok, db_detail = check_db_connection()
    return {
        "code": 200,
        "message": "success",
        "data": {
            "app_name": settings.APP_NAME,
            "env": settings.APP_ENV,
            "database": {
                "connected": db_ok,
                "detail": db_detail,
            },
            "deepseek": {
                "configured": deepseek_service.is_configured,
                "model": settings.DEEPSEEK_MODEL,
            },
        },
    }
