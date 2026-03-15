# 多语言功能说明 (Internationalization Guide)

## 概述

云墨笔记现已支持多语言界面，目前支持以下语言：
- 简体中文 (zh-CN)
- 繁體中文 - 台湾 (zh-TW)
- 粵語 - 香港 (zh-HK)
- English - US (en-US)
- English - UK (en-UK)

## 文件结构

```
src/
├── Lang/                    # 语言文件目录
│   ├── zh-CN.json          # 简体中文
│   ├── zh-TW.json          # 繁体中文（台湾）
│   ├── zh-HK.json          # 粤语（香港）
│   ├── en-US.json          # 美式英语
│   └── en-UK.json          # 英式英语
├── language_manager.py      # 语言管理器模块
└── main.py                  # 主程序
```

## 使用方法

### 1. 切换语言

在应用程序中：
1. 点击菜单栏的 `插件 (&P)` 
2. 选择 `语言 (&L)` 菜单
3. 选择你想要的语言
4. 根据提示重启应用程序以完全生效

### 2. 配置文件语言

也可以在 `config.json` 中设置默认语言：

```json
{
    "theme": "default",
    "language": "zh-CN",  // 在这里设置语言
    ...
}
```

### 3. 在代码中使用翻译

语言管理器提供了多种方式来获取翻译文本：

```python
from language_manager import get_language_manager, t

# 方法 1: 使用全局函数
text = t('app_name')  # 返回：云墨笔记

# 方法 2: 使用嵌套键
text = t('menus', 'file')  # 返回：文件 (&F)

# 方法 3: 使用语言管理器实例
lang_mgr = get_language_manager()
text = lang_mgr.t('file_menu', 'new')  # 返回：新建 (&N)

# 方法 4: 带占位符的翻译
text = t('status_bar', 'line_col', line=10, col=20)  
# 返回：行：10, 列：20
```

## 添加新语言

要添加新的语言支持：

1. 在 `src/Lang/` 目录下创建新的 JSON 文件，如 `fr-FR.json`
2. 复制现有语言文件的结构
3. 翻译所有文本
4. 在 `language_manager.py` 的 `SUPPORTED_LANGUAGES` 字典中添加新语言

示例：

```python
SUPPORTED_LANGUAGES = {
    'zh-CN': '简体中文',
    'zh-TW': '繁體中文 (台灣)',
    'zh-HK': '粵語 (香港)',
    'en-US': 'English (US)',
    'en-UK': 'English (UK)',
    'fr-FR': 'Français'  # 添加法语
}
```

## 语言文件结构

语言文件采用 JSON 格式，包含以下主要部分：

- `app_name`: 应用程序名称
- `window_title`: 窗口标题
- `menus`: 菜单名称
- `file_menu`, `edit_menu`, etc.: 各菜单项
- `toolbar`: 工具栏按钮
- `status_bar`: 状态栏信息
- `dialogs`: 对话框文本
- `messages`: 消息提示
- `file_filters`: 文件过滤器描述

## 注意事项

1. 切换语言后需要重启应用程序才能完全生效
2. 语言文件必须使用 UTF-8 编码
3. 保持 JSON 格式正确，避免语法错误
4. 某些文本包含快捷键标记（如 `(&F)`），翻译时需保留

## 技术实现

多语言功能通过以下组件实现：

1. **LanguageManager 类**: 管理语言加载和切换
2. **全局辅助函数**: 方便在任何地方获取翻译
3. **语言文件**: JSON 格式的翻译文本存储
4. **配置集成**: 语言设置保存在 config.json 中

## 开发者接口

### LanguageManager 类方法

- `get_available_languages()`: 获取所有可用语言
- `load_language(language_code)`: 加载指定语言
- `change_language(language_code)`: 切换语言
- `t(*keys, **kwargs)`: 获取翻译文本
- `format_text(text, **kwargs)`: 格式化文本（替换占位符）

### 全局函数

- `get_language_manager()`: 获取全局语言管理器实例
- `init_language_manager(default_lang)`: 初始化语言管理器
- `t(*keys, **kwargs)`: 便捷翻译函数

## 测试

运行测试脚本验证多语言功能：

```bash
python Test_i18n.py
```

这将测试所有语言的加载和切换功能。
