import io
import csv
from typing import Dict, Any, List

from models.departments import Departments


class DepartmentService:
    """部门管理相关服务"""

    @staticmethod
    def get_department_table_data() -> List[Dict[str, Any]]:
        all_depts = Departments.get_all_departments()
        return DepartmentService._format_department_table_data(all_depts)

    @staticmethod
    def _format_department_table_data(departments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        dept_map = {item["department_id"]: item["department_name"] for item in departments}
        return [
            {
                "key": item["department_id"],
                "department_id": item["department_id"],
                "department_name": item["department_name"],
                "parent_department_name": dept_map.get(item.get("parent_department_id"), "无"),
            }
            for item in departments
        ]

    @staticmethod
    def add_department(
        department_name: str,
        parent_department_id: str = None,
    ) -> str:
        import uuid

        department_id = str(uuid.uuid4())
        Departments.add_department(
            department_id=department_id,
            department_name=department_name,
            parent_department_id=parent_department_id,
        )
        return department_id

    @staticmethod
    def delete_departments(department_ids: List[str]) -> None:
        for department_id in department_ids:
            Departments.delete_department(department_id)

    @staticmethod
    def update_department(department_id: str, **kwargs) -> None:
        Departments.update_department(department_id, **kwargs)

    @staticmethod
    def export_departments() -> bytes:
        all_depts = Departments.get_all_departments()
        if not all_depts:
            return None

        dept_map = {item["department_id"]: item["department_name"] for item in all_depts}
        export_data = []
        for item in all_depts:
            export_data.append(
                {
                    "部门ID": item["department_id"],
                    "部门名称": item["department_name"],
                    "上级部门": dept_map.get(item.get("parent_department_id"), "无"),
                }
            )

        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=export_data[0].keys())
        writer.writeheader()
        writer.writerows(export_data)
        return output.getvalue().encode("utf-8-sig")
