"""
Copyright (C) LCM_MC (https://github.com/lcm-mc/ https://gitee.com/liu-chimo/) 2022-2026

Copyright (C) LCMLCMLCM_ (https://github.com/LCMLCMLCMLCMM/) 2022-2023

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
"""

import html
import re
import logging

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QSplitter
from PySide6.QtCore import Qt, QTimer

from language_manager import get_language_manager
from app.html_sanitize import sanitize_html

# 面板/按钮文案全部取自语言包（Lang），无需硬编码。
def _ui_t(*keys, default=None, **kwargs):
    """便捷获取当前语言的 UI 文案翻译（找不到时回退到 default）"""
    try:
        return get_language_manager().t(*keys, default=default, **kwargs)
    except Exception:
        return default or '.'.join(keys)


# 当 QWebEngine 缺失/出错时，预览视图回退到 QTextBrowser（两者都支持 setHtml）
USE_WEBENGINE = True

# 懒加载 WebEngine 视图类的缓存
_webengine_view = None


def _get_preview_view_class():
    """懒加载 WebEngine 视图类；导入失败时回退到 QTextBrowser，加快启动。"""
    global _webengine_view
    if _webengine_view is not None:
        return _webengine_view
    try:
        from PySide6.QtWebEngineWidgets import QWebEngineView
    except Exception:
        from PySide6.QtWidgets import QTextBrowser
        _webengine_view = QTextBrowser
        return _webengine_view
    _webengine_view = QWebEngineView
    return _webengine_view


def _make_preview_view():
    """创建预览视图：优先 WebEngine，失败回退 QTextBrowser。"""
    try:
        return _get_preview_view_class()()
    except Exception:
        from PySide6.QtWidgets import QTextBrowser
        return QTextBrowser()


MAX_AUTO_PREVIEW_LINES = 2000
# 超长单行/少行大文件的总字符阈值（避免仅按换行数判断绕过自动预览限制）
MAX_AUTO_PREVIEW_CHARS = 500_000

# 渲染外壳里的公共样式：<BG>/<FG> 由当前主题的编辑器配色填充，保证预览与输入框同底色。
_BODY_STYLE = """
    body { font-family: Arial, sans-serif; line-height: 1.6; margin: 20px;
           background-color: <BG>; color: <FG>; }
    h1, h2, h3, h4, h5, h6 { color: <FG>; }
    a { color: #1a73e8; }
    code { background-color: #f4f4f4; padding: 2px 4px; border-radius: 3px;
           font-family: monospace; }
    pre { background-color: #f4f4f4; padding: 10px; border-radius: 5px;
          overflow-x: auto; }
    blockquote { border-left: 4px solid #dddddd; padding-left: 10px;
                 margin-left: 0; color: <FG>; }
    table { border-collapse: collapse; width: 100%; }
    th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
    th { background-color: #f2f2f2; }
"""


def _wrap_html(body_html, bg='#ffffff', fg='#333333'):
    """把渲染后的片段包成完整 HTML 文档；bg/fg 使用当前主题的编辑器配色。"""
    style = _BODY_STYLE.replace('<BG>', bg).replace('<FG>', fg)
    return (
        "<!DOCTYPE html>\n<html>\n<head>\n<meta charset=\"UTF-8\">\n"
        f"<title>Preview</title>\n<style>{style}</style>\n"
        f"</head>\n<body>\n{body_html}\n</body>\n</html>"
    )


_theme_color_cache = None


def invalidate_theme_color_cache():
    """主题切换后调用：让下次渲染重新解析主题配色。"""
    global _theme_color_cache
    _theme_color_cache = None


