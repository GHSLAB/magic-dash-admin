import feffery_antd_components as fac
import feffery_utils_components as fuc
from feffery_dash_utils.style_utils import style

from models.departments import Departments

import callbacks.system_c.department_management_c  # noqa: F401


def render():
    """子页面：系统管理-部门管理"""

    return [
        fuc.FefferyTimeout(
            id="system-dept-management-table-init-data-trigger", delay=0
        ),
        fac.AntdSpace(
            [
                fac.AntdBreadcrumb(
                    items=[
                        {"title": "系统管理"},
                        {"title": "部门管理"},
                    ]
                ),
                fac.AntdSpin(
                    fac.AntdTable(
                        id="system-dept-management-table",
                        columns=[
                            {
                                "dataIndex": "department_id",
                                "title": "部门ID",
                                "renderOptions": {
                                    "renderType": "ellipsis-copyable",
                                },
                            },
                            {
                                "dataIndex": "department_name",
                                "title": "部门名称",
                            },
                            {
                                "dataIndex": "parent_department_name",
                                "title": "上级部门",
                            },
                            {
                                "dataIndex": "操作",
                                "title": "操作",
                                "renderOptions": {
                                    "renderType": "button",
                                },
                            },
                        ],
                        data=[],
                        bordered=True,
                        tableLayout="fixed",
                        rowSelectionType="checkbox",
                        rowSelectionWidth="80px",
                        filterOptions={
                            "department_name": {
                                "filterMode": "keyword",
                            },
                            "parent_department_name": {
                                "filterMode": "keyword",
                            },
                        },
                        title=fac.AntdSpace(
                            [
                                fac.AntdButton(
                                    "新增部门",
                                    id="system-dept-management-add-dept",
                                    type="primary",
                                    size="small",
                                ),
                                fac.AntdButton(
                                    "刷新",
                                    id="system-dept-management-refresh-data",
                                    color="primary",
                                    variant="filled",
                                    size="small",
                                ),
                                fac.AntdPopconfirm(
                                    fac.AntdButton(
                                        "删除",
                                        id="system-dept-management-delete-data",
                                        color="danger",
                                        variant="filled",
                                        size="small",
                                    ),
                                    id="system-dept-management-delete-data-confirm",
                                    title="删除部门",
                                    description="删除已选中部门及其子部门，请谨慎操作",
                                ),
                                fac.AntdPopconfirm(
                                    fac.AntdButton(
                                        "导出",
                                        id="system-dept-management-export-data",
                                        color="default",
                                        variant="filled",
                                        size="small",
                                        loadingChildren="导出中",
                                    ),
                                    id="system-dept-management-export-data-confirm",
                                    title="导出数据",
                                    description="导出全部部门数据",
                                ),
                            ],
                            size=3,
                        ),
                    ),
                    delay=300,
                ),
                fac.AntdModal(
                    id="system-dept-management-add-dept-modal",
                    title=fac.AntdSpace(
                        [fac.AntdIcon(icon="antd-apartment"), "新增部门"]
                    ),
                    mask=False,
                    renderFooter=True,
                    okClickClose=False,
                ),
                fac.AntdModal(
                    id="system-dept-management-edit-dept-modal",
                    title=fac.AntdSpace(
                        [fac.AntdIcon(icon="antd-edit"), "编辑部门"]
                    ),
                    mask=False,
                    renderFooter=True,
                    okClickClose=False,
                ),
            ],
            direction="vertical",
            style=style(width="100%"),
        ),
    ]
