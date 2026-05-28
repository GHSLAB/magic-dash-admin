from fastapi_offline import FastAPIOffline
from configs import BaseConfig

from . import health
from .system import users_router, departments_router, login_logs_router

v1_api = FastAPIOffline(
    title=f"{BaseConfig.app_title} - V1 API",
    description="V1 版本的 API 文档",
    version=f"{BaseConfig.app_version}",
    docs_url="/docs",
    openapi_url="/openapi.json",
)

v1_api.include_router(health.router)
v1_api.include_router(login_logs_router)
v1_api.include_router(users_router)
v1_api.include_router(departments_router)
