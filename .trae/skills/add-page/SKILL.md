---
name: "addpage"
description: "用于在项目中快速添加新页面。当用户需要创建新功能页面、侧边栏菜单项及其配套的回调逻辑时，应调用此 skill。"
---

# Add Page Skill

此 skill 封装了向 Dash 管理系统中添加新页面的标准流程。它会自动执行以下操作：
1. 在 `views/` 目录下生成页面布局文件。
2. 在 `callbacks/` 目录下生成页面对应的回调文件。
3. 在 `configs/router_config.py` 中注册页面路由和侧边栏菜单。
4. 在 `callbacks/core_pages_c/__init__.py` 中添加页面引用和路由逻辑。

## 使用方法

### 通过命令行调用 (推荐)
直接在终端中运行以下命令（路径相对于项目根目录）：

```bash
uv run python .trae/skills/add-page/add_page.py --name <页面名称> --title <页面标题> --describe <页面描述> --url <访问路径> --folder <子目录> --template <模板名称>
```

### 参数说明
- `--name`: (必填) 页面文件名称（建议使用蛇形命名，如 `data_analysis`）。
- `--title`: 页面显示的标题。如果不提供，默认同 `--name`。
- `--describe`: 页面的详细描述，会出现在生成的注释和提示信息中。
- `--url`: 页面的访问路径（如 `/core/analysis`）。如果不提供，会根据 `--name` 自动生成。
- `--folder`: 存放页面的子目录（默认为 `pages`）。
- `--template`: 使用的页面模板。可选值：`default` (默认), `simple`。

### 示例
添加一个名为 `user_profile` 的页面：
```bash
uv run python .trae/skills/add-page/add_page.py --name user_profile --title "用户中心" --describe "管理用户个人信息" --folder pages
```

## 注意事项
- **代码规范**: 自动生成的 ID 会遵循 `{page_name}-{功能}-类型` 的命名规范。
- **回调关联**: 生成的视图文件会自动导入对应的回调文件，确保交互逻辑生效。
- **路由逻辑**: 路由代码会自动插入到 `core_router` 函数的 `### NEW_PAGE_TARGET` 标记位。
