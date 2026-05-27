# 模块说明：系统管理-用户管理视图

import feffery_antd_components as fac
from dash import html

def render():
    """渲染用户管理页面

    Returns:
        html.Div: 用户管理页面布局
    """
    return html.Div(
        [
            fac.AntdAlert(
                type="info",
                showIcon=True,
                message="用户管理",
                description="用户管理页面尚未进行开发哦🤔~",
            )
        ]
    )
