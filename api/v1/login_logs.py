from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Query
from pydantic import BaseModel, Field

from service.login_logs_service import LoginLogsService

router = APIRouter(prefix="/login-logs", tags=["Login Logs"])


class PaginationModel(BaseModel):
    """分页参数模型"""
    current: int = Field(1, description="当前页码")
    pageSize: int = Field(10, description="每页记录数")


class SorterModel(BaseModel):
    """排序参数模型"""
    columns: Optional[List[str]] = None
    orders: Optional[List[str]] = None


class FilterModel(BaseModel):
    """筛选参数模型"""
    user_name: Optional[List[str]] = None


class TableDataRequest(BaseModel):
    """表数据请求模型"""
    pagination: PaginationModel
    sorter: Optional[SorterModel] = None
    _filter: Optional[FilterModel] = None


class LoginLogResponse(BaseModel):
    """登录日志响应模型"""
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
    """表数据响应模型"""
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
    """
    获取登录日志列表
    
    支持分页、排序和用户名筛选
    """
    pagination = {"current": current, "pageSize": pageSize}
    sorter = {"columns": [order_by], "orders": [order]} if order_by and order else {}
    _filter = {"user_name": [user_name_keyword]} if user_name_keyword else {}
    
    return LoginLogsService.get_table_data(pagination, sorter, _filter)


@router.get("/count", summary="获取登录日志总数")
def get_login_logs_count():
    """
    获取登录日志记录总数
    """
    return {"total": LoginLogsService.get_total_count()}


@router.get("/all", response_model=List[Dict[str, Any]], summary="获取所有登录日志")
def get_all_login_logs():
    """
    获取所有登录日志记录（不分页）
    """
    return LoginLogsService.get_all_logs()


@router.delete("/", summary="删除登录日志")
def delete_login_logs(log_ids: str = Query(..., description="要删除的日志ID列表，逗号分隔")):
    """
    删除指定的登录日志记录
    """
    log_id_list = [int(id.strip()) for id in log_ids.split(",") if id.strip()]
    LoginLogsService.delete_logs(log_id_list)
    return {"message": "删除成功", "deleted_count": len(log_id_list)}


@router.delete("/truncate", summary="清空登录日志")
def truncate_login_logs():
    """
    清空所有登录日志记录
    """
    LoginLogsService.truncate_logs()
    return {"message": "清空成功"}
