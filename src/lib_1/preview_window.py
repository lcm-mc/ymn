"""
Copyright (C) LCM_MC(https://github.com/lcm-mc/ https://gitee.com/liu-chimo/) 2022-2026
Copyright (C) Konrad Müller(https://gitee.com/konard_muller) 2025-2026
Copyright (C) LCMLCMLCM_(https://github.com/LCMLCMLCMLCMM/) 2022-2023

This program is free software. You can redistribute it and/or modify it
under the terms of the WTFPL (Do What The Fuck You Want To Public License),
Version 2, as published by Sam Hocevar. See http://www.wtfpl.net/ for details.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

import re
import html
import logging

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QToolBox,
                             QPushButton)
from PyQt6.QtCore import Qt, QTimer

from language_manager import get_language_manager

# 预览窗口标题/按钮等文案全部取自语言包（Lang），无需硬编码。
def _ui_t(*keys, default=None, **kwargs):
    """便捷获取当前语言的 UI 文案翻译（找不到时回退到 default）"""
    try:
        return get_language_manager().t(*keys, default=default, **kwargs)
    except Exception:
        return default or '.'.join(keys)


def _strip_hotkey(text):
    """去掉 Lang 文案里的快捷键后缀，如 'Markdown 预览 (&M)' -> 'Markdown 预览'。"""
    return re.sub(r'\s*\(&[^)]*\)\s*$', '', text or '').strip()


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
        from PyQt6.QtWebEngineWidgets import QWebEngineView
    except Exception:
        from PyQt6.QtWidgets import QTextBrowser
        _webengine_view = QTextBrowser
        return _webengine_view
    _webengine_view = QWebEngineView
    return _webengine_view


def _make_preview_view():
    """创建预览视图：优先 WebEngine，失败回退 QTextBrowser。"""
    try:
        return _get_preview_view_class()()
    except Exception:
        from PyQt6.QtWidgets import QTextBrowser
        return QTextBrowser()


MAX_AUTO_PREVIEW_LINES = 2000

# 渲染外壳里的公共样式
_BODY_STYLE = """
    body { font-family: Arial, sans-serif; line-height: 1.6; margin: 20px;
           background-color: #ffffff; color: #333333; }
    h1, h2, h3, h4, h5, h6 { color: #2c3e50; }
    code { background-color: #f4f4f4; padding: 2px 4px; border-radius: 3px;
           font-family: monospace; }
    pre { background-color: #f4f4f4; padding: 10px; border-radius: 5px;
          overflow-x: auto; }
    blockquote { border-left: 4px solid #dddddd; padding-left: 10px;
                 margin-left: 0; color: #666666; }
    table { border-collapse: collapse; width: 100%; }
    th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
    th { background-color: #f2f2f2; }
"""


def _wrap_html(body_html):
    """把渲染后的片段包成完整 HTML 文档（含基础排版样式）。"""
    return (
        "<!DOCTYPE html>\n<html>\n<head>\n<meta charset=\"UTF-8\">\n"
        f"<title>Preview</title>\n<style>{_BODY_STYLE}</style>\n</head>\n"
        f"<body>\n{body_html}\n</body>\n</html>"
    )


def _to_html(content, kind):
    """按类型把原始内容转成 body 片段：markdown 走 markdown 库，html 原样透传。"""
    if kind == 'markdown':
        try:
            import markdown
            return markdown.markdown(content, extensions=[
                'extra',      # 包含表格、脚注等额外功能
                'codehilite', # 代码高亮
                'toc',        # 目录
                'nl2br',      # 换行转<br>
            ])
        except Exception:
            # markdown 库缺失时做最小兜底：转义 + 换行
            return html.escape(content).replace('\n', '<br>')
    if kind == 'html':
        return content
    # 其他类型：转义后保留换行
    return html.escape(content).replace('\n', '<br>')


class PreviewWindow(QDialog):
    """QToolBox 实时预览窗口：同一份源码同时提供 Markdown / HTML 两种渲染页。

    监听 source（编辑器）的 textChanged，防抖后自动刷新当前页；切页即刷。
    UI 文案全部取自已有多语言包（Lang / language_manager）。
    """

    def __init__(self, parent=None, source=None, file_type='markdown', auto_update=True):
        super().__init__(parent)
        self.source = source
        self.auto_update = auto_update
        self._disabled = False        # 大文件时自动预览被禁用
        self._views = {}

        ft = (file_type or 'markdown').lower()
        # QToolBox 页顺序固定：0 = HTML，1 = Markdown
        self._default_index = 0 if ft in ('html', 'htm') else 1

        # 300ms 防抖定时器
        self.update_timer = QTimer(self)
        self.update_timer.setSingleShot(True)
        self.update_timer.timeout.connect(self._render_current_page)

        self._build_ui()

        if self.source is not None and self.auto_update:
            try:
                self.source.textChanged.connect(self._schedule_preview_update)
            except Exception:
                logging.exception('连接源码 textChanged 失败')

        self._render_current_page()

    # ---------- UI ----------
    def _build_ui(self):
        layout = QVBoxLayout(self)

        # QToolBox：HTML 页 + Markdown 页，标题直接取语言包 preview_menu 键
        self.toolbox = QToolBox()
        self._views['html'] = _make_preview_view()
        self._views['markdown'] = _make_preview_view()
        self.toolbox.addItem(self._views['html'],
                             _strip_hotkey(_ui_t('preview_menu', 'html_preview',
                                                default='HTML 预览')))
        self.toolbox.addItem(self._views['markdown'],
                             _strip_hotkey(_ui_t('preview_menu', 'markdown_preview',
                                                default='Markdown 预览')))
        self.toolbox.setCurrentIndex(self._default_index)
        self.toolbox.currentChanged.connect(self._on_page_changed)
        layout.addWidget(self.toolbox, 1)

        # 底部按钮行
        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        if not self.auto_update:
            update_btn = QPushButton(_ui_t('preview', 'update', default='更新预览'))
            update_btn.clicked.connect(lambda: self._render_current_page(force=True))
            btn_row.addWidget(update_btn)
        else:
            # 大文件禁用自动预览后，仍可用“强制渲染”手动出图
            force_btn = QPushButton(_ui_t('preview', 'force_render', default='强制渲染'))
            force_btn.clicked.connect(lambda: self._render_current_page(force=True))
            btn_row.addWidget(force_btn)
        close_btn = QPushButton(_ui_t('preview', 'close', default='关闭'))
        close_btn.clicked.connect(self.close)
        btn_row.addWidget(close_btn)
        layout.addLayout(btn_row)

        self._sync_title()
        self.resize(900, 650)

    def _sync_title(self):
        """窗口标题跟随当前页类型（'HTML' / 'Markdown'）。"""
        kind = 'HTML' if self.toolbox.currentIndex() == 0 else 'Markdown'
        self.setWindowTitle(_ui_t('preview', 'title', type=kind,
                                  default=f'{kind} 预览'))

    # ---------- 实时刷新 ----------
    def _schedule_preview_update(self):
        """延迟更新预览，文件过大时禁用自动预览以防卡顿。"""
        if not self.auto_update or not self.update_timer:
            return
        try:
            content = self.source.toPlainText()
        except Exception:
            return
        if content.count('\n') > MAX_AUTO_PREVIEW_LINES:
            self._disabled = True
            if self.update_timer.isActive():
                self.update_timer.stop()
            self._show_disabled_hint()
            return
        if self.update_timer.isActive():
            self.update_timer.stop()
        self.update_timer.start(300)  # 300ms 延迟

    def _show_disabled_hint(self):
        """当前页显示“自动预览已禁用”提示。"""
        hint = _ui_t('preview', 'auto_preview_disabled',
                     default='自动预览已禁用：文件过大，使用“强制渲染”手动渲染。')
        for view in self._views.values():
            try:
                view.setHtml(f"<p style='color:#c0392b;'>{html.escape(hint)}</p>")
            except Exception:
                pass

    def _on_page_changed(self, index):
        self._sync_title()
        # 切到某页时立即按最新源码渲染该页
        if not self._disabled:
            self._render_current_page()

    def _render_current_page(self, force=False):
        """按源码最新内容渲染当前可见页。"""
        if not self.auto_update and not force:
            return
        try:
            content = self.source.toPlainText()
        except Exception:
            content = ''
        if self._disabled and not force:
            self._show_disabled_hint()
            return
        if self._disabled and force:
            # 强制渲染成功后恢复正常自动刷新判定
            self._disabled = False
        kind = 'html' if self.toolbox.currentIndex() == 0 else 'markdown'
        view = self._views.get(kind)
        if view is None:
            return
        try:
            view.setHtml(_wrap_html(_to_html(content, kind)))
        except Exception:
            logging.exception('预览 setHtml 失败 (%s)', kind)

    # ---------- 兼容旧接口 ----------
    def get_content(self):
        """获取当前预览的内容（与旧接口保持一致）。"""
        try:
            return self.source.toPlainText()
        except Exception:
            return ''
