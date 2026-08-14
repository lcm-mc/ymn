"""
Copyright (C) LCM_MC(https://github.com/LCMLCMLCMLCMM/ https://github.com/lcm-mc/ https://gitee.com/liu-chimo/) 2024-2026

This program is free software: you can redistribute it and/or modify it
under the terms of the GNU Affero General Public License
as published by the Free Software Foundation,
either version 3 of the License, or (at your option) any later version,
with ADDITIONAL TERMS as stated in the LICENSE file
in the root of this project.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY;
without even the implied warranty of MERCHANTABILITY
or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU Affero General Public License,
and the ADDITIONAL TERMS in the LICENSE file, for details.

You should have received a copy of the
GNU Affero General Public License along with this program.
If not, see <https://www.gnu.org/licenses/>.

Additional Terms apply; refer to the LICENSE file
for the complete terms.
"""


from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt

class PreviewWindow(QDialog):
    """简化的预览占位窗口 — 暂时不进行 Markdown/HTML 渲染"""
    def __init__(self, parent=None, content="", file_type="markdown", auto_update=True):
        super().__init__(parent)
        self.content = content
        self.file_type = file_type.lower()
        self.auto_update = auto_update
        self.initUI()

    def initUI(self):
        self.setWindowTitle('预览（已禁用）')
        self.resize(600, 200)
        layout = QVBoxLayout()
        msg = QLabel('预览功能已被禁用以提高大型文件编辑性能。\n如需预览，请在设置中重新启用。')
        msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(msg)
        btn = QPushButton('关闭')
        btn.clicked.connect(self.close)
        layout.addWidget(btn)
        self.setLayout(layout)

    def get_content(self):
        return self.content

    def update_preview(self):
        # no-op
        return


from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QDialog, QSplitter, QPlainTextEdit, QPushButton
try:
    # 尝试导入 PyQt6 的 WebEngine 组件
    from PyQt6.QtWebEngineWidgets import QWebEngineView
except ImportError:
    # 如果无法导入 WebEngine，则使用普通的 QTextBrowser 作为备选
    from PyQt6.QtWidgets import QTextBrowser as QWebEngineView

from PyQt6.QtCore import Qt, QTimer
import markdown
import html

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
        self.setWindowTitle(f'{self.file_type.capitalize()} 预览')
        self.resize(1000, 700)
        
        # 创建分割器来显示原始内容和预览
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 左侧显示原始内容（使用 QPlainTextEdit 以提升大文件性能）
        self.original_view = QPlainTextEdit()
        self.original_view.setPlainText(self.content)
        self.original_view.setReadOnly(False)  # 允许编辑
        
        # 如果启用自动更新，监听文本变化
        if self.auto_update:
            self.original_view.textChanged.connect(self._schedule_preview_update)
        
        # 右侧显示渲染后的内容
        self.preview_view = QWebEngineView()
        self.update_preview()
        
        splitter.addWidget(self.original_view)              #蔚蓝档案牛逼！
        splitter.addWidget(self.preview_view)               #草你妈的悠星，三发九蓝一金！！！！！！！！！！！！！！！！！！！！！！！！！！！！！
        splitter.setSizes([500, 500])  # 平均分配空间
        
        # 添加标题
        self.setWindowTitle(f'{self.file_type.capitalize()} 预览 - 左右分屏（自动更新）')
        
        # 创建布局
        layout = QVBoxLayout()
        layout.addWidget(splitter)
        
        # 添加更新按钮
        button_layout = QHBoxLayout()
        
        if not self.auto_update:
            update_btn = QPushButton('更新预览')
            update_btn.clicked.connect(self.update_preview)
            button_layout.addWidget(update_btn)
        else:
            # 显示自动更新状态并提供手动强制渲染按钮（以便大文件时仍可手动渲染）
            from PyQt6.QtWidgets import QLabel
            status_label = QLabel('🔄 自动更新已启用 (300ms 延迟)')
            status_label.setStyleSheet('color: #27ae60; font-weight: bold;')
            button_layout.addWidget(status_label)
            force_btn = QPushButton('强制渲染')
            force_btn.clicked.connect(self.update_preview)
            button_layout.addWidget(force_btn)
        
        close_btn = QPushButton('关闭')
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
                self.preview_view.setHtml("<p style='color:#c0392b;'>自动预览已禁用：文件过大，使用“强制渲染”手动渲染。</p>")
            except Exception:
                pass
            return
        if self.update_timer.isActive():
            self.update_timer.stop()
        self.update_timer.start(300)  # 300ms 延迟
    
    def update_preview(self):
        """更新预览内容"""
        # 获取最新的原始内容
        self.content = self.original_view.toPlainText()
        html_content = self.generate_html()
        self.preview_view.setHtml(html_content)
    
    def get_content(self):
        """获取当前编辑的内容"""
        return self.original_view.toPlainText()
    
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