def _editor_theme_colors():
    """返回当前主题下编辑器的 (背景色, 文字色)，供预览外壳使用。

    解析主题 qss 中 QPlainTextEdit（缺失时回退 QTextEdit）规则的
    background-color / color；取不到时回退默认白底黑字。

    结果按主题名缓存：此前每次刷新预览都会重新读文件 + 跑 4 次正则，
    在实时预览（每次输入都要重渲染）时是明显的浪费。
    """
    global _theme_color_cache
    if _theme_color_cache is not None:
        return _theme_color_cache

    qss = ''
    theme_key = None
    try:
        from app.settings_dialog import load_theme_qss, current_theme_safe
        theme_key = current_theme_safe()
        qss = load_theme_qss(theme_key) or ''
    except Exception:
        pass

    def _block(selector):
        m = re.search(selector + r'\s*\{([^}]*)\}', qss)
        return m.group(1) if m else ''

    block = _block(r'QPlainTextEdit') or _block(r'QTextEdit')

    def _pick(prop):
        m = re.search(prop + r'\s*:\s*([^;]+)', block)
        return m.group(1).strip() if m else ''

    bg = _pick('background-color') or '#ffffff'
    m = re.search(r'(?<![\w-])color\s*:\s*([^;]+)', block)   # 排除 selection-/border- 等带前缀的 color
    fg = m.group(1).strip() if m else '#333333'
    _theme_color_cache = (bg, fg, theme_key)
    return _theme_color_cache


def _to_html(content, kind):
    """按类型把原始内容转成 body 片段：markdown 走 markdown 库，html 原样透传。"""
    if kind == 'markdown':
        try:
            import markdown
            body = markdown.markdown(content, extensions=[
                'extra',      # 包含表格、脚注等额外功能
                'codehilite', # 代码高亮
                'toc',        # 目录
                'nl2br',      # 换行转<br>
            ])
            # 渲染前消毒，去除 markdown 放行的 raw HTML 中的 <script>/内联事件
            return sanitize_html(body)
        except Exception:
            # markdown 库缺失时做最小兜底：转义 + 换行
            return html.escape(content).replace('\n', '<br>')
    if kind == 'html':
        return sanitize_html(content)
    # 其他类型：转义后保留换行
    return html.escape(content).replace('\n', '<br>')


