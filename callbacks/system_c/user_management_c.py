import io
import csv
import uuid
import time

import dash
from datetime import datetime
from dash import set_props, dcc
import feffery_antd_components as fac
from feffery_dash_utils.style_utils import style
from dash.dependencies import Input, Output, State
from werkzeug.security import generate_password_hash

from server import app, current_user
from models.users import Users
from models.departments import Departments
from service.system_service import SystemService
from configs import AuthConfig


def _refresh_table_data():
    return SystemService.get_user_table_data()


def _build_operation_buttons(user_role):
    buttons = [
        {
            "content": "编辑",
            "type": "link",
        },
    ]
    if user_role != AuthConfig.admin_role:
        buttons.append(
            {
                "content": "删除",
                "type": "link",
                "danger": True,
                "popConfirmProps": {
                    "title": "确认删除当前用户",
                    "okText": "确认",
                    "cancelText": "取消",
                },
            }
        )
    return buttons


@app.callback(
    Output("system-user-management-table", "data"),
    Input("system-user-management-table-init-data-trigger", "timeoutCount"),
    prevent_initial_call=True,
)
def handle_user_management_table_data_load(timeoutCount):
    raw_data = _refresh_table_data()
    for item in raw_data:
        item["操作"] = _build_operation_buttons(
            item.get("user_role", {}).get("tag", "")
        )
    return raw_data


@app.callback(
    Input("system-user-management-refresh-data", "nClicks"),
    prevent_initial_call=True,
)
def handle_user_management_refresh(nClicks):
    raw_data = _refresh_table_data()
    for item in raw_data:
        item["操作"] = _build_operation_buttons(
            item.get("user_role", {}).get("tag", "")
        )
    set_props(
        "system-user-management-table",
        {
            "data": raw_data,
            "selectedRowKeys": [],
        },
    )
    set_props(
        "global-message",
        {
            "children": fac.AntdMessage(type="success", content="用户数据刷新成功")
        },
    )


@app.callback(
    [
        Output("system-user-management-add-user-modal", "visible"),
        Output("system-user-management-add-user-modal", "children"),
    ],
    Input("system-user-management-add-user", "nClicks"),
    prevent_initial_call=True,
)
def open_add_user_modal(nClicks):
    departments = Departments.get_all_departments()
    return [
        True,
        fac.AntdForm(
            [
                fac.AntdFormItem(
                    fac.AntdInput(
                        id="system-user-management-add-form-user-name",
                        placeholder="请输入用户名",
                        allowClear=True,
                    ),
                    label="用户名",
                ),
                fac.AntdFormItem(
                    fac.AntdInput(
                        id="system-user-management-add-form-password",
                        placeholder="请输入密码",
                        mode="password",
                        allowClear=True,
                    ),
                    label="密码",
                ),
                fac.AntdFormItem(
                    fac.AntdSelect(
                        id="system-user-management-add-form-department-id",
                        options=[
                            {
                                "label": item["department_name"],
                                "value": item["department_id"],
                            }
                            for item in departments
                        ],
                        placeholder="请选择所属部门",
                        allowClear=True,
                    ),
                    label="所属部门",
                ),
                fac.AntdFormItem(
                    fac.AntdSelect(
                        id="system-user-management-add-form-user-role",
                        options=[
                            {"label": value["description"], "value": key}
                            for key, value in AuthConfig.roles.items()
                        ],
                        allowClear=False,
                    ),
                    label="用户角色",
                ),
            ],
            id="system-user-management-add-form",
            key=str(uuid.uuid4()),
            enableBatchControl=True,
            layout="vertical",
            values={"system-user-management-add-form-user-role": AuthConfig.normal_role},
            style=style(marginTop=32),
        ),
    ]


@app.callback(
    Input("system-user-management-add-user-modal", "okCounts"),
    State("system-user-management-add-form", "values"),
    prevent_initial_call=True,
)
def handle_add_user(okCounts, values):
    values = values or {}

    if not (
        values.get("system-user-management-add-form-user-name")
        and values.get("system-user-management-add-form-password")
    ):
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(
                    type="error",
                    content="请完善用户信息后再提交",
                )
            },
        )
        return

    user_name = values["system-user-management-add-form-user-name"]
    match_user = Users.get_user_by_name(user_name)

    if match_user:
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(
                    type="error",
                    content="用户名已存在",
                )
            },
        )
        return

    try:
        SystemService.add_user(
            user_name=user_name,
            password=values["system-user-management-add-form-password"],
            user_role=values["system-user-management-add-form-user-role"],
            department_id=values.get(
                "system-user-management-add-form-department-id"
            ),
        )
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(type="success", content="用户添加成功")
            },
        )
        set_props(
            "system-user-management-add-user-modal",
            {"visible": False},
        )
        raw_data = _refresh_table_data()
        for item in raw_data:
            item["操作"] = _build_operation_buttons(
                item.get("user_role", {}).get("tag", "")
            )
        set_props(
            "system-user-management-table",
            {"data": raw_data},
        )
    except Exception as e:
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(
                    type="error",
                    content=f"用户添加失败：{str(e)}",
                )
            },
        )


@app.callback(
    Input("system-user-management-delete-data-confirm", "confirmCounts"),
    State("system-user-management-table", "selectedRowKeys"),
    prevent_initial_call=True,
)
def handle_delete_users(confirmCounts, selectedRowKeys):
    target_keys = selectedRowKeys or []

    if not target_keys:
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(
                    type="warning", content="请先选择要删除的用户"
                )
            },
        )
        return

    SystemService.delete_users(target_keys)
    set_props(
        "global-message",
        {
            "children": fac.AntdMessage(type="success", content="用户删除成功")
        },
    )
    raw_data = _refresh_table_data()
    for item in raw_data:
        item["操作"] = _build_operation_buttons(
            item.get("user_role", {}).get("tag", "")
        )
    set_props(
        "system-user-management-table",
        {
            "data": raw_data,
            "selectedRowKeys": [],
        },
    )


