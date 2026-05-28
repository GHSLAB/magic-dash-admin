from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Query
from pydantic import BaseModel, Field
from fastapi.responses import Response
import logging

from service import LoginLogsService
from utils.export_utils import export_to_csv

router = APIRouter(prefix="/login-logs", tags=["Login Logs"])
logger = logging.getLogger(__name__)


class PaginationModel(BaseModel):
    current: int = Field(1, description="当前页码")
    pageSize: int = Field(10, description="每页记录数")


class SorterModel(BaseModel):
    columns: Optional[List[str]] = None
    orders: Optional[List[str]] = None


class FilterModel(BaseModel):
    user_name: Optional[List[str]] = None


class TableDataRequest(BaseModel):
    pagination: PaginationModel
    sorter: Optional[SorterModel] = None
    _filter: Optional[FilterModel] = None


class LoginLogResponse(BaseModel):
    status: str
    color: str
    login_datetime: str
    id: int
    user_name: str
    user_id: Optional[str] = None
    ip: str
    browser: Optional[str] = None
    os: Optional[str] = None
    key: int


class TableDataResponse(BaseModel):
    data: List[Dict[str, Any]]
    total: int


@router.get("/", response_model=List[Dict[str, Any]], summary="获取登录日志列表")
def get_login_logs(
    current: int = Query(1, description="当前页码"),
    pageSize: int = Query(10, description="每页记录数"),
    order_by: Optional[str] = Query(None, description="排序字段"),
    order: Optional[str] = Query(None, description="排序方式 (ascend/descend)"),
    user_name_keyword: Optional[str] = Query(None, description="用户名关键词"),
):
    pagination = {"current": current, "pageSize": pageSize}
    sorter = {"columns": [order_by], "orders": [order]} if order_by and order else {}
    _filter = {"user_name": [user_name_keyword]} if user_name_keyword else {}
    
    return LoginLogsService.get_table_data(pagination, sorter, _filter)


@router.get("/count", summary="获取登录日志总数")
def get_login_logs_count():
    return {"total": LoginLogsService.get_total_count()}


@router.get("/export", summary="导出登录日志")
def export_login_logs():
    try:
        all_logs = LoginLogsService.get_all_logs()
        return export_to_csv(
            data=all_logs,
            fieldnames=["id", "user_id", "user_name", "ip", "browser", "os", "status", "login_datetime"],
            filename_prefix="登录日志导出"
        )
    except Exception as e:
        logger.error(f"导出登录日志失败: {str(e)}")
        return Response(content=f"导出失败: {str(e)}", media_type="text/plain", status_code=500)


@router.delete("/", summary="删除登录日志")
def delete_login_logs(log_ids: str = Query(..., description="要删除的日志ID列表，逗号分隔")):
    log_id_list = [int(id.strip()) for id in log_ids.split(",") if id.strip()]
    LoginLogsService.delete_logs(log_id_list)
    return {"message": "删除成功", "deleted_count": len(log_id_list)}


@router.delete("/truncate", summary="清空登录日志")
def truncate_login_logs():
    LoginLogsService.truncate_logs()
    return {"message": "清空成功"}