class PreviewPanel(QWidget):
    """内嵌实时预览面板：单一渲染视图，无需手动选择渲染方式。

    自动按当前文件格式决定引擎：html/htm → HTML 原样渲染，其余 → Markdown 渲染。
    监听主编辑器（source）的 textChanged，防抖后自动刷新。
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self._source = None
        self._kind = 'markdown'   # 当前渲染引擎：'html' / 'markdown'
        self._disabled = False    # 大文件时自动预览被禁用

        # 300ms 防抖定时器
        self._debounce = QTimer(self)
        self._debounce.setSingleShot(True)
        self._debounce.timeout.connect(self.refresh_current)

        self._build_ui()

    # ---------- UI ----------
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # 单个渲染视图（WebEngine，缺失时回退 QTextBrowser）
        self._view = _make_preview_view()
        layout.addWidget(self._view, 1)

        # 大文件禁用自动预览后，仍可用“强制渲染”手动出图
        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        force_btn = QPushButton(_ui_t('preview', 'force_render', default='强制渲染'))
        force_btn.clicked.connect(lambda: self.refresh_current(force=True))
        btn_row.addWidget(force_btn)
        layout.addLayout(btn_row)

        self.setMinimumWidth(240)

    # ---------- 绑定源码编辑器 ----------
    def set_source(self, editor):
        """绑定主编辑器：文本变化时自动（防抖）刷新预览。"""
        if self._source is editor:
            return
        if self._source is not None:
            try:
                self._source.textChanged.disconnect(self._schedule)
            except Exception:
                pass
        self._source = editor
        if editor is not None:
            try:
                editor.textChanged.connect(self._schedule)
            except Exception:
                logging.exception('连接编辑器 textChanged 失败')

    def set_format(self, file_format):
        """按当前文件格式自动决定渲染引擎：html/htm → HTML 原样，其余 → Markdown。"""
        fmt = (file_format or '').lower()
        if fmt in ('html', 'htm'):
            self._kind = 'html'
        elif fmt in ('docx', 'doc'):
            # Word 文档的正文是纯文本：按 Markdown 渲染会让 *、# 等字符变形，
            # 用 plain 类型保持原样显示（仅转义 + 保留换行）。
            self._kind = 'plain'
        else:
            self._kind = 'markdown'
        if self.isVisible():
            self.refresh_current()

    # ---------- 实时刷新 ----------
    def _schedule(self):
        """文本变化防抖（300ms）；面板隐藏时不启动定时器。"""
        if self._source is None or not self.isVisible():
            return
        if self._debounce.isActive():
            self._debounce.stop()
        self._debounce.start(300)  # 300ms 延迟

    def _show_disabled_hint(self):
        """渲染视图显示“自动预览已禁用”提示（白底红字卡片，任何主题下可读）。"""
        hint = _ui_t('preview', 'auto_preview_disabled',
                     default='自动预览已禁用：文件过大，使用“强制渲染”手动渲染。')
        try:
            self._view.setHtml(
                "<p style='background-color:#ffffff;color:#c0392b;padding:8px;'>"
                f"{html.escape(hint)}</p>"
            )
        except Exception:
            pass

    def refresh_current(self, force=False):
        """按源码最新内容渲染视图。

        force=True（强制渲染）可绕过“大文件禁用自动预览”的限制。
        文件过大时不自动渲染（避免卡顿），显示提示；面板隐藏时跳过渲染。
        """
        if self._source is None or not self.isVisible():
            return
        try:
            content = self._source.toPlainText()
        except Exception:
            content = ''
        # 同时按换行数与总字符数判断大文件：超长单行/少行大文件同样绕过自动预览限制
        if not force and (content.count('\n') > MAX_AUTO_PREVIEW_LINES or len(content) > MAX_AUTO_PREVIEW_CHARS):
            self._disabled = True
            self._show_disabled_hint()
            return
        self._disabled = False
        try:
            bg, fg, _theme = _editor_theme_colors()
            self._view.setHtml(_wrap_html(_to_html(content, self._kind), bg, fg))
        except Exception:
            logging.exception('预览 setHtml 失败 (%s)', self._kind)

    def showEvent(self, event):
        """面板显示时立即按最新内容渲染（可能此前处于隐藏状态）。"""
        super().showEvent(event)
        if self._source is not None:
            self.refresh_current()

    # ---------- 兼容接口 ----------
    def get_content(self):
        """获取当前预览的源码内容。"""
        try:
            return self._source.toPlainText()
        except Exception:
            return ''


class EditorTabPage(QWidget):
    """一个标签页的容器：输入框 + 它专属的实时预览（QSplitter 左右分栏）。

    每个打开的文档对应一个 EditorTabPage；输入框（source）与 PreviewPanel 绑定
    为同一页内的对象，切换标签页时各自保持各自的内容与预览，互不干扰。
    """

    def __init__(self, source, parent=None):
        super().__init__(parent)
        self.source = source                      # AdvancedTextEdit 实例
        self.preview_panel = PreviewPanel()
        self.preview_panel.set_source(source)     # 绑定到本页输入框
        self.preview_panel.setVisible(False)      # 预览默认关闭（用工具栏开关开启）

        self.splitter = QSplitter()
        self.splitter.setOrientation(Qt.Orientation.Horizontal)
        self.splitter.addWidget(source)
        self.splitter.addWidget(self.preview_panel)
        self.splitter.setStretchFactor(0, 1)
        self.splitter.setStretchFactor(1, 0)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.splitter)

    def toggle_preview(self, show):
        """开/关本页的预览面板并合理分配宽度。"""
        if show:
            self.preview_panel.set_format(getattr(self.source, 'get_current_file_format',
                                                  lambda: 'markdown')())
            self.preview_panel.setVisible(True)
            self.splitter.setSizes([max(self.splitter.width() - 360, 200), 360])
        else:
            self.preview_panel.setVisible(False)
            self.splitter.setSizes([self.splitter.width(), 0])
