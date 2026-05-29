import feffery_antd_components as fac


def render(pathname: str, current_url: str = None):
    """渲染pathname对应的页面内容"""

    from views.core_pages import (
        index,
        dashboard,
        login_logs,
        api_doc,
    )

    from views.system import user_management, department_management

    from views.demos import (
        page1,
        sub_menu_page1,
        sub_menu_page2,
        sub_menu_page3,
        independent_page,
        independent_wildcard_page,
        url_params_page,
    )

    page_content = fac.AntdAlert(
        type="warning",
        showIcon=True,
        message=f"这里是{pathname}",
        description="该页面尚未进行开发哦🤔~",
    )

    if pathname == "/":
        page_content = index.render()

    elif pathname == "/core/dashboard":
        page_content = dashboard.render()

    elif pathname == "/demos/page1":
        page_content = page1.render()

    elif pathname == "/demos/sub-menu-page1":
        page_content = sub_menu_page1.render()

    elif pathname == "/demos/sub-menu-page2":
        page_content = sub_menu_page2.render()

    elif pathname == "/demos/sub-menu-page3":
        page_content = sub_menu_page3.render()

    elif pathname == "/demos/independent-page":
        page_content = independent_page.render()

    elif pathname == "/demos/independent-wildcard-page":
        page_content = independent_wildcard_page.render()

    elif pathname == "/demos/url-params-page":
        page_content = url_params_page.render(current_url=current_url)

    elif pathname == "/system/user_management":
        page_content = user_management.render()

    elif pathname == "/system/department_management":
        page_content = department_management.render()

    elif pathname == "/core/login-logs":
        page_content = login_logs.render()

    elif pathname == "/core/api-doc":
        page_content = api_doc.render()

    return page_content