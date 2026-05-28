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

from server import app
from models.departments import Departments
from service import DepartmentService


def _refresh_table_data():
    return DepartmentService.get_department_table_data()


def _build_operation_buttons():
    return [
        {
            "content": "编辑",
            "type": "link",
        },
        {
            "content": "删除",
            "type": "link",
            "danger": True,
            "popConfirmProps": {
                "title": "确认删除当前部门及其子部门",
                "okText": "确认",
                "cancelText": "取消",
            },
        },
    ]


@app.callback(
    Output("system-dept-management-table", "data"),
    Input("system-dept-management-table-init-data-trigger", "timeoutCount"),
    prevent_initial_call=True,
)
def handle_dept_management_table_data_load(timeoutCount):
    raw_data = _refresh_table_data()
    for item in raw_data:
        item["操作"] = _build_operation_buttons()
    return raw_data


@app.callback(
    Input("system-dept-management-refresh-data", "nClicks"),
    prevent_initial_call=True,
)
def handle_dept_management_refresh(nClicks):
    raw_data = _refresh_table_data()
    for item in raw_data:
        item["操作"] = _build_operation_buttons()
    set_props(
        "system-dept-management-table",
        {
            "data": raw_data,
            "selectedRowKeys": [],
        },
    )
    set_props(
        "global-message",
        {
            "children": fac.AntdMessage(type="success", content="部门数据刷新成功")
        },
    )


@app.callback(
    [
        Output("system-dept-management-add-dept-modal", "visible"),
        Output("system-dept-management-add-dept-modal", "children"),
    ],
    Input("system-dept-management-add-dept", "nClicks"),
    prevent_initial_call=True,
)
def open_add_dept_modal(nClicks):
    departments = Departments.get_all_departments()
    return [
        True,
        fac.AntdForm(
            [
                fac.AntdFormItem(
                    fac.AntdInput(
                        id="system-dept-management-add-form-dept-name",
                        placeholder="请输入部门名称",
                        allowClear=True,
                    ),
                    label="部门名称",
                ),
                fac.AntdFormItem(
                    fac.AntdSelect(
                        id="system-dept-management-add-form-parent-dept-id",
                        options=[
                            {
                                "label": item["department_name"],
                                "value": item["department_id"],
                            }
                            for item in departments
                        ],
                        placeholder="请选择上级部门（可选）",
                        allowClear=True,
                    ),
                    label="上级部门",
                ),
            ],
            id="system-dept-management-add-form",
            key=str(uuid.uuid4()),
            enableBatchControl=True,
            layout="vertical",
            style=style(marginTop=32),
        ),
    ]


@app.callback(
    Input("system-dept-management-add-dept-modal", "okCounts"),
    State("system-dept-management-add-form", "values"),
    prevent_initial_call=True,
)
def handle_add_dept(okCounts, values):
    values = values or {}

    if not values.get("system-dept-management-add-form-dept-name"):
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(
                    type="error",
                    content="请输入部门名称后再提交",
                )
            },
        )
        return

    dept_name = values["system-dept-management-add-form-dept-name"]
    match_dept = Departments.get_department_by_name(dept_name)

    if match_dept:
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(
                    type="error",
                    content="部门名称已存在",
                )
            },
        )
        return

    try:
        DepartmentService.add_department(
            department_name=dept_name,
            parent_department_id=values.get(
                "system-dept-management-add-form-parent-dept-id"
            ),
        )
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(type="success", content="部门添加成功")
            },
        )
        set_props(
            "system-dept-management-add-dept-modal",
            {"visible": False},
        )
        raw_data = _refresh_table_data()
        for item in raw_data:
            item["操作"] = _build_operation_buttons()
        set_props(
            "system-dept-management-table",
            {"data": raw_data},
        )
    except Exception as e:
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(
                    type="error",
                    content=f"部门添加失败：{str(e)}",
                )
            },
        )


@app.callback(
    Input("system-dept-management-delete-data-confirm", "confirmCounts"),
    State("system-dept-management-table", "selectedRowKeys"),
    prevent_initial_call=True,
)
def handle_delete_depts(confirmCounts, selectedRowKeys):
    target_keys = selectedRowKeys or []

    if not target_keys:
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(
                    type="warning", content="请先选择要删除的部门"
                )
            },
        )
        return

    DepartmentService.delete_departments(target_keys)
    set_props(
        "global-message",
        {
            "children": fac.AntdMessage(type="success", content="部门删除成功")
        },
    )
    raw_data = _refresh_table_data()
    for item in raw_data:
        item["操作"] = _build_operation_buttons()
    set_props(
        "system-dept-management-table",
        {
            "data": raw_data,
            "selectedRowKeys": [],
        },
    )


