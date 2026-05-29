class AuthConfig:
    """用户鉴权配置参数"""

    # 角色权限类别
    roles: dict = {
        "admin": {
            "description": "系统管理员",
        },
        "normal": {
            "description": "常规用户",
        },
        "editor": {
            "description": "编辑人员",
        },
        "viewer": {
            "description": "只读用户",
        },
    }

    # 常规用户角色
    normal_role: str = "normal"

    # 管理员角色
    admin_role: str = "admin"

    # 编辑人员角色
    editor_role: str = "editor"

    # 只读用户角色
    viewer_role: str = "viewer"

    # 不同角色权限页面可访问性规则，其中'include'模式下自动会纳入首页，无需额外设置
    # type：规则类型，可选项有'all'（可访问全部页面）、'include'（可访问指定若干页面）、'exclude'（不可访问指定若干页面）
    # keys：受type字段影响，定义可访问的指定若干页面/不可访问的指定若干页面，所对应RouterConfig.core_side_menu中菜单结构的key值
    pathname_access_rules: dict = {
        "admin": {"type": "all"},
        "normal": {
            "type": "exclude",
            "keys": [
                # 常规用户禁止访问系统管理相关页面
                "/system/login-logs",
                "/system/user_management",
                "/system/department_management",
                "/system/api-doc",
            ],
        },
        "editor": {
            "type": "exclude",
            "keys": [
                # 编辑人员禁止访问系统管理相关页面
                "/system/login-logs",
                "/system/user_management",
            ],
        },
        "viewer": {
            "type": "include",
            "keys": [
                # 只读用户仅可访问首页与演示页面
                "/core/page1",
                "/core/sub-menu-page1",
                "/core/sub-menu-page2",
                "/core/sub-menu-page3",
            ],
        },
    }
