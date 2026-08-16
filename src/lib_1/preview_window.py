"""
Copyright (C) LCM_MC(https://github.com/lcm-mc/ https://gitee.com/liu-chimo/) 2022-2026
Copyright (C) Konard Müller 2025-2026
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


from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt

from language_manager import get_language_manager

def _ui_t(*keys, default=None, **kwargs):
    """便捷获取当前语言的 UI 文案翻译（找不到时回退到 default）"""
    try:
        return get_language_manager().t(*keys, default=default, **kwargs)
    except Exception:
        return default or '.'.join(keys)

class PreviewWindow(QDialog):
    """简化的预览占位窗口 — 暂时不进行 Markdown/HTML 渲染"""
    def __init__(self, parent=None, content="", file_type="markdown", auto_update=True):
        super().__init__(parent)
        self.content = content
        self.file_type = file_type.lower()
        self.auto_update = auto_update
        self.initUI()

    def initUI(self):
        self.setWindowTitle(_ui_t('preview', 'disabled_title', default='预览（已禁用）'))
        self.resize(600, 200)
        layout = QVBoxLayout()
        msg = QLabel(_ui_t('preview', 'disabled_message', default='预览功能已被禁用以提高大型文件编辑性能。\n如需预览，请在设置中重新启用。'))
        msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(msg)
        btn = QPushButton(_ui_t('preview', 'close', default='关闭'))
        btn.clicked.connect(self.close)
        layout.addWidget(btn)
        self.setLayout(layout)

    def get_content(self):
        return self.content

    def update_preview(self):
        return


from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QDialog, QSplitter, QPlainTextEdit, QPushButton
try:
    # 尝试导入 PyQt6 的 WebEngine 组件
    from PyQt6.QtWebEngineWidgets import QWebEngineView
except Exception:
# 无法导入或创建 WebEngine 时不崩溃，使用 QTextBrowser 作为备选（更稳定）
    from PyQt6.QtWidgets import QTextBrowser as QWebEngineView

from PyQt6.QtCore import Qt, QTimer
import markdown
import html
import logging
import subprocess
import tempfile #?
import sys
import os

# 标记：当 QWebEngine 导致问题时，应用会回退到 QTextBrowser
USE_WEBENGINE = True

MAX_AUTO_PREVIEW_LINES = 2000


class PreviewWindow(QDialog):
    """预览窗口类，支持 Markdown 和 HTML 预览"""
    
    def __init__(self, parent=None, content="", file_type="markdown", auto_update=True):
        super().__init__(parent)
        self.content = content
        self.file_type = file_type.lower()              #为啥捷克人做的IDE一直报Warn
        self.auto_update = auto_update
        self.update_timer = None
        
        if auto_update:
            # 设置自动更新定时器
            self.update_timer = QTimer(self)
            self.update_timer.setSingleShot(True)
            self.update_timer.timeout.connect(self.update_preview)
        
        self.initUI()
        
    def initUI(self):
        self.setWindowTitle(_ui_t('preview', 'title', type=self.file_type.capitalize(), default=f'{self.file_type.capitalize()} 预览'))
        self.resize(1000, 700)
        
        # 创建分割器来显示原始内容和预览
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 左侧显示原始内容（使用 QPlainTextEdit 以提升大文件性能）
        self.original_view = QPlainTextEdit()
        self.original_view.setPlainText(self.content)
        self.original_view.setReadOnly(False)  # 允许编辑
        #awa
        # 如果启用自动更新，监听文本变化
        if self.auto_update:
            self.original_view.textChanged.connect(self._schedule_preview_update)
        
        # 右侧显示渲染后的内容
        self._preview_subproc = None
        self._preview_tempfile = None

        # 当需要隔离 WebEngine（用户选择）时，使用独立子进程渲染并在主窗口显示占位信息
        if USE_WEBENGINE and self.file_type in ('html', 'htm', 'md', 'markdown'):
            try:
                # 创建临时文件用于与子进程通信（子进程会读取此文件）
                tf = tempfile.NamedTemporaryFile(delete=False, suffix='.html', prefix='yunmo_preview_', dir=os.path.dirname(__file__))
                tf_path = tf.name
                tf.close()
                self._preview_tempfile = tf_path

                # 启动子进程（独立窗口）来渲染临时 HTML 文件
                script_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'preview_subprocess.py')
                self._preview_subproc = subprocess.Popen([sys.executable, script_path, tf_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

                # 在主窗口中显示占位文本，提示已在外部窗口打开预览
                from PyQt6.QtWidgets import QLabel
                placeholder = QLabel(_ui_t('preview', 'external_placeholder', default='外部预览窗口已在独立进程中打开（隔离的 WebEngine）'))
                placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
                self.preview_view = placeholder
            except Exception as e:
                logging.exception('启动外部预览子进程失败，回退到内嵌渲染: %s', e)
                try:
                    if USE_WEBENGINE:
                        self.preview_view = QWebEngineView()
                    else:
                        raise RuntimeError('WebEngine 已禁用')
                except Exception as e2:
                    logging.warning('无法创建 QWebEngineView，回退到 QTextBrowser: %s', e2)
                    from PyQt6.QtWidgets import QTextBrowser
                    self.preview_view = QTextBrowser()
        else:
            # 继续使用内嵌渲染（QWebEngineView 或 QTextBrowser）
            try:
                if USE_WEBENGINE:
                    self.preview_view = QWebEngineView()
                else:
                    raise RuntimeError('WebEngine 已禁用')
            except Exception as e:
                logging.warning('无法创建 QWebEngineView，回退到 QTextBrowser: %s', e)
                from PyQt6.QtWidgets import QTextBrowser
                self.preview_view = QTextBrowser()

        # 立即尝试更新预览（保护性地记录 setHtml 前后状态）
        self.update_preview()

        splitter.addWidget(self.original_view)
        splitter.addWidget(self.preview_view)
        splitter.setSizes([500, 500])  # 平均分配空间
        
        # 添加标题
        self.setWindowTitle(_ui_t('preview', 'split_title', type=self.file_type.capitalize(), default=f'{self.file_type.capitalize()} 预览 - 左右分屏（自动更新）'))
        
        # 创建布局
        layout = QVBoxLayout()
        layout.addWidget(splitter)
        
        # 添加更新按钮
        button_layout = QHBoxLayout()
        
        if not self.auto_update:
            update_btn = QPushButton(_ui_t('preview', 'update', default='更新预览'))
            update_btn.clicked.connect(self.update_preview)
            button_layout.addWidget(update_btn)
        else:
            # 显示自动更新状态并提供手动强制渲染按钮（以便大文件时仍可手动渲染）
            from PyQt6.QtWidgets import QLabel
            status_label = QLabel(_ui_t('preview', 'auto_update_enabled', default='🔄 自动更新已启用 (300ms 延迟)'))
            status_label.setStyleSheet('color: #27ae60; font-weight: bold;')
            button_layout.addWidget(status_label)
            force_btn = QPushButton(_ui_t('preview', 'force_render', default='强制渲染'))
            force_btn.clicked.connect(self.update_preview)
            button_layout.addWidget(force_btn)
        
        close_btn = QPushButton(_ui_t('preview', 'close', default='关闭'))
        close_btn.clicked.connect(self.close)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def _schedule_preview_update(self):
        """延迟更新预览，文件过大时禁用自动预览以防卡顿"""
        if not self.update_timer:
            return
        content = self.original_view.toPlainText()
        if content.count('\n') > MAX_AUTO_PREVIEW_LINES:
            # 文件过大：停止自动更新并提示简要信息
            if self.update_timer.isActive():
                self.update_timer.stop()
            try:
                self.preview_view.setHtml("<p style='color:#c0392b;'>" + _ui_t('preview', 'auto_preview_disabled', default='自动预览已禁用：文件过大，使用“强制渲染”手动渲染。') + "</p>")
            except Exception:
                pass    #qwq
            return
        if self.update_timer.isActive():
            self.update_timer.stop()
        self.update_timer.start(300)  # 300ms 延迟
    
    def update_preview(self):
        """更新预览内容：对 setHtml 做保护并在失败时回退到 QTextBrowser，记录日志以便调试崩溃前后的行为。"""
        self.content = self.original_view.toPlainText()
        html_content = self.generate_html()

        # 如果已经启动了预览子进程，则将 HTML 写入临时文件，由子进程读取并渲染
        if getattr(self, '_preview_subproc', None):
            try:
                if self._preview_tempfile:
                    # 原子写入：先写到临时文件再移动
                    tmp_path = self._preview_tempfile + '.tmp'
                    with open(tmp_path, 'w', encoding='utf-8') as f:
                        f.write(html_content)
                    try:
                        os.replace(tmp_path, self._preview_tempfile)
                    except Exception:
                        # 在某些平台上 replace 可能受限，退回到普通写入
                        with open(self._preview_tempfile, 'w', encoding='utf-8') as f:
                            f.write(html_content)
                return
            except Exception:
                logging.exception('写入外部预览临时文件失败，回退到内嵌渲染')
                # 如果子进程不可用，继续使用内嵌渲染

        # 内嵌渲染路径：保护性的 setHtml 调用
        try:
            logging.debug('尝试为预览视图设置 HTML（长度=%d）', len(html_content))
        except Exception:
            pass

        try:
            self.preview_view.setHtml(html_content)
            try:
                logging.debug('setHtml 调用完成')
            except Exception:
                pass
        except Exception as e:
            logging.exception('预览 setHtml 失败，回退到 QTextBrowser: %s', e)
            try:
                from PyQt6.QtWidgets import QTextBrowser
                new_view = QTextBrowser()
                new_view.setHtml(html_content)
                try:
                    layout = self.preview_view.parent().layout()
                    for i in range(layout.count()):
                        if layout.itemAt(i).widget() is self.preview_view:
                            layout.insertWidget(i, new_view)
                            break
                except Exception:
                    pass
                try:
                    self.preview_view.deleteLater()
                except Exception:
                    pass
                self.preview_view = new_view
            except Exception:
                logging.exception('回退到 QTextBrowser 时发生异常')
    
    def get_content(self):
        """获取当前编辑的内容"""
        return self.original_view.toPlainText()
    
    def closeEvent(self, event):
        """窗口关闭时清理外部子进程和临时文件"""
        try:
            if getattr(self, '_preview_subproc', None):
                try:
                    self._preview_subproc.terminate()
                except Exception:
                    try:
                        self._preview_subproc.kill()
                    except Exception:
                        pass
                self._preview_subproc = None
        except Exception:
            pass
        try:
            if getattr(self, '_preview_tempfile', None):
                try:
                    os.remove(self._preview_tempfile)
                except Exception:
                    pass
                self._preview_tempfile = None
        except Exception:
            pass
        super().closeEvent(event)

    def generate_html(self):
        """根据文件类型生成HTML内容"""
        if self.file_type == 'markdown' or self.file_type == 'md':
            # 将Markdown转换为HTML
            try:
                html_content = markdown.markdown(self.content, extensions=[
                    'extra',      # 包含表格、脚注等额外功能
                    'codehilite', # 代码高亮
                    'toc',        # 目录
                    'nl2br'       # 换行转<br>
                ])
            except Exception:
                # 如果markdown转换失败，使用基本转换
                html_content = self.content.replace('\n', '<br>')
        elif self.file_type == 'html':
            # 如果是HTML，直接使用
            html_content = self.content
        else:
            # 对于其他类型，简单转换换行符
            html_content = html.escape(self.content).replace('\n', '<br>')
        
        # 添加基本样式
        full_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Preview</title>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    margin: 20px;
                    background-color: #ffffff;
                    color: #333333;
                }}
                h1, h2, h3, h4, h5, h6 {{
                    color: #2c3e50;
                }}
                code {{
                    background-color: #f4f4f4;
                    padding: 2px 4px;
                    border-radius: 3px;
                    font-family: monospace;
                }}
                pre {{
                    background-color: #f4f4f4;
                    padding: 10px;
                    border-radius: 5px;
                    overflow-x: auto;
                }}
                blockquote {{
                    border-left: 4px solid #dddddd;
                    padding-left: 10px;
                    margin-left: 0;
                    color: #666666;
                }}
                table {{
                    border-collapse: collapse;
                    width: 100%;
                }}
                th, td {{
                    border: 1px solid #ddd;
                    padding: 8px;
                    text-align: left;
                }}
                th {{
                    background-color: #f2f2f2;
                }}
            </style>
        </head>
        <body>
            {html_content}
        </body>
        </html>
        """
        return full_html