@app.callback(
    Input("system-dept-management-table", "nClicksButton"),
    State("system-dept-management-table", "clickedContent"),
    State("system-dept-management-table", "recentlyButtonClickedRow"),
    prevent_initial_call=True,
)
def handle_table_button_click(nClicksButton, clickedContent, recentlyButtonClickedRow):
    if clickedContent == "删除":
        dept_id = recentlyButtonClickedRow["department_id"]
        DepartmentService.delete_departments([dept_id])
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(type="success", content="部门删除成功")
            },
        )
        raw_data = _refresh_table_data()
        for item in raw_data:
            item["操作"] = _build_operation_buttons()
        set_props(
            "system-dept-management-table",
            {"data": raw_data},
        )

    elif clickedContent == "编辑":
        dept_id = recentlyButtonClickedRow["department_id"]
        dept = Departments.get_department(dept_id)
        if not dept:
            return

        departments = Departments.get_all_departments()
        parent_options = [
            {
                "label": item["department_name"],
                "value": item["department_id"],
            }
            for item in departments
            if item["department_id"] != dept_id
        ]
        set_props(
            "system-dept-management-edit-dept-modal",
            {
                "visible": True,
                "children": fac.AntdForm(
                    [
                        dcc.Store(
                            id="system-dept-management-edit-form-dept-id",
                            data=dept_id,
                        ),
                        fac.AntdFormItem(
                            fac.AntdInput(
                                id="system-dept-management-edit-form-dept-name",
                                placeholder="请输入部门名称",
                                allowClear=True,
                            ),
                            label="部门名称",
                        ),
                        fac.AntdFormItem(
                            fac.AntdSelect(
                                id="system-dept-management-edit-form-parent-dept-id",
                                options=parent_options,
                                placeholder="请选择上级部门（可选）",
                                allowClear=True,
                            ),
                            label="上级部门",
                        ),
                    ],
                    id="system-dept-management-edit-form",
                    key=str(uuid.uuid4()),
                    enableBatchControl=True,
                    layout="vertical",
                    values={
                        "system-dept-management-edit-form-dept-name": dept.department_name,
                        "system-dept-management-edit-form-parent-dept-id": dept.parent_department_id,
                    },
                    style=style(marginTop=32),
                ),
            },
        )


@app.callback(
    Input("system-dept-management-edit-dept-modal", "okCounts"),
    State("system-dept-management-edit-form", "values"),
    prevent_initial_call=True,
)
def handle_edit_dept(okCounts, values):
    values = values or {}
    dept_id = values.get("system-dept-management-edit-form-dept-id")

    if not dept_id:
        return

    update_kwargs = {}

    new_name = values.get("system-dept-management-edit-form-dept-name")
    if new_name:
        existing = Departments.get_department_by_name(new_name)
        if existing and existing.department_id != dept_id:
            set_props(
                "global-message",
                {
                    "children": fac.AntdMessage(
                        type="error",
                        content="部门名称已存在",
                    )
                },
            )
            return
        update_kwargs["department_name"] = new_name

    new_parent = values.get("system-dept-management-edit-form-parent-dept-id")
    update_kwargs["parent_department_id"] = new_parent

    try:
        DepartmentService.update_department(dept_id, **update_kwargs)
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(type="success", content="部门信息更新成功")
            },
        )
        set_props(
            "system-dept-management-edit-dept-modal",
            {"visible": False},
        )
        raw_data = _refresh_table_data()
        for item in raw_data:
            item["操作"] = _build_operation_buttons()
        set_props(
            "system-dept-management-table",
            {"data": raw_data},
        )
    except Exception as e:
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(
                    type="error",
                    content=f"部门信息更新失败：{str(e)}",
                )
            },
        )


@app.callback(
    Input("system-dept-management-export-data-confirm", "confirmCounts"),
    running=[
        (Output("system-dept-management-export-data", "loading"), True, False)
    ],
)
def handle_export_depts(confirmCounts):
    time.sleep(0.5)

    csv_bytes = DepartmentService.export_departments()

    if csv_bytes:
        set_props(
            "global-download",
            {
                "data": dcc.send_bytes(
                    csv_bytes,
                    "部门数据导出结果{}.csv".format(
                        datetime.now().strftime("%Y%m%d%H%M%S")
                    ),
                )
            },
        )
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(type="success", content="部门数据导出成功")
            },
        )
    else:
        set_props(
            "global-message",
            {
                "children": fac.AntdMessage(
                    type="warning", content="当前无部门数据"
                )
            },
        )
