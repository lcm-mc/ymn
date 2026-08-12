"""
Cloud Ink Notes (Yunmo Note) - PyQt6 Text Editor
Copyright ©️ LCM_MC(https://github.com/LCMLCMLCMLCMM/) 2025

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.

This software in this version is an open software.
Commercial use and redistribution are strictly prohibited.
If you mention this software, please provide the original repository address.
Do not upload this software to other cloud platforms.
Domestic mirror download methods will be provided when the first release is published
(expected to be hosted on lanzou.com, Quark, Alibaba Cloud Disk, etc.).
"""

from PyQt6.QtWidgets import QPlainTextEdit, QMessageBox, QFileDialog
from PyQt6.QtCore import pyqtSignal, QTimer, Qt
from PyQt6.QtWidgets import QCompleter
from PyQt6.QtCore import QStringListModel
import threading

MAX_AUTO_HIGHLIGHT_LINES = 5000

from PyQt6.QtGui import QTextCursor
import os
import sys
import importlib.util
import re

# 动态导入模块以解决导入问题
def import_module_from_path(module_name, file_path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

# 获取当前文件所在目录
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sibling_dir = os.path.join(parent_dir, 'Lib_2')

# 构建模块路径
syntax_highlighter_path = os.path.join(current_dir, 'syntax_highlighter.py')
syntax_checker_path = os.path.join(sibling_dir, 'syntax_checker.py')

# 导入所需模块
syntax_highlighter_module = import_module_from_path('syntax_highlighter', syntax_highlighter_path)
SyntaxHighlighter = syntax_highlighter_module.SyntaxHighlighter
get_syntax_highlighter_for_file = syntax_highlighter_module.get_syntax_highlighter_for_file

syntax_checker_module = import_module_from_path('syntax_checker', syntax_checker_path)
SyntaxChecker = syntax_checker_module.SyntaxChecker


def detect_file_type(content, file_path=None):
    """基于内容和（可选）文件路径尝试识别文件类型：html/json/markdown/other
    返回小写格式名（例如 'html', 'json', 'md', 'text'）
    """
    if not content:
        # fall back to extension
        if file_path:
            _, ext = os.path.splitext(file_path)
            return ext.lstrip('.').lower() or 'text'
        return 'text'

    s = content.lstrip()[:2000].lower()
    # HTML heuristics
    if s.startswith('<!doctype') or '<html' in s or s.strip().startswith('<!doctype') or s.strip().startswith('<html') or re.search(r'<\s*[a-zA-Z]+\b', s):
        return 'html'
    # JSON heuristics
    if s.startswith('{') or s.startswith('['):
        try:
            import json
            json.loads(s)
            return 'json'
        except Exception:
            # still treat as json-like if starts with { or [
            return 'json'
    # Markdown heuristics (lines starting with #, - , >, ```)
    if re.search(r'^(#|>|\* |\-|\d+\.)', s, re.M) or '```' in s:
        return 'md'
    # fallback: use extension if provided
    if file_path:
        _, ext = os.path.splitext(file_path)
        return ext.lstrip('.').lower() or 'text'
    return 'text'


class AdvancedTextEdit(QPlainTextEdit):
    """
    增强补充：支持后台加载、自动类型识别、受控自动刷新与简单补全
    """

    """
    增强型文本编辑器，支持语法高亮和语法检查
    """
    # 定义信号，用于通知语法检查结果
    syntax_check_result = pyqtSignal(bool, list)  # (is_valid, messages)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_file_path = ''
        self.current_file_format = 'text'
        self.highlighter = None
        
        # 启用语法检查定时器
        self.syntax_check_timer = QTimer(self)
        self.syntax_check_timer.setSingleShot(True)  # 单次触发
        self.syntax_check_timer.timeout.connect(self._delayed_syntax_check)
        
        # 自动补全器（按文件类型启用）
        self.completer = QCompleter()
        self.completer.setWidget(self)
        self.completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)

        # 监听文本变化，实现实时更新
        self.textChanged.connect(self._on_text_changed)
        
        # 配置定时器延迟（毫秒）
        self.update_delay = 300  # 300ms 延迟后更新
    
    def _on_text_changed(self):
        """
        当文本发生变化时，触发定时器以更新语法高亮和检查
        """
        # 每次文本变化时重启定时器
        if self.syntax_check_timer.isActive():
            self.syntax_check_timer.stop()
        self.syntax_check_timer.start(self.update_delay)
    
    def _delayed_syntax_check(self):
        """
        延迟执行的语法检查（在文本停止变化后执行）
        受控地刷新语法高亮：对于较小文档直接 rehighlight，对于大文档跳过以避免卡顿
        """
        if not self.highlighter:
            return
        try:
            block_count = self.document().blockCount()
        except Exception:
            block_count = 0
        if block_count <= MAX_AUTO_HIGHLIGHT_LINES:
            try:
                self.highlighter.rehighlight()
            except Exception:
                pass
        else:
            # 对于大文件，跳过全量自动高亮；可以在 UI 中提供手动刷新（外部触发 set_syntax_highlighting_for_format）
            pass
    
    def load_file_with_highlighting(self, file_path):
        """
        异步加载文件并根据内容或扩展名设置语法高亮（后台线程读取文件以避免阻塞UI）
        返回 True 表示开始加载，实际文本在加载完成后设置到编辑器
        """
        def worker():
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    content = file.read()
            except Exception as e:
                content = None
                err = e
            # 在主线程设置文本与高亮
            def finish():
                if content is None:
                    QMessageBox.critical(None, '错误', f'无法打开文件: {str(err)}')
                    return
                self.setPlainText(content)
                self.current_file_path = file_path
                detected = detect_file_type(content, file_path)
                # 优先使用内容识别
                self.set_syntax_highlighting_for_format(detected)
            QTimer.singleShot(0, finish)

        threading.Thread(target=worker, daemon=True).start()
        return True
    
    def save_file(self, file_path=None):
        """
        保存文件，如果提供了路径则使用该路径，否则使用当前文件路径
        """
        save_path = file_path or self.current_file_path
        
        if not save_path:
            return False
            
        try:
            with open(save_path, 'w', encoding='utf-8') as file:
                file.write(self.toPlainText())
            return True
        except Exception as e:
            QMessageBox.critical(None, '错误', f'无法保存文件: {str(e)}')
            return False
    
    def set_syntax_highlighting_for_file(self, file_path, content=None):
        """
        根据文件路径或可选内容设置相应的语法高亮（内容优先）
        """
        if self.highlighter:
            self.highlighter = None
        if content:
            fmt = detect_file_type(content, file_path)
        else:
            _, ext = os.path.splitext(file_path)
            fmt = ext.lstrip('.').lower()
        self.set_syntax_highlighting_for_format(fmt)
    
    def set_syntax_highlighting_for_format(self, file_format):
        """
        直接根据文件格式设置语法高亮
        """
        # 如果已有高亮器，先断开连接
        if self.highlighter:
            self.highlighter = None
        
        # 更新当前文件格式
        self.current_file_format = file_format.lower()
        
        # 创建新的语法高亮器
        self.highlighter = SyntaxHighlighter(self.document(), self.current_file_format)
        
        # 立即重新高亮（受限于行数）
        try:
            if self.document().blockCount() <= MAX_AUTO_HIGHLIGHT_LINES:
                if self.highlighter:
                    self.highlighter.rehighlight()
        except Exception:
            if self.highlighter:
                self.highlighter.rehighlight()
    
    def check_syntax(self):
        """
        检查当前文档的语法（在主线程触发）
        """
        content = self.toPlainText()
        checker = SyntaxChecker()
        is_valid, messages = checker.check_syntax_by_format(self.current_file_format, content)
        
        # 发射信号通知检查结果
        self.syntax_check_result.emit(is_valid, messages)
        
        return is_valid, messages

    def keyPressEvent(self, event):
        """增强：在 HTML/JSON 模式下提供简易补全提示（非完整 LSP）。"""
        super().keyPressEvent(event)
        try:
            fmt = self.current_file_format
        except Exception:
            fmt = 'text'
        cursor = self.textCursor()
        cursor.select(QTextCursor.SelectionType.WordUnderCursor)
        prefix = cursor.selectedText()
        # HTML 补全（当输入 '<' 或单词为标签时）
        if fmt in ('html', 'htm'):
            if event.text() == '<' or prefix.startswith('<'):
                tags = ['html','head','body','div','span','p','a','img','script','style','link','meta','title','h1','h2','ul','li','table','tr','td','th']
                model = QStringListModel(tags)
                self.completer.setModel(model)
                cr = self.cursorRect()
                cr.setWidth(200)
                self.completer.complete(cr)
        # JSON 补全（常量/常用键）
        elif fmt in ('json','js'):
            if prefix or event.text() in '"tfn{[':
                items = ['true','false','null','"id"','"name"','"type"','"value"']
                model = QStringListModel(items)
                self.completer.setModel(model)
                cr = self.cursorRect()
                cr.setWidth(200)
                self.completer.complete(cr)
    
    def get_current_file_format(self):
        """
        获取当前文件格式
        """
        return self.current_file_format
    
    def get_file_path(self):
        """
        获取当前文件路径
        """
        return self.current_file_path