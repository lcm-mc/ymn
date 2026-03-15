# 多语言功能快速参考

## 立即使用

### 在应用程序中切换语言
1. 运行 `python src/main.py` 启动应用
2. 点击菜单栏 `插件 (&P)` → `语言 (&L)`
3. 选择你想要的语言
4. 重启应用以完全生效

### 设置默认语言
编辑 `config.json`，添加或修改：
```json
{
    "language": "en-US"  // 或其他语言代码
}
```

## 支持的语言

| 语言代码 | 语言名称 | 显示名称 |
|---------|---------|---------|
| zh-CN | 简体中文 | 简体中文 |
| zh-TW | 繁體中文（台湾）| 繁體中文 (台灣) |
| zh-HK | 粤语（香港）| 粵語 (香港) |
| en-US | 美式英语 | English (US) |
| en-UK | 英式英语 | English (UK) |

## 开发者速查

### 导入模块
```python
from language_manager import get_language_manager, t
```

### 获取翻译
```python
# 简单方式
text = t('app_name')

# 嵌套键
text = t('file_menu', 'new')

# 带参数
text = t('status_bar', 'line_col', line=10, col=20)
```

### 切换语言（代码方式）
```python
lang_mgr = get_language_manager()
lang_mgr.change_language('en-US')
```

## 文件位置

- **语言文件**: `src/Lang/*.json`
- **语言管理器**: `src/language_manager.py`
- **配置文件**: `config.json`

## 测试
```bash
# 运行多语言测试
python Test_i18n.py
```

## 添加新语言（3 步）

1. 创建 `src/Lang/xx-XX.json`（复制现有文件）
2. 翻译 JSON 中的所有值
3. 在 `src/language_manager.py` 的 `SUPPORTED_LANGUAGES` 中添加条目

## 常用翻译键

```python
t('app_name')              # 应用名称
t('window_title')          # 窗口标题
t('menus', 'file')         # 文件菜单
t('file_menu', 'new')      # 新建
t('file_menu', 'open')     # 打开
t('file_menu', 'save')     # 保存
t('edit_menu', 'undo')     # 撤销
t('toolbar', 'preview')    # 预览按钮
t('status_bar', 'ready')   # 状态栏就绪
```

## 故障排除

**问题**: 切换语言后界面没有立即更新
- **解决**: 这是正常行为，需要重启应用才能完全生效

**问题**: 某些文本仍然显示为原语言
- **解决**: 该文本可能还没有使用翻译函数，需要在代码中添加 `t()` 调用

**问题**: 找不到语言文件错误
- **解决**: 检查 `src/Lang/` 目录下是否存在对应的 `.json` 文件

## 更多帮助

详细文档请参阅：
- `INTERNATIONALIZATION.md` - 完整使用说明
- `IMPLEMENTATION_SUMMARY.md` - 实现总结
