from .users import router as users_router
from .departments import router as departments_router
from .login_logs import router as login_logs_router

__all__ = ["users_router", "departments_router", "login_logs_router"]
