import feffery_antd_components as fac
import feffery_utils_components as fuc
from feffery_dash_utils.style_utils import style

from models.users import Users
from configs import AuthConfig

# 令对应当前页面的回调函数子模块生效
import callbacks.system_c.user_management_c  # noqa: F401


def render():
    """子页面：系统管理-用户管理"""

    return [
        fuc.FefferyTimeout(
            id="system-user-management-table-init-data-trigger", delay=0.1
        ),
        fac.AntdSpace(
            [
                fac.AntdBreadcrumb(
                    items=[
                        {"title": "系统管理"},
                        {"title": "用户管理"},
                    ]
                ),
                fac.AntdSpin(
                    fac.AntdTable(
                        id="system-user-management-table",
                        columns=[
                            {
                                "dataIndex": "user_id",
                                "title": "用户ID",
                                "renderOptions": {
                                    "renderType": "ellipsis-copyable",
                                },
                            },
                            {
                                "dataIndex": "user_name",
                                "title": "用户名",
                            },
                            {
                                "dataIndex": "user_role",
                                "title": "用户角色",
                                "renderOptions": {"renderType": "tags"},
                            },
                            {
                                "dataIndex": "department_name",
                                "title": "所属部门",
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
                            "user_name": {
                                "filterMode": "keyword",
                            },
                            "user_role": {
                                "filterMode": "checkbox",
                            },
                            "department_name": {
                                "filterMode": "keyword",
                            },
                        },
                        title=fac.AntdSpace(
                            [
                                fac.AntdButton(
                                    "新增用户",
                                    id="system-user-management-add-user",
                                    type="primary",
                                    size="small",
                                ),
                                fac.AntdButton(
                                    "刷新",
                                    id="system-user-management-refresh-data",
                                    color="primary",
                                    variant="filled",
                                    size="small",
                                ),
                                fac.AntdPopconfirm(
                                    fac.AntdButton(
                                        "删除",
                                        id="system-user-management-delete-data",
                                        color="danger",
                                        variant="filled",
                                        size="small",
                                    ),
                                    id="system-user-management-delete-data-confirm",
                                    title="删除用户",
                                    description="删除已选中用户，请谨慎操作",
                                ),
                                fac.AntdPopconfirm(
                                    fac.AntdButton(
                                        "导出",
                                        id="system-user-management-export-data",
                                        color="default",
                                        variant="filled",
                                        size="small",
                                        loadingChildren="导出中",
                                    ),
                                    id="system-user-management-export-data-confirm",
                                    title="导出数据",
                                    description="导出全部用户数据",
                                ),
                            ],
                            size=3,
                        ),
                    ),
                    delay=300,
                ),
                # 新增用户模态框
                fac.AntdModal(
                    id="system-user-management-add-user-modal",
                    title=fac.AntdSpace(
                        [fac.AntdIcon(icon="antd-user-add"), "新增用户"]
                    ),
                    mask=False,
                    renderFooter=True,
                    okClickClose=False,
                ),
                # 编辑用户模态框
                fac.AntdModal(
                    id="system-user-management-edit-user-modal",
                    title=fac.AntdSpace(
                        [fac.AntdIcon(icon="antd-edit"), "编辑用户"]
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
