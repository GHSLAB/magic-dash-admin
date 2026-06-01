import feffery_antd_components as fac


def render(pathname: str, current_url: str = None):
    """渲染pathname对应的页面内容"""

    # 核心页面模块
    from views.core_pages import index

    # 系统管理模块
    from views.system import (
        login_logs,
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
    
    # 路径名到页面的映射关系
    pathname_to_page = {
        "/": index.render,
        "/demos/page1": page1.render,
        "/demos/sub-menu-page1": sub_menu_page1.render,
        "/demos/sub-menu-page2": sub_menu_page2.render,
        "/demos/sub-menu-page3": sub_menu_page3.render,
        "/demos/independent-page": independent_page.render,
        "/demos/independent-wildcard-page": independent_wildcard_page.render,
        "/demos/url-params-page": lambda: url_params_page.render(current_url=current_url),
        "/system/user_management": user_management.render,
        "/system/department_management": department_management.render,
        "/system/login-logs": login_logs.render,
        "/system/api-doc": api_doc.render,
    }

    render_func = pathname_to_page.get(pathname)

    if render_func:
        return render_func()

    return fac.AntdAlert(
        type="warning",
        showIcon=True,
        message=f"这里是{pathname}",
        description="该页面尚未进行开发哦🤔~",
    )