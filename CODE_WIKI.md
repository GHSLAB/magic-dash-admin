# Magic Dash Admin — Code Wiki

> 版本：0.1.0 | Python ≥ 3.12 | 框架：Dash (FastAPI 后端) | 数据库：Peewee ORM (SQLite / PostgreSQL / MySQL)

---

## 目录

1. [项目概述](#1-项目概述)
2. [整体架构](#2-整体架构)
3. [目录结构](#3-目录结构)
4. [核心入口与启动流程](#4-核心入口与启动流程)
5. [配置层 (configs/)](#5-配置层-configs)
6. [服务端与鉴权 (server.py)](#6-服务端与鉴权-serverpy)
7. [视图层 (views/)](#7-视图层-views)
8. [组件层 (components/)](#8-组件层-components)
9. [回调层 (callbacks/)](#9-回调层-callbacks)
10. [数据模型层 (models/)](#10-数据模型层-models)
11. [服务层 (service/)](#11-服务层-service)
12. [API 层 (api/)](#12-api层-api)
13. [工具与辅助模块](#13-工具与辅助模块)
14. [前端资源 (assets/)](#14-前端资源-assets)
15. [依赖关系总览](#15-依赖关系总览)
16. [项目运行方式](#16-项目运行方式)
17. [路由与权限体系](#17-路由与权限体系)
18. [关键设计模式与约定](#18-关键设计模式与约定)

---

## 1. 项目概述

**Magic Dash Admin** 是一个基于 [Dash](https://dash.plotly.com/) 框架构建的后台管理系统模板项目。它使用 FastAPI 作为后端服务器，采用 `feffery_antd_components` 组件库提供 Ant Design 风格的 UI 组件，实现了完整的后台管理功能骨架，包括：

- 用户登录 / 登出与基于 Cookie-JWT 的会话管理
- 基于角色的页面访问权限控制（RBAC）
- 侧边菜单导航与多标签页 / 单页面两种布局模式
- 用户管理、部门管理、登录日志等系统管理功能
- RESTful API 接口层（FastAPI 子应用）
- RSA 加密传输登录密码
- 可选的全屏水印、滑块验证码、重复登录检测等安全特性

---

## 2. 整体架构

```
┌──────────────────────────────────────────────────────────────────┐
│                        浏览器 (Client)                           │
│  Dash 组件渲染 ←→ Dash Callbacks (双向通信) ←→ Clientside JS    │
└──────────────────────────────┬───────────────────────────────────┘
                               │ HTTP / WebSocket
┌──────────────────────────────▼───────────────────────────────────┐
│                     FastAPI Server (server.py)                    │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │  HTTP 中间件: 浏览器版本检查 + JWT 鉴权 (fastapi-login)      │ │
│  └─────────────────────────────────────────────────────────────┘ │
│  ┌──────────────────────┐  ┌──────────────────────────────────┐ │
│  │  Dash Application    │  │  FastAPI V1 API (/api/v1)        │ │
│  │  (app.py)            │  │  - Health Check                  │ │
│  │  - 路由控制          │  │  - Login Logs CRUD               │ │
│  │  - 页面渲染          │  │                                   │ │
│  │  - 回调处理          │  │                                   │ │
│  └──────────┬───────────┘  └──────────────┬───────────────────┘ │
└─────────────┼─────────────────────────────┼─────────────────────┘
              │                             │
┌─────────────▼─────────────────────────────▼─────────────────────┐
│                    Service 层 (业务逻辑)                          │
│              LoginLogsService / SystemService                    │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│                  Models 层 (Peewee ORM)                          │
│           Users / Departments / LoginLogs                        │
│           继承 BaseModel → 关联 db (SQLite/PostgreSQL/MySQL)     │
└──────────────────────────────────────────────────────────────────┘
```

**分层职责**：

| 层级 | 目录 | 职责 |
|------|------|------|
| 入口 | `app.py`, `server.py` | 应用初始化、路由根控制、鉴权中间件 |
| 配置 | `configs/` | 集中管理应用、路由、权限、布局、数据库参数 |
| 视图 | `views/` | 页面 `render()` 函数，返回 Dash 组件树 |
| 组件 | `components/` | 可复用 UI 组件，含内联回调逻辑 |
| 回调 | `callbacks/` | Dash 服务端回调函数，处理交互逻辑 |
| 服务 | `service/` | 业务逻辑封装，连接回调层与模型层 |
| 模型 | `models/` | Peewee ORM 模型，数据库 CRUD 操作 |
| API | `api/` | FastAPI RESTful 接口 |
| 工具 | `utils/`, `tools/` | 加密工具、数据库初始化脚本等 |

---

## 3. 目录结构

```
magic-dash-admin/
├── app.py                    # Dash 应用主入口，定义 layout 与根路由回调
├── server.py                 # FastAPI 服务器初始化、鉴权体系、用户代理对象
├── pyproject.toml            # 项目元数据与依赖声明 (uv 管理)
├── requirements.txt          # 依赖版本约束
├── uv.lock                   # uv 锁文件
│
├── configs/                  # 配置层
│   ├── __init__.py           # 统一导出
│   ├── base_config.py        # 基础配置 (密钥、会话、水印等)
│   ├── router_config.py      # 路由与菜单配置
│   ├── auth_config.py        # 权限角色配置
│   ├── layout_config.py      # 布局与登录页配置
│   └── database_config.py    # 数据库连接配置
│
├── views/                    # 视图层 (页面 render 函数)
│   ├── login.py              # 登录页
│   ├── core_pages/           # 核心业务页面
│   │   ├── __init__.py       # 核心页面骨架渲染
│   │   ├── index.py          # 首页
│   │   ├── login_logs.py     # 登录日志页
│   │   └── demo/             # 演示页面
│   │       ├── page1.py
│   │       ├── sub_menu_page1/2/3.py
│   │       ├── independent_page.py
│   │       ├── independent_page_demo.py
│   │       ├── independent_wildcard_page.py
│   │       ├── independent_wildcard_page_demo.py
│   │       └── url_params_page.py
│   ├── system/               # 系统管理页面
│   │   └── user_management.py
│   └── status_pages/         # 状态码页面
│       ├── _403.py
│       ├── _404.py
│       └── _500.py
│
├── components/               # 可复用组件
│   ├── core_side_menu.py     # 侧边菜单栏
│   ├── header.py             # 页首 (搜索 + 功能图标 + 用户信息)
│   ├── page_content.py       # 页面内容路由分发器
│   ├── personal_info.py      # 个人信息模态框
│   ├── user_manage.py        # 用户管理抽屉
│   ├── department_manage.py  # 部门管理抽屉
│   └── version_changelog_modal.py  # 版本更新日志通知
│
├── callbacks/                # 回调层
│   ├── login_c.py            # 登录回调
│   ├── core_pages_c/         # 核心页面回调
│   │   ├── __init__.py       # 侧边栏、路由、搜索、全屏等核心回调
│   │   ├── login_logs_c.py   # 登录日志回调
│   │   └── page1_c.py        # 演示页回调
│   └── system_c/             # 系统管理回调
│       └── user_management_c.py
│
├── models/                   # 数据模型层
│   ├── __init__.py           # 数据库连接 + BaseModel
│   ├── users.py              # 用户模型
│   ├── departments.py        # 部门模型
│   ├── logs.py               # 登录日志模型
│   └── exceptions.py         # 自定义异常
│
├── service/                  # 服务层
│   ├── login_logs_service.py # 登录日志业务逻辑
│   └── system_service.py     # 系统管理业务逻辑 (待实现)
│
├── api/                      # RESTful API 层
│   └── v1/
│       ├── __init__.py       # V1 子应用注册
│       ├── health.py         # 健康检查接口
│       └── login_logs.py     # 登录日志 CRUD 接口
│
├── utils/                    # 工具模块
│   └── crypto_utils.py       # RSA 加解密工具
│
├── tools/                    # 脚本工具
│   ├── init_db.py            # 数据库初始化 (交互式)
│   ├── generate_rsa_keys.py  # RSA 密钥对生成
│   └── clear_pycache.py      # 清除 __pycache__
│
└── assets/                   # 静态资源
    ├── css/                  # 样式表
    │   ├── base.css          # 全局基础样式
    │   ├── core.css          # 核心页面样式
    │   └── login.css         # 登录页样式
    ├── imgs/                 # 图片资源
    │   ├── login/            # 登录页装饰图
    │   ├── status/           # 状态页插图
    │   ├── logo.svg          # 应用 Logo
    │   └── init_loading.gif  # 初始化加载动画
    ├── js/
    │   └── basic_callbacks.js # 客户端回调 (侧边栏折叠、搜索、密码加密等)
    └── videos/
        └── login-bg.mp4      # 登录页背景视频
```

---

## 4. 核心入口与启动流程

### 4.1 `app.py` — 应用主入口

**核心职责**：定义 Dash 应用 layout 与根路由回调。

```python
# 启动流程：
# 1. 检查 Python 版本 (≥3.8, ≤3.13)
check_python_version(min_version="3.8", max_version="3.13")
# 2. 检查依赖库版本
check_dependencies_version(requirements_file="./requirements.txt")
# 3. 设置 app.layout (lambda 延迟求值)
app.layout = lambda: fuc.FefferyTopProgress([...])
# 4. 注册根路由回调 root_router
# 5. 注册重复登录检测回调 duplicate_login_check
# 6. 开发模式启动: app.run(debug=True, port=8791)
```

**关键函数**：

| 函数 | 说明 |
|------|------|
| `root_router(pathname, trigger)` | 根节点路由控制器，根据 pathname 分发到登录页、核心页面或状态页，同时执行登录校验与权限校验 |
| `duplicate_login_check(n_intervals, pathname)` | 定时轮询检查当前用户 session_token 是否与数据库一致，防止重复登录 |
| `handle_root_router_error(e)` | 根路由回调错误处理，渲染 500 页面 |

**Layout 结构**：

```
FefferyTopProgress (顶部进度条)
├── global-message       # 全局消息提示
├── global-redirect      # 全局重定向
├── global-reload        # 全局页面刷新
├── global-download      # 全局文件下载
├── duplicate-login-check-interval  # 重复登录轮询 (可选)
├── root-url             # URL 监听
└── root-container       # 应用根容器 (动态渲染)
```

### 4.2 `server.py` — 服务器与鉴权

**核心职责**：初始化 FastAPI + Dash 应用、实现鉴权体系、提供请求级用户代理。

**关键类与对象**：

| 类/对象 | 说明 |
|---------|------|
| `AnonymousUser` | 未认证用户的匿名对象，`is_authenticated = False` |
| `User` | fastapi-login 专用用户对象，持有 `id`, `user_name`, `user_role`, `session_token` |
| `CurrentUserProxy` | 请求级当前用户代理，通过 `get_current_request()` 获取当前请求中的用户对象 |
| `RequestProxy` | 类 Flask 的请求代理，提供 `cookies`, `remote_addr`, `user_agent`, `path` 属性 |
| `current_user` | `CurrentUserProxy` 实例，在回调中直接使用 `current_user.user_name` 等 |
| `request` | `RequestProxy` 实例，在回调中直接使用 `request.remote_addr` 等 |
| `manager` | `LoginManager` 实例，管理 JWT 签发与验证 |

**关键函数**：

| 函数 | 说明 |
|------|------|
| `user_loader(user_id)` | fastapi-login 用户加载回调，根据 user_id 查询数据库返回 User 对象 |
| `login_current_user(user, remember)` | 签发 JWT 并设置 Cookie，完成用户登录 |
| `logout_current_user()` | 清除鉴权 Cookie，重置用户状态 |
| `load_auth_and_check_browser(request, call_next)` | HTTP 中间件：浏览器版本检查 + JWT 可选鉴权 |

**中间件流程**：

```
请求进入
  → 浏览器版本检查 (IE 拦截、最低版本限制)
  → 判断是否跳过鉴权 (静态资源、Dash 内部路由)
  → 尝试从 Cookie 解析 JWT 获取用户 (manager.optional)
  → 设置 request.state.current_user
  → 传递给下一处理环节
```

---

## 5. 配置层 (configs/)

所有配置类均使用类属性定义，支持类型注解，统一由 `configs/__init__.py` 导出。

### 5.1 `BaseConfig` — 基础配置

| 属性 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `app_title` | `str` | `"Magic Dash Admin"` | 应用标题 |
| `app_version` | `str` | `"0.1"` | 应用版本号 |
| `enable_version_changelog_modal` | `bool` | `False` | 是否启用版本更新日志通知 |
| `version_changelog_markdown_folder` | `str` | `"changelogs"` | 更新日志 Markdown 文件目录 |
| `app_secret_key` | `str` | `"magic-dash-admin-demo-secret-key"` | JWT 签名密钥 |
| `app_session_cookie_name` | `str` | `"magic_dash_admin_session"` | 会话 Cookie 名称 |
| `login_session_expire_seconds` | `int` | `43200` (12h) | 登录会话有效期 |
| `remember_login_expire_seconds` | `int` | `2592000` (30d) | "记住我"会话有效期 |
| `min_browser_versions` | `List[dict]` | Chrome 88, Firefox 78, Edge 100 | 浏览器最低版本限制 |
| `strict_browser_type_check` | `bool` | `False` | 是否严格限制浏览器类型 |
| `enable_duplicate_login_check` | `bool` | `False` | 是否启用重复登录检测 |
| `duplicate_login_check_interval` | `int` | `10` | 重复登录检测轮询间隔 (秒) |
| `session_token_cookie_name` | `str` | `"session_token"` | 会话 Token Cookie 名称 |
| `enable_fullscreen_watermark` | `bool` | `False` | 是否启用全屏水印 |
| `fullscreen_watermark_generator` | `Callable` | `lambda user: user.user_name` | 水印内容生成函数 |
| `rsa_public_key_path` | `str` | `"./assets/rsa/magic_dash_admin_public_key.pem"` | RSA 公钥路径 |
| `rsa_private_key_path` | `str` | `"./assets/rsa/magic_dash_admin_private_key.pem"` | RSA 私钥路径 |
| `enable_login_captcha` | `bool` | `False` | 是否启用登录滑块验证 |

### 5.2 `RouterConfig` — 路由配置

| 属性 | 说明 |
|------|------|
| `index_pathname` | 首页路径 (`"/index"`) |
| `core_side_menu` | 侧边菜单完整结构 (嵌套字典列表) |
| `wildcard_patterns` | 通配页面正则模式字典 |
| `valid_pathnames` | 有效路径 → 页面标题映射 (含正则 Pattern 键) |
| `independent_core_pathnames` | 独立渲染页面路径列表 |
| `public_pathnames` | 无需登录的公开页面路径 |
| `side_menu_open_keys` | 部分页面需展开的子菜单层级映射 |

### 5.3 `AuthConfig` — 权限配置

| 属性 | 说明 |
|------|------|
| `roles` | 角色定义字典，含 `admin` (系统管理员) 和 `normal` (常规用户) |
| `normal_role` | 常规用户角色标识 |
| `admin_role` | 管理员角色标识 |
| `pathname_access_rules` | 各角色页面访问规则：`all` (全部可访问)、`include` (仅指定页面)、`exclude` (排除指定页面) |

### 5.4 `LayoutConfig` — 布局配置

| 属性 | 说明 |
|------|------|
| `logo` | 应用 Logo 路径 |
| `core_side_width` | 侧边栏宽度 (280px) |
| `core_layout_type` | 核心页面布局类型：`"single"` (单页面) 或 `"tabs"` (多标签页) |
| `show_core_page_search` | 是否显示页面搜索框 |

### 5.5 `LoginConfig` — 登录页配置

| 属性 | 说明 |
|------|------|
| `login_page_style` | 登录页布局风格：`"center"` (居中) 或 `"right"` (左右分割) |
| `login_content_type` | 背景内容类型：`"image"` 或 `"video"` |
| `login_bg_image` | 背景图片路径 |
| `login_bg_video` | 背景视频路径 |

### 5.6 `DatabaseConfig` — 数据库配置

| 属性 | 说明 |
|------|------|
| `database_type` | 数据库类型：`"sqlite"` / `"postgresql"` / `"mysql"` |
| `postgresql_config` | PostgreSQL 连接参数 |
| `mysql_config` | MySQL 连接参数 |

---

## 6. 服务端与鉴权 (server.py)

### 鉴权流程

```
用户访问页面
  → load_auth_and_check_browser 中间件
    → 浏览器版本检查
    → 跳过静态资源/Dash内部路由
    → manager.optional(request) 尝试从 Cookie 解析 JWT
    → 设置 request.state.current_user
  → root_router 回调
    → current_user.is_authenticated 检查
    → 未登录 → 重定向到 /login
    → 已登录 → 权限校验 → 渲染页面
```

### 登录流程

```
用户提交登录表单
  → 客户端 RSA-OAEP 加密密码 (basic_callbacks.js)
  → 服务端 decrypt_password() 解密
  → Users.get_user_by_name() 查询用户
  → Users.check_user_password() 校验密码
  → 更新 session_token
  → login_current_user() 签发 JWT Cookie
  → 记录登录日志
  → 重定向到首页
```

---

## 7. 视图层 (views/)

每个视图模块提供 `render()` 函数，返回 Dash 组件树。视图通过 `import callbacks.xxx` 语句触发对应回调模块的注册。

### 7.1 登录页 (`views/login.py`)

- `render()` — 根据 `LoginConfig.login_page_style` 选择布局
- `basic_login_layout()` — 左右分割布局 (左侧背景 + 右侧表单)
- `center_login_layout()` — 居中卡片布局
- `get_login_form_content()` — 构建登录表单 (用户名、密码、滑块验证、记住我)
- `get_background_decorations()` — 构建浮动装饰图片 (FefferyMotion 动画)
- `get_background_video()` — 构建背景视频

### 7.2 核心页面骨架 (`views/core_pages/__init__.py`)

`render(current_user_access_rule, current_pathname)` 渲染核心页面框架：

```
核心页面骨架
├── dcc.Store (core-page-config)        # 布局参数
├── dcc.Location (core-url)             # 核心页面路由
├── dcc.Location (core-silently-update) # 静默路径更新
├── FefferyKeyPress (ctrl+k)            # 快捷键
├── FefferyFullscreen                   # 全屏切换
├── personal_info.render()              # 个人信息模态框
├── user_manage.render()                # 用户管理抽屉 (仅管理员)
├── department_manage.render()          # 部门管理抽屉 (仅管理员)
├── version_changelog_modal.render()    # 版本更新日志
├── 页首 (logo + 标题 + 折叠按钮 + header)
└── 主体区域
    ├── 侧边菜单栏 (core_side_menu)
    └── 内容区域
        ├── 单页面模式: AntdSkeleton > div#core-container
        └── 多标签页模式: AntdTabs#core-container
```

**独立渲染页面**：当 `current_pathname` 匹配 `independent_core_pathnames` 时，直接返回独立页面内容（无侧边栏/页首框架）。

### 7.3 页面内容路由 (`components/page_content.py`)

`render(pathname, current_url)` — 根据 pathname 分发到具体子页面的 `render()` 函数：

| pathname | 渲染模块 |
|----------|----------|
| `/` | `views.core_pages.index` |
| `/core/page1` | `views.core_pages.demo.page1` |
| `/core/sub-menu-page1/2/3` | `views.core_pages.demo.sub_menu_pageX` |
| `/core/independent-page` | `views.core_pages.demo.independent_page` |
| `/core/independent-wildcard-page` | `views.core_pages.demo.independent_wildcard_page` |
| `/core/url-params-page` | `views.core_pages.demo.url_params_page` |
| `/system/user_management` | `views.system.user_management` |
| `/system/login-logs` | `views.core_pages.login_logs` |

### 7.4 状态页面 (`views/status_pages/`)

| 模块 | 函数 | 说明 |
|------|------|------|
| `_403.py` | `render()` | 权限不足页面 |
| `_404.py` | `render()` | 页面不存在 |
| `_500.py` | `render(e)` | 系统内部错误，显示错误堆栈 |

---

## 8. 组件层 (components/)

组件模块提供 `render()` 函数返回 Dash 组件，部分组件内含回调逻辑。

### 8.1 `core_side_menu.py` — 侧边菜单栏

- `render(current_user_access_rule)` — 根据权限规则过滤菜单项，使用 `TreeManager.delete_node()` 移除无权限菜单
- 组件：`AntdAffix` + `FefferyDiv` (自定义滚动条) + `AntdMenu`

### 8.2 `header.py` — 页首

- `render(current_user_access_rule)` — 渲染页面搜索框 + 功能图标 + 用户信息
- `get_page_search_options(current_user_access_rule)` — 根据权限生成搜索选项
- 功能：全屏切换、页面重载、用户下拉菜单 (个人信息/用户管理/部门管理/退出登录)

### 8.3 `personal_info.py` — 个人信息模态框

- `render()` — 返回 `AntdModal`
- 回调 `render_personal_info_modal` — 打开时加载当前用户信息
- 回调 `handle_personal_info_update` — 处理用户名/密码更新

### 8.4 `user_manage.py` — 用户管理抽屉

- `render()` — 返回 `AntdDrawer`
- `refresh_user_manage_table_data()` — 刷新用户表格数据
- 回调 `render_user_manage_drawer` — 打开时加载用户列表
- 回调 `open_add_user_modal` — 打开新增用户模态框
- 回调 `handle_add_user` — 处理新增用户
- 回调 `handle_user_delete` — 处理删除用户

### 8.5 `department_manage.py` — 部门管理抽屉

- `render()` — 返回 `AntdDrawer`
- `update_department_manage_drawer_content()` — 更新部门管理内容
- 回调 `render_department_manage_drawer` — 打开时加载部门树
- 回调 `open_add_department_modal` — 新增部门
- 回调 `handle_add_department` — 处理新增部门
- 回调 `open_delete_department_modal` — 部门人员调整/删除部门
- 回调 `handle_alter_members` — 处理部门人员调整 (AntdTransfer 穿梭框)
- 回调 `handle_delete_department` — 处理删除部门 (递归删除子部门)

### 8.6 `version_changelog_modal.py` — 版本更新日志

- `render()` — 条件渲染版本更新日志模态框
- 回调 `handle_version_changelog_visible` — 判断是否显示 (localStorage 记录已读版本)
- 回调 `update_version_changelog_viewed_version` — 点击"已阅"后更新记录

---

## 9. 回调层 (callbacks/)

### 9.1 `login_c.py` — 登录回调

| 回调 | 触发 | 说明 |
|------|------|------|
| 客户端回调 `encryptPassword` | 密码输入变化 | 使用 Web Crypto API RSA-OAEP 加密密码 |
| `handle_login` | 登录按钮点击 / 密码回车提交 | 解密密码 → 校验用户名/密码 → 登录/记录日志 |

### 9.2 `core_pages_c/__init__.py` — 核心页面回调

| 回调 | 触发 | 说明 |
|------|------|------|
| 客户端 `handleSideCollapse` | 侧边栏折叠按钮 | 控制侧边栏展开/收起 |
| 客户端 `handleCorePageSearch` | 搜索框选择 | 跳转到选中页面 |
| 客户端 `handleCorePageSearchFocus` | Ctrl+K | 聚焦搜索框 |
| `open_user_manage_drawer` | 用户下拉菜单 | 打开个人信息/用户管理/部门管理面板 |
| `core_router` | URL 变化 / 标签页切换 | 核心页面路由控制，分发页面内容，同步侧边菜单 |
| 客户端 `handleCoreTabsClose` | 标签页关闭/右键菜单 | 处理多标签页关闭操作 |
| 客户端 `handleCoreFullscreenToggle` | 全屏按钮 | 全屏切换 |

**`core_router` 是最核心的回调**，它处理：
- 单页面模式：直接渲染 `page_content.render()` 到 `core-container.children`
- 多标签页模式：使用 `Patch` 增量更新标签页 `items`，管理标签页生命周期

### 9.3 `core_pages_c/login_logs_c.py` — 登录日志回调

| 回调 | 说明 |
|------|------|
| `handle_login_logs_table_data_load` | 服务端分页数据加载 |
| `handle_login_logs_refresh_delete_truncate` | 刷新/删除/清空操作 |
| `handle_login_logs_export_data` | 导出 CSV 文件 |

### 9.4 `core_pages_c/page1_c.py` — 演示页回调

| 回调 | 说明 |
|------|------|
| `page1_callback_demo` | 按钮点击计数演示 |

---

## 10. 数据模型层 (models/)

### 10.1 数据库连接 (`models/__init__.py`)

- `get_db()` — 根据 `DatabaseConfig.database_type` 创建对应的数据库连接对象
  - SQLite: `SqliteDatabase("magic_dash_admin.db")`
  - PostgreSQL: `PooledPostgresqlDatabase` (连接池，最大 32 连接)
  - MySQL: `PooledMySQLDatabase` (连接池，最大 32 连接)
- `BaseModel` — 所有模型的基类，关联 `db` 数据库对象

### 10.2 `Users` — 用户模型

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `user_id` | `CharField` | 主键 | 用户 ID |
| `user_name` | `CharField` | 唯一 | 用户名 |
| `password_hash` | `CharField` | — | 密码散列值 (Werkzeug) |
| `user_role` | `CharField` | 默认 `"normal"` | 用户角色 |
| `department_id` | `CharField` | 允许空 | 所属部门 ID |
| `session_token` | `CharField` | 允许空 | 最近登录会话 Token |
| `other_info` | `JSONField` | 允许空 | 其他辅助信息 |

**类方法**：

| 方法 | 说明 |
|------|------|
| `get_user(user_id)` | 根据 ID 查询用户 |
| `get_user_by_name(user_name)` | 根据用户名查询用户 |
| `get_users_by_department_id(department_id)` | 根据部门 ID 查询用户列表 |
| `get_all_users(with_department_name)` | 获取所有用户，可选关联部门名称 |
| `check_user_password(user_id, password)` | 校验密码 (Werkzeug check_password_hash) |
| `add_user(...)` | 添加用户 (含完整性/重复性校验) |
| `delete_user(user_id)` | 删除用户 |
| `truncate_users(execute)` | 清空用户表 (需 execute=True) |
| `update_user(user_id, **kwargs)` | 更新用户信息 |
| `alter_department_members(department_id, origin_user_ids, target_user_ids)` | 批量调整用户所属部门 |

### 10.3 `Departments` — 部门模型

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `department_id` | `CharField` | 主键 | 部门 ID |
| `department_name` | `CharField` | 唯一 | 部门名称 |
| `parent_department_id` | `CharField` | 允许空 | 上级部门 ID |
| `other_info` | `JSONField` | 允许空 | 其他辅助信息 |

**类方法**：

| 方法 | 说明 |
|------|------|
| `get_department(department_id)` | 根据 ID 查询部门 |
| `get_children_departments(department_id)` | 查询子部门 |
| `get_department_by_name(department_name)` | 根据名称查询部门 |
| `get_all_departments()` | 获取所有部门 |
| `add_department(...)` | 添加部门 |
| `delete_department(department_id)` | 删除部门 (递归删除所有后代部门) |
| `truncate_departments(execute)` | 清空部门表 |
| `update_department(department_id, **kwargs)` | 更新部门信息 |

### 10.4 `LoginLogs` — 登录日志模型

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | `AutoField` | 主键自增 | 记录 ID |
| `user_name` | `CharField` | — | 登录用户名 |
| `user_id` | `CharField` | 允许空 | 登录用户 ID |
| `ip` | `CharField` | — | IP 地址 |
| `browser` | `CharField` | 允许空 | 浏览器信息 |
| `os` | `CharField` | 允许空 | 操作系统信息 |
| `status` | `CharField` | — | 登录状态 |
| `login_datetime` | `DateTimeField` | — | 登录时间 |

**类方法**：`get_count()`, `get_logs(...)`, `add_log(...)`, `delete_logs(log_ids)`, `truncate_logs()`

### 10.5 `exceptions.py` — 自定义异常

| 异常类 | 说明 |
|--------|------|
| `InvalidUserError` | 非法用户信息 |
| `ExistingUserError` | 用户信息已存在 |
| `InvalidDepartmentError` | 非法部门信息 |
| `ExistingDepartmentError` | 部门信息已存在 |

---

## 11. 服务层 (service/)

### 11.1 `LoginLogsService` — 登录日志服务

| 方法 | 说明 |
|------|------|
| `get_table_data(pagination, sorter, _filter)` | 获取分页表格数据 |
| `_build_query_condition(sorter, _filter)` | 构建查询条件 (私有) |
| `_format_table_data(login_logs)` | 格式化表格数据，添加状态标签颜色 (私有) |
| `delete_logs(log_ids)` | 删除指定日志 |
| `truncate_logs()` | 清空日志 |
| `get_total_count()` | 获取记录总数 |
| `get_all_logs()` | 获取全部日志 |

### 11.2 `SystemService` — 系统管理服务 (待实现)

当前仅有 `get_user_list()` 骨架方法。

---

## 12. API 层 (api/)

基于 FastAPI 的 RESTful API，挂载在 `/api/v1` 路径下。

### 12.1 V1 子应用 (`api/v1/__init__.py`)

- 创建 `FastAPIOffline` 子应用实例
- 注册 `health.router` 和 `login_logs.router`
- API 文档地址：`/api/v1/docs`

### 12.2 健康检查 (`api/v1/health.py`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/` | 健康检查，返回状态、应用名、当前时间 |
| GET | `/ping` | Ping 接口，返回 `{"message": "pong"}` |

### 12.3 登录日志 (`api/v1/login_logs.py`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/` | 获取登录日志列表 (支持分页、排序、筛选) |
| GET | `/count` | 获取记录总数 |
| GET | `/all` | 获取全部记录 (不分页) |
| DELETE | `/` | 删除指定记录 (log_ids 逗号分隔) |
| DELETE | `/truncate` | 清空全部记录 |

**Pydantic 模型**：`PaginationModel`, `SorterModel`, `FilterModel`, `TableDataRequest`, `LoginLogResponse`, `TableDataResponse`

---

## 13. 工具与辅助模块

### 13.1 `utils/crypto_utils.py` — RSA 加解密

| 对象/函数 | 说明 |
|-----------|------|
| `rsa_public_key` | 模块级变量，RSA 公钥 PEM 字符串 |
| `private_key` | 模块级变量，RSA 私钥对象 |
| `decrypt_password(encrypted_base64)` | 使用 RSA-OAEP (SHA-256) 解密 Base64 编码的加密密码 |

**加密流程**：前端 Web Crypto API (`encryptPassword`) 使用公钥加密 → 后端 `decrypt_password()` 使用私钥解密。

### 13.2 `tools/init_db.py` — 数据库初始化

交互式数据库初始化脚本，使用 `questionary` + `rich` 提供友好的命令行交互：

1. 检查/生成 RSA 密钥对
2. 检查部门表状态，询问是否重置
3. 检查用户表状态，询问是否重置并初始化管理员
4. 默认管理员：用户名 `admin`，密码 `admin123`

### 13.3 `tools/generate_rsa_keys.py` — RSA 密钥对生成

- `generate_rsa_key_pair()` — 生成 2048 位 RSA 密钥对，保存为 PEM 文件
- `check_rsa_keys_exist()` — 检查密钥文件是否已存在

### 13.4 `tools/clear_pycache.py` — 缓存清理

- `clear_pycache()` — 递归删除项目下所有 `__pycache__` 目录

---

## 14. 前端资源 (assets/)

### 14.1 CSS

| 文件 | 说明 |
|------|------|
| `base.css` | 全局基础样式：Dash 加载动画、滚动条美化、辅助文字样式 |
| `core.css` | 核心页面样式：侧边菜单选中态、前缀竖线、字体大小 |
| `login.css` | 登录页样式：左右分割布局背景、右侧点阵背景 |

### 14.2 JavaScript (`assets/js/basic_callbacks.js`)

Dash 客户端回调命名空间 `clientside_basic`：

| 函数 | 说明 |
|------|------|
| `handleSideCollapse` | 侧边栏展开/收起切换 |
| `handleCorePageSearch` | 页面搜索选择跳转 |
| `handleCorePageSearchFocus` | Ctrl+K 聚焦搜索框 |
| `handleCoreTabsClose` | 多标签页关闭/右键菜单操作 |
| `handleCoreFullscreenToggle` | 全屏切换 |
| `encryptPassword` | RSA-OAEP 加密密码 (Web Crypto API) |

---

## 15. 依赖关系总览

### 15.1 Python 依赖

| 依赖 | 版本约束 | 用途 |
|------|----------|------|
| `dash[fastapi]` | ≥4.2.0rc3, <5.0.0 | 核心框架，FastAPI 后端支持 |
| `fastapi-login` | ≥1.10.3 | JWT Cookie 鉴权 |
| `fastapi-offline` | ≥1.7.6 | 离线 FastAPI 文档 |
| `feffery-antd-components` | ≥0.4.4, <0.5.0 | Ant Design 组件库 |
| `feffery-dash-utils` | ≥0.2.6 | 工具函数 (样式、树操作、版本检查) |
| `feffery-markdown-components` | ≥0.4.3 | Markdown 渲染组件 |
| `feffery-utils-components` | ≥0.3.6, <0.4.0 | 工具组件 (进度条、快捷键、全屏等) |
| `peewee` | ≥4.0.0 | ORM 框架 |
| `psycopg2-binary` | ≥2.9.12 | PostgreSQL 驱动 |
| `cryptography` | ≥48.0.0 | RSA 加解密 |
| `werkzeug` | ≥3.1.8 | 密码散列 |
| `user-agents` | ≥2.2.0 | 浏览器/User-Agent 解析 |
| `yarl` | ≥1.24.2 | URL 解析 |
| `questionary` | ≥2.1.1 | 交互式命令行 |
| `rich` | ≥15.0.0 | 终端美化输出 |

### 15.2 模块间依赖关系

```
app.py
  ├── server.py
  │   ├── models.users
  │   ├── configs (BaseConfig)
  │   ├── api.v1
  │   │   └── service.login_logs_service
  │   │       └── models.logs
  │   └── fastapi-login
  ├── models.users
  ├── views (core_pages, login, status_pages)
  │   ├── components (core_side_menu, header, page_content, ...)
  │   │   ├── configs
  │   │   ├── models
  │   │   └── server (current_user)
  │   └── callbacks (login_c, core_pages_c, ...)
  │       ├── server (app, current_user, request)
  │       ├── models
  │       ├── service
  │       └── utils.crypto_utils
  └── configs (BaseConfig, RouterConfig, AuthConfig)
```

---

## 16. 项目运行方式

### 16.1 环境准备

```bash
# 安装 uv (Python 包管理器)
# 参考: https://github.com/astral-sh/uv

# 安装项目依赖
uv sync
```

### 16.2 数据库初始化

```bash
# 交互式初始化数据库 (创建表、生成 RSA 密钥、创建管理员)
uv run python tools/init_db.py
```

初始化后默认管理员账号：
- 用户名：`admin`
- 密码：`admin123`

### 16.3 启动应用

```bash
# 开发模式 (调试)
uv run python app.py
# 默认端口: 8791

# 生产模式 (推荐 gunicorn)
# gunicorn server:fastapi_app -b 0.0.0.0:8791
```

### 16.4 访问地址

| 地址 | 说明 |
|------|------|
| `http://localhost:8791/` | 应用首页 |
| `http://localhost:8791/login` | 登录页 |
| `http://localhost:8791/api/v1/docs` | API 文档 |

### 16.5 辅助脚本

```bash
# 单独生成 RSA 密钥对
uv run python tools/generate_rsa_keys.py

# 清除 __pycache__
uv run python tools/clear_pycache.py
```

---

## 17. 路由与权限体系

### 17.1 路由层级

```
/ (根路由, app.py: root_router)
├── /login          → 登录页 (公开)
├── /logout         → 登出 (公开)
├── /403-demo       → 403 演示 (公开)
├── /404-demo       → 404 演示 (公开)
├── /500-demo       → 500 演示 (公开)
└── [需登录] 核心页面 (views/core_pages/__init__.py: render)
    ├── /           → 首页
    ├── /index      → 首页 (别名)
    ├── /system/user_management → 用户管理
    ├── /system/login-logs        → 登录日志
    ├── /core/page1             → 主要页面1
    ├── /core/sub-menu-page1/2/3 → 子菜单演示
    ├── /core/independent-page   → 独立页面入口
    ├── /core/independent-page/demo → 独立页面 (独立渲染)
    ├── /core/independent-wildcard-page → 通配页面入口
    ├── /core/independent-wildcard-page/demo/* → 通配页面 (独立渲染)
    └── /core/url-params-page    → URL 参数示例
```

### 17.2 权限控制

权限规则定义在 `AuthConfig.pathname_access_rules`：

| 规则类型 | 说明 | 示例 |
|----------|------|------|
| `all` | 可访问全部页面 | admin 角色 |
| `include` | 仅可访问指定页面 (首页自动纳入) | — |
| `exclude` | 不可访问指定页面 | normal 角色禁止访问 `/system/login-logs` |

**权限检查流程** (在 `root_router` 中执行)：

1. 获取当前用户角色对应的访问规则
2. 检查通配模式匹配
3. 根据规则类型 (`include`/`exclude`) 判断是否允许访问
4. 首页 (`/` 和 `index_pathname`) 不受权限控制
5. 无权限 → 重定向到 `/403-demo`

侧边菜单也会根据权限规则过滤，使用 `TreeManager.delete_node()` 移除无权限菜单项。

---

## 18. 关键设计模式与约定

### 18.1 页面开发模式

新增页面遵循以下步骤：

1. 在 `views/` 下创建页面模块，提供 `render()` 函数
2. 在 `callbacks/` 下创建对应回调模块 (如需要)
3. 在页面模块中 `import callbacks.xxx` 触发回调注册
4. 在 `RouterConfig` 中注册路由 (valid_pathnames, core_side_menu)
5. 在 `page_content.py` 中添加路由分发逻辑
6. 在 `AuthConfig` 中配置权限规则

### 18.2 组件开发模式

- 组件提供 `render()` 函数返回 Dash 组件
- 回调逻辑可直接写在组件模块内 (如 `personal_info.py`, `user_manage.py`)
- 复杂组件可拆分为多个子模块

### 18.3 命名约定

| 类型 | 约定 | 示例 |
|------|------|------|
| 回调模块 | `<功能>_c.py` | `page1_c.py`, `login_logs_c.py` |
| 配置模块 | `<功能>_config.py` | `base_config.py`, `auth_config.py` |
| 配置类 | PascalCase | `BaseConfig`, `RouterConfig` |
| 组件 ID | kebab-case | `core-side-menu`, `login-button` |
| 页面视图 | 小写+下划线 | `login_logs.py`, `user_management.py` |

### 18.4 数据库操作模式

- 所有模型方法使用 `with db.connection_context()` 确保连接可用
- 写操作使用 `with db.atomic()` 保证事务性
- 查询方法返回模型实例或字典列表 (`.dicts()`)
- 错误处理使用自定义异常 (`InvalidUserError`, `ExistingUserError` 等)

### 18.5 全局组件模式

应用 layout 中定义了多个全局组件，可在任何回调中通过 `set_props()` 操作：

| 组件 ID | 用途 | 操作方式 |
|---------|------|----------|
| `global-message` | 全局消息提示 | `set_props("global-message", {"children": fac.AntdMessage(...)})` |
| `global-redirect` | 全局重定向 | `set_props("global-redirect", {"children": dcc.Location(pathname=...)})` |
| `global-reload` | 全局刷新 | `set_props("global-reload", {"reload": True})` |
| `global-download` | 全局下载 | `set_props("global-download", {"data": dcc.send_bytes(...)})` |

### 18.6 客户端回调 vs 服务端回调

- **客户端回调** (`app.clientside_callback`)：纯 UI 交互逻辑，不涉及服务端数据，如侧边栏折叠、搜索跳转、密码加密
- **服务端回调** (`@app.callback`)：涉及数据库操作、业务逻辑，如登录验证、数据加载

### 18.7 代码注释规范

- 所有注释使用中文
- 代码文件顶部包含模块说明
- 函数/方法包含 docstring 文档字符串
- 复杂逻辑添加行内注释
