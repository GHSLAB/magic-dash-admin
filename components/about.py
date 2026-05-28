from dash import html
import feffery_antd_components as fac
from dash.dependencies import Input, Output
from server import app
from configs import BaseConfig, LayoutConfig

def render():
    """渲染关于模态框"""
    return fac.AntdModal(
        html.Div(
            [
                fac.AntdFlex(
                    html.Img(
                        src=LayoutConfig.logo,
                        height=64,
                        style={"display": "block", "marginBottom": "16px"}
                    ),
                    justify="center"
                ),
                fac.AntdTitle("Magic Dash Admin", level=3, style={"textAlign": "center"}),
                fac.AntdParagraph(
                    "基于 Magic-Dash 开发的现代化后台管理系统模板。",
                    style={"textAlign": "center"}
                ),
                fac.AntdParagraph(
                    f"当前版本: {BaseConfig.app_version}",
                    type="secondary",
                    style={"textAlign": "center"}
                ),
            ]
        ),
        id="core-about-modal",
        title="关于",
        renderFooter=True,
        cancelButtonProps={"style": {"display": "none"}},
        okText="关闭",
    )

@app.callback(
    Output("core-about-modal", "visible"),
    Input("core-about-modal-open-button", "nClicks"),
    prevent_initial_call=True,
)
def open_about_modal(nClicks):
    if nClicks:
        return True
    return False
