---
alwaysApply: true
---
# Magic Dash Admin 项目级规则

## 环境配置

### 1. Python 环境
- **包管理器**: 使用 `uv` 管理 Python 依赖
- **运行命令**: `uv run python <script>` 或 `uv run app.py`
- **安装依赖**: `uv sync` 或 `uv pip install <package>`

### 2. 命令行环境
- **Shell 类型**: PowerShell（Windows）
- **工作目录**: `d:\GHSLAB\magic-dash-admin`

### 3. 代码规范

#### 注释要求
- **所有注释必须使用中文**
- 代码文件顶部应包含模块说明
- 函数/方法需要包含 docstring 文档字符串
- 复杂逻辑应添加行内注释说明
- 不要删除来的注释，保留注释说明

#### 示例
```python
# 模块说明：用户管理相关功能

def get_user(user_id: str):
    """根据用户ID获取用户信息

    Args:
        user_id: 用户唯一标识

    Returns:
        User: 用户对象，未找到返回 None
    """
    # 查找数据库中匹配的用户
    user = db.query(User).filter(User.id == user_id).first()
    return user
```

#### 文件命名
- Python 模块/包名使用小写字母和下划线
- 回调模块命名: `<功能>_c.py`（如 `page1_c.py`）
- 配置模块命名: `<功能>_config.py`

#### 导入顺序
1. 标准库
2. 第三方库
3. 本地应用模块
4. 每个分组间用空行分隔

#### Dash/Feffery 组件使用
- 优先使用 `feffery_antd_components` (fac) 组件库
- 使用 `feffery_utils_components` (fuc) 工具组件
- 使用 `feffery_dash_utils.style_utils.style` 设置内联样式

## 项目结构约定

### views/ - 页面视图层
- 每个页面模块提供 `render()` 函数
- 页面文件放在对应功能目录下
- 回调逻辑放在 `callbacks/` 目录

### components/ - 可复用组件
- 组件提供 `render()` 函数返回 Dash 组件
- 复杂组件可拆分为多个子模块

### configs/ - 配置层
- 配置文件使用类封装（PascalCase）
- 配置参数使用类型注解
- 敏感配置通过环境变量或独立文件管理

### models/ - 数据模型
- 使用类封装数据访问逻辑
- 提供静态方法进行数据库操作
- 错误处理返回自定义异常

## Git 提交规范

```
<类型>(<范围>): <简短描述>

可选的详细说明
```

**类型**:
- `feat`: 新功能
- `fix`: 修复 bug
- `style`: 代码格式调整
- `refactor`: 重构
- `docs`: 文档更新
- `chore`: 构建/工具变更

## 测试验证

修改代码后应验证:
1. `uv run python -c "import <模块>"` - 模块导入检查
2. `uv run app.py` - 应用启动检查
3. 检查关键页面是否正常渲染