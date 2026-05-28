from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Query
from pydantic import BaseModel, Field
from fastapi.responses import Response
import logging

from service import DepartmentService
from utils.export_utils import export_to_csv

router = APIRouter(prefix="/departments", tags=["Departments"])
logger = logging.getLogger(__name__)


class DepartmentResponse(BaseModel):
    key: str
    department_id: str
    department_name: str
    parent_department_name: str


class DepartmentListResponse(BaseModel):
    data: List[Dict[str, Any]]


class DepartmentCreateRequest(BaseModel):
    department_name: str = Field(..., description="部门名称")
    parent_department_id: Optional[str] = Field(None, description="上级部门ID")


class DepartmentUpdateRequest(BaseModel):
    department_name: Optional[str] = Field(None, description="部门名称")
    parent_department_id: Optional[str] = Field(None, description="上级部门ID")


@router.get("/", response_model=List[Dict[str, Any]], summary="获取部门列表")
def get_departments():
    return DepartmentService.get_department_table_data()


@router.post("/", summary="创建部门")
def create_department(request: DepartmentCreateRequest):
    department_id = DepartmentService.add_department(
        department_name=request.department_name,
        parent_department_id=request.parent_department_id,
    )
    return {"message": "部门创建成功", "department_id": department_id}


@router.put("/{department_id}", summary="更新部门")
def update_department(department_id: str, request: DepartmentUpdateRequest):
    update_data = request.model_dump(exclude_unset=True)
    if update_data:
        DepartmentService.update_department(department_id, **update_data)
    return {"message": "部门更新成功"}


@router.delete("/", summary="删除部门")
def delete_departments(department_ids: str = Query(..., description="要删除的部门ID列表，逗号分隔")):
    department_id_list = [id.strip() for id in department_ids.split(",") if id.strip()]
    DepartmentService.delete_departments(department_id_list)
    return {"message": "删除成功", "deleted_count": len(department_id_list)}


@router.get("/export", summary="导出部门数据")
def export_departments():
    try:
        departments = DepartmentService.get_department_table_data()
        return export_to_csv(
            data=departments,
            fieldnames=["department_id", "department_name", "parent_department_name"],
            filename_prefix="部门列表导出"
        )
    except Exception as e:
        logger.error(f"导出部门失败: {str(e)}")
        return Response(content=f"导出失败: {str(e)}", media_type="text/plain", status_code=500)
