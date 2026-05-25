from fastapi import APIRouter
from configs import BaseConfig
from datetime import datetime

router = APIRouter(tags=["Health"])


@router.get("/", summary="Health Check")
def health_check():
    """
    健康检查接口
    """
    return {
        "status": "ok",
        "message": f"{BaseConfig.app_title} API is running",
        "current_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


@router.get("/ping", summary="Ping")
def ping():
    """
    Ping 接口
    """
    return {"message": "pong"}
