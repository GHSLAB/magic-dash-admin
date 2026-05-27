import io
import csv
from typing import Dict, Any, List
from datetime import datetime

from models.users import Users
from models.exceptions import InvalidUserError, ExistingUserError
from configs import AuthConfig


class SystemService:
    """系统管理相关服务"""

    @staticmethod
    def get_user_table_data() -> List[Dict[str, Any]]:
        all_users = Users.get_all_users(with_department_name=True)
        return SystemService._format_user_table_data(all_users)

    @staticmethod
    def _format_user_table_data(users: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [
            {
                "key": item["user_id"],
                "user_id": item["user_id"],
                "user_name": item["user_name"],
                "user_role": {
                    "tag": AuthConfig.roles.get(item["user_role"], {}).get(
                        "description", item["user_role"]
                    ),
                    "color": (
                        "gold"
                        if item["user_role"] == AuthConfig.admin_role
                        else "blue"
                    ),
                },
                "department_name": item.get("department_name") or "无",
            }
            for item in users
        ]

    @staticmethod
    def get_user_count() -> int:
        with Users._meta.database.connection_context():
            return Users.select().count()

    @staticmethod
    def add_user(
        user_name: str,
        password: str,
        user_role: str = "normal",
        department_id: str = None,
    ) -> str:
        from werkzeug.security import generate_password_hash
        import uuid

        user_id = str(uuid.uuid4())
        Users.add_user(
            user_id=user_id,
            user_name=user_name,
            password_hash=generate_password_hash(password),
            user_role=user_role,
            department_id=department_id,
        )
        return user_id

    @staticmethod
    def delete_users(user_ids: List[str]) -> None:
        for user_id in user_ids:
            user = Users.get_user(user_id)
            if user and user.user_role != AuthConfig.admin_role:
                Users.delete_user(user_id)

    @staticmethod
    def update_user(user_id: str, **kwargs) -> None:
        if "password" in kwargs:
            from werkzeug.security import generate_password_hash

            kwargs["password_hash"] = generate_password_hash(kwargs.pop("password"))
        Users.update_user(user_id, **kwargs)

    @staticmethod
    def export_users() -> bytes:
        all_users = Users.get_all_users(with_department_name=True)
        if not all_users:
            return None

        export_data = []
        for item in all_users:
            export_data.append(
                {
                    "用户ID": item["user_id"],
                    "用户名": item["user_name"],
                    "角色": AuthConfig.roles.get(item["user_role"], {}).get(
                        "description", item["user_role"]
                    ),
                    "所属部门": item.get("department_name") or "无",
                }
            )

        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=export_data[0].keys())
        writer.writeheader()
        writer.writerows(export_data)
        return output.getvalue().encode("utf-8-sig")
