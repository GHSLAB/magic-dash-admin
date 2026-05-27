---
name: "add-magic-dash-page"
description: "用于在 Magic Dash Admin 项目中添加新页面。当用户请求添加新页面、新模块视图或新功能页面时调用此 skill。"
---

# 添加 Magic Dash 页面 Skill

本 skill 专门用于在 Magic Dash Admin 项目中按照模块化标准添加新的功能页面。

## 执行步骤

当用户请求添加新页面时，请收集或推断以下信息：
1. `<module>`: 模块名称（英文，如 `core`, `system` 等）
2. `<page_name>`: 页面名称（英文，使用小写字母和下划线，如 `user_list`）
3. `<page_title>`: 页面标题（中文，如 `用户管理`）

确认信息后，请严格按以下步骤执行代码的创建和修改：

### 1. 创建页面视图文件
- **路径**：`views/<module>/<page_name>.py`
- **内容要求**：
  - 如果 `<module>` 目录不存在，请先创建该目录及 `__init__.py`。
  - 文件中需提供 `render()` 函数，并返回该页面的 Dash/Feffery 组件布局（通常返回 `fac.AntdAlert` 或实际布局组件）。

### 2. 创建回调函数文件
- **路径**：`callbacks/<module>_c/<page_name>_c.py`
- **内容要求**：
  - 如果 `<module>_c` 目录不存在，请先创建它及其 `__init__.py`。
  - 文件中包含与该页面相关的所有 Dash 回调函数（如 `@app.callback` 逻辑）。

### 3. 创建/更新服务层文件
- **路径**：`service/<module>_service.py`
- **内容要求**：
  - 将与页面相关的业务逻辑、数据库交互、数据处理等功能函数拆分到此处。

### 4. 更新路由配置
- **文件**：`configs/router_config.py`
- **操作要求**：
  - 在 `RouterConfig.core_side_menu` 中找到或创建对应的 `ItemGroup` / `SubMenu`，并添加该页面的菜单项（`Item` 组件）。注意配置 `key`, `title`, `href`。
  - 在 `RouterConfig.valid_pathnames` 字典中添加路径映射：`"/<module>/<page_name>": "<page_title>"`。

### 5. 更新页面渲染逻辑
- **文件**：`components/page_content.py`
- **操作要求**：
  - 顶部按需导入新页面模块：`from views.<module> import <page_name>`。
  - 在 `render` 函数的 `if/elif` 分支中补充对应的渲染逻辑：
    ```python
    elif pathname == "/<module>/<page_name>":
        page_content = <page_name>.render()
    ```

## 注意事项
- 所有 Python 文件命名必须使用下划线命名法（snake_case）。
- 严格遵循项目的代码规范：添加中文注释、提供 docstring。
- 操作前应先使用 Read 工具确认目标文件（如 `router_config.py` 和 `page_content.py`）的现有结构，再通过 SearchReplace 准确插入代码。
