from dash import html
import feffery_antd_components as fac
from feffery_dash_utils.style_utils import style


def render():
    """渲染仪表盘页面，展示系统概览与关键指标"""

    return fac.AntdSpace(
        [
            fac.AntdBreadcrumb(items=[{"title": "主要页面"}, {"title": "仪表盘"}]),
            fac.AntdRow(
                [
                    fac.AntdCol(
                        fac.AntdCard(
                            fac.AntdStatistic(
                                title="用户总数",
                                value=1286,
                                prefix=fac.AntdIcon(icon="antd-user"),
                            ),
                            style=style(height="100%"),
                        ),
                        span=6,
                    ),
                    fac.AntdCol(
                        fac.AntdCard(
                            fac.AntdStatistic(
                                title="今日访问",
                                value=1893,
                                prefix=fac.AntdIcon(icon="antd-eye"),
                            ),
                            style=style(height="100%"),
                        ),
                        span=6,
                    ),
                    fac.AntdCol(
                        fac.AntdCard(
                            fac.AntdStatistic(
                                title="在线用户",
                                value=56,
                                prefix=fac.AntdIcon(icon="antd-team"),
                                valueStyle=style(color="#3f8600"),
                            ),
                            style=style(height="100%"),
                        ),
                        span=6,
                    ),
                    fac.AntdCol(
                        fac.AntdCard(
                            fac.AntdStatistic(
                                title="系统告警",
                                value=3,
                                prefix=fac.AntdIcon(icon="antd-warning"),
                                valueStyle=style(color="#cf1322"),
                            ),
                            style=style(height="100%"),
                        ),
                        span=6,
                    ),
                ],
                gutter=[16, 16],
            ),
            fac.AntdRow(
                [
                    fac.AntdCol(
                        fac.AntdCard(
                            fac.AntdEmpty(description="图表区域待开发"),
                            title="访问趋势",
                            style=style(height="100%"),
                        ),
                        span=16,
                    ),
                    fac.AntdCol(
                        fac.AntdCard(
                            fac.AntdEmpty(description="图表区域待开发"),
                            title="用户分布",
                            style=style(height="100%"),
                        ),
                        span=8,
                    ),
                ],
                gutter=[16, 16],
            ),
            fac.AntdRow(
                [
                    fac.AntdCol(
                        fac.AntdCard(
                            fac.AntdEmpty(description="列表区域待开发"),
                            title="最近操作",
                            style=style(height="100%"),
                        ),
                        span=12,
                    ),
                    fac.AntdCol(
                        fac.AntdCard(
                            fac.AntdEmpty(description="列表区域待开发"),
                            title="系统公告",
                            style=style(height="100%"),
                        ),
                        span=12,
                    ),
                ],
                gutter=[16, 16],
            ),
        ],
        direction="vertical",
        style=style(width="100%"),
    )
