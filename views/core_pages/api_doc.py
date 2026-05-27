from dash import html
from feffery_dash_utils.style_utils import style


def render():
    """渲染API文档页面，通过iframe嵌入FastAPI自动生成的交互式文档"""

    return html.Iframe(
        src="/api/v1/docs",
        style=style(
            width="calc(100% + 84px)",
            height="calc(100vh - 72px)",
            marginLeft=-42,
            marginTop=-36,
            marginBottom=-72,
            border="none",
        ),
    )