@app.callback(
    Input("system-user-management-table", "nClicksButton"),
    State("system-user-management-table", "clickedContent"),
    State("system-user-management-table", "recentlyButtonClickedRow"),
    prevent_initial_call=True,
)
def handle_table_button_click(nClicksButton, clickedContent, recentlyButtonClickedRow):
    if clickedContent == "删除":
        user_id = recentlyButtonClickedRow["user_id"]
        SystemService.delete_users([user_id])
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(type="success", content="用户删除成功")
            },
        )
        raw_data = _refresh_table_data()
        for item in raw_data:
            item["操作"] = _build_operation_buttons(
                item.get("user_role", {}).get("tag", "")
            )
        set_props(
            "system-user-management-table",
            {"data": raw_data},
        )

    elif clickedContent == "编辑":
        user_id = recentlyButtonClickedRow["user_id"]
        user = Users.get_user(user_id)
        if not user:
            return

        departments = Departments.get_all_departments()
        set_props(
            "system-user-management-edit-user-modal",
            {
                "visible": True,
                "children": fac.AntdForm(
                    [
                        dcc.Store(
                            id="system-user-management-edit-form-user-id",
                            data=user_id,
                        ),
                        fac.AntdFormItem(
                            fac.AntdInput(
                                id="system-user-management-edit-form-user-name",
                                placeholder="请输入用户名",
                                allowClear=True,
                            ),
                            label="用户名",
                        ),
                        fac.AntdFormItem(
                            fac.AntdInput(
                                id="system-user-management-edit-form-password",
                                placeholder="留空则不修改密码",
                                mode="password",
                                allowClear=True,
                            ),
                            label="新密码",
                        ),
                        fac.AntdFormItem(
                            fac.AntdSelect(
                                id="system-user-management-edit-form-department-id",
                                options=[
                                    {
                                        "label": item["department_name"],
                                        "value": item["department_id"],
                                    }
                                    for item in departments
                                ],
                                placeholder="请选择所属部门",
                                allowClear=True,
                            ),
                            label="所属部门",
                        ),
                        fac.AntdFormItem(
                            fac.AntdSelect(
                                id="system-user-management-edit-form-user-role",
                                options=[
                                    {"label": value["description"], "value": key}
                                    for key, value in AuthConfig.roles.items()
                                ],
                                allowClear=False,
                            ),
                            label="用户角色",
                        ),
                    ],
                    id="system-user-management-edit-form",
                    key=str(uuid.uuid4()),
                    enableBatchControl=True,
                    layout="vertical",
                    values={
                        "system-user-management-edit-form-user-name": user.user_name,
                        "system-user-management-edit-form-department-id": user.department_id,
                        "system-user-management-edit-form-user-role": user.user_role,
                    },
                    style=style(marginTop=32),
                ),
            },
        )


@app.callback(
    Input("system-user-management-edit-user-modal", "okCounts"),
    State("system-user-management-edit-form", "values"),
    prevent_initial_call=True,
)
def handle_edit_user(okCounts, values):
    values = values or {}
    user_id = values.get("system-user-management-edit-form-user-id")

    if not user_id:
        return

    update_kwargs = {}

    new_name = values.get("system-user-management-edit-form-user-name")
    if new_name:
        existing = Users.get_user_by_name(new_name)
        if existing and existing.user_id != user_id:
            set_props(
                "global-message",
                {
                    "children": fac.AntdMessage(
                        type="error",
                        content="用户名已存在",
                    )
                },
            )
            return
        update_kwargs["user_name"] = new_name

    new_password = values.get("system-user-management-edit-form-password")
    if new_password:
        update_kwargs["password"] = new_password

    new_role = values.get("system-user-management-edit-form-user-role")
    if new_role:
        update_kwargs["user_role"] = new_role

    new_dept = values.get("system-user-management-edit-form-department-id")
    update_kwargs["department_id"] = new_dept

    try:
        SystemService.update_user(user_id, **update_kwargs)
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(type="success", content="用户信息更新成功")
            },
        )
        set_props(
            "system-user-management-edit-user-modal",
            {"visible": False},
        )
        raw_data = _refresh_table_data()
        for item in raw_data:
            item["操作"] = _build_operation_buttons(
                item.get("user_role", {}).get("tag", "")
            )
        set_props(
            "system-user-management-table",
            {"data": raw_data},
        )
    except Exception as e:
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(
                    type="error",
                    content=f"用户信息更新失败：{str(e)}",
                )
            },
        )


@app.callback(
    Input("system-user-management-export-data-confirm", "confirmCounts"),
    running=[
        (Output("system-user-management-export-data", "loading"), True, False)
    ],
)
def handle_export_users(confirmCounts):
    time.sleep(0.5)

    csv_bytes = SystemService.export_users()

    if csv_bytes:
        set_props(
            "global-download",
            {
                "data": dcc.send_bytes(
                    csv_bytes,
                    "用户数据导出结果{}.csv".format(
                        datetime.now().strftime("%Y%m%d%H%M%S")
                    ),
                )
            },
        )
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(type="success", content="用户数据导出成功")
            },
        )
    else:
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(
                    type="warning", content="当前无用户数据"
                )
            },
        )
