import feffery_antd_components as fac


def render(pathname: str, current_url: str = None):
    """渲染pathname对应的页面内容"""

    # 核心页面模块
    from views.core_pages import (
        index,
        login_logs,
    )

    # 仪表盘模块
    from views.dashboard import dashboard

    # 系统管理模块
    from views.system import (
        user_management,
        department_management,
        api_doc,
    )

    # 演示页面模块
    from views.demos import (
        page1,
        sub_menu_page1,
        sub_menu_page2,
        sub_menu_page3,
        independent_page,
        independent_wildcard_page,
        url_params_page,
    )

    # 默认页面返回内容
    page_content = fac.AntdAlert(
        type="warning",
        showIcon=True,
        message=f"这里是{pathname}",
        description="该页面尚未进行开发哦🤔~",
    )

    # 首页
    if pathname == "/":
        page_content = index.render()

    # 仪表盘
    elif pathname == "/core/dashboard":
        page_content = dashboard.render()

    # 主要页面1
    elif pathname == "/demos/page1":
        page_content = page1.render()

    # 子菜单演示1
    elif pathname == "/demos/sub-menu-page1":
        page_content = sub_menu_page1.render()

    # 子菜单演示2
    elif pathname == "/demos/sub-menu-page2":
        page_content = sub_menu_page2.render()

    # 子菜单演示3
    elif pathname == "/demos/sub-menu-page3":
        page_content = sub_menu_page3.render()

    # 独立页面入口
    elif pathname == "/demos/independent-page":
        page_content = independent_page.render()

    # 独立通配页面入口
    elif pathname == "/demos/independent-wildcard-page":
        page_content = independent_wildcard_page.render()

    # URL参数提取
    elif pathname == "/demos/url-params-page":
        page_content = url_params_page.render(current_url=current_url)

    # 用户管理
    elif pathname == "/system/user_management":
        page_content = user_management.render()

    # 部门管理
    elif pathname == "/system/department_management":
        page_content = department_management.render()

    # 登录日志
    elif pathname == "/system/login-logs":
        page_content = login_logs.render()

    # API文档
    elif pathname == "/system/api-doc":
        page_content = api_doc.render()

    return page_content