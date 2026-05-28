from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Query
from pydantic import BaseModel, Field
from fastapi.responses import Response
import logging

from service import UserService
from utils.export_utils import export_to_csv

router = APIRouter(prefix="/users", tags=["Users"])
logger = logging.getLogger(__name__)


class UserResponse(BaseModel):
    key: str
    user_id: str
    user_name: str
    user_role: Dict[str, Any]
    department_name: str


class UserListResponse(BaseModel):
    data: List[Dict[str, Any]]
    total: int


class UserCreateRequest(BaseModel):
    user_name: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")
    user_role: str = Field("normal", description="用户角色")
    department_id: Optional[str] = Field(None, description="部门ID")


class UserUpdateRequest(BaseModel):
    user_name: Optional[str] = Field(None, description="用户名")
    password: Optional[str] = Field(None, description="密码")
    user_role: Optional[str] = Field(None, description="用户角色")
    department_id: Optional[str] = Field(None, description="部门ID")


@router.get("/", response_model=List[Dict[str, Any]], summary="获取用户列表")
def get_users():
    return UserService.get_user_table_data()


@router.get("/count", summary="获取用户总数")
def get_users_count():
    return {"total": UserService.get_user_count()}


@router.post("/", summary="创建用户")
def create_user(request: UserCreateRequest):
    user_id = UserService.add_user(
        user_name=request.user_name,
        password=request.password,
        user_role=request.user_role,
        department_id=request.department_id,
    )
    return {"message": "用户创建成功", "user_id": user_id}


@router.put("/{user_id}", summary="更新用户")
def update_user(user_id: str, request: UserUpdateRequest):
    update_data = request.model_dump(exclude_unset=True)
    if update_data:
        UserService.update_user(user_id, **update_data)
    return {"message": "用户更新成功"}


@router.delete("/", summary="删除用户")
def delete_users(user_ids: str = Query(..., description="要删除的用户ID列表，逗号分隔")):
    user_id_list = [id.strip() for id in user_ids.split(",") if id.strip()]
    UserService.delete_users(user_id_list)
    return {"message": "删除成功", "deleted_count": len(user_id_list)}


@router.get("/export", summary="导出用户数据")
def export_users():
    try:
        users = UserService.get_user_table_data()
        return export_to_csv(
            data=users,
            fieldnames=["user_id", "user_name", "user_role", "department_name"],
            filename_prefix="用户列表导出"
        )
    except Exception as e:
        logger.error(f"导出用户失败: {str(e)}")
        return Response(content=f"导出失败: {str(e)}", media_type="text/plain", status_code=500)
