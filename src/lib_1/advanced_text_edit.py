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
sibling_dir = os.path.join(parent_dir, 'lib_2')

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
        尝试增量高亮：优先高亮可见区域，后台分批高亮其他区域，避免阻塞主线程。
        """
        if not self.highlighter:
            return
        try:
            total_blocks = self.document().blockCount()
        except Exception:
            total_blocks = 0
        # 计算可见区域范围
        try:
            first_block = self.firstVisibleBlock().blockNumber()
            visible_lines = max(50, self.viewport().height() // max(1, self.fontMetrics().height()) + 5)
            last_block = first_block + visible_lines
        except Exception:
            first_block = 0
            last_block = min(total_blocks - 1, 200)
        # 立即高亮可见区域
        try:
            self.highlighter.highlight_blocks_range(first_block, last_block)
        except Exception:
            try:
                # 退回到全量高亮作为容错
                self.highlighter.rehighlight()
            except Exception:
                pass
        # 如果仍有大量未高亮的块，安排后台分批高亮（使用 QTimer 允许事件循环响应）
        remaining_start = last_block + 1
        chunk = 500
        def schedule_chunk(start):
            if start >= total_blocks:
                return
            end = min(total_blocks - 1, start + chunk - 1)
            try:
                self.highlighter.highlight_blocks_range(start, end)
            except Exception:
                pass
            # 继续安排下一批
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(10, lambda: schedule_chunk(end + 1))
        if remaining_start < total_blocks:
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(50, lambda: schedule_chunk(remaining_start))
    
    def load_file_with_highlighting(self, file_path):
        """
        异步或同步加载文件并根据内容或扩展名设置语法高亮。
        小文件采用同步读取（更直观），大文件使用后台线程以避免阻塞UI。
        返回 True 表示开始加载（对于同步读取也返回 True）。
        """
        try:
            size = os.path.getsize(file_path)
        except Exception:
            size = None
        # 小于 1MB 同步读取以避免异步调度问题
        if size is not None and size <= 1_000_000:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.setPlainText(content)
                self.current_file_path = file_path
                detected = detect_file_type(content, file_path)
                self.set_syntax_highlighting_for_format(detected)
                self._last_text_snapshot = content
                return True
            except Exception as e:
                QMessageBox.critical(None, '错误', f'无法打开文件: {str(e)}')
                return False

        # 大文件走后台线程
        def worker():
            content = None
            err = None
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
                # 保存快照
                self._last_text_snapshot = content
            # Schedule on main thread
            try:
                QTimer.singleShot(0, finish)
            except Exception:
                # As a last resort, call directly (may be unsafe but better than silent failure)
                try:
                    finish()
                except Exception:
                    pass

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
        """增强：Tab → 插入 4 个空格，Shift+Tab 反向缩进，回车保留缩进；同时在 HTML/JSON 模式下提供简易补全提示。"""
        from PyQt6.QtCore import Qt as _Qt
        # 处理 Tab / Shift+Tab
        if event.key() == _Qt.Key.Key_Tab and not (event.modifiers() & _Qt.KeyboardModifier.ShiftModifier):
            cursor = self.textCursor()
            if cursor.hasSelection():
                # 对每一行添加缩进
                start = cursor.selectionStart()
                end = cursor.selectionEnd()
                cursor.setPosition(start)
                cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
                start_pos = cursor.position()
                cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
                cursor.movePosition(QTextCursor.MoveOperation.EndOfLine)
                end_pos = cursor.position()
                cursor.setPosition(start_pos)
                # 逐行插入
                while cursor.position() <= end_pos:
                    cursor.insertText('    ')
                    if not cursor.movePosition(QTextCursor.MoveOperation.Down):
                        break
                return
            else:
                self.insertPlainText('    ')
                return
        if event.key() in ( _Qt.Key.Key_Backtab, ) or (event.key() == _Qt.Key.Key_Tab and (event.modifiers() & _Qt.KeyboardModifier.ShiftModifier)):
            # 取消缩进：删除每行前面的4个空格（如果存在）
            cursor = self.textCursor()
            if cursor.hasSelection():
                start = cursor.selectionStart()
                end = cursor.selectionEnd()
                cursor.setPosition(start)
                cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
                start_pos = cursor.position()
                cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
                cursor.movePosition(QTextCursor.MoveOperation.EndOfLine)
                end_pos = cursor.position()
                cursor.setPosition(start_pos)
                while cursor.position() <= end_pos:
                    cursor.select(QTextCursor.SelectionType.LineUnderCursor)
                    line = cursor.selectedText()
                    if line.startswith('    '):
                        # 删除前4空格
                        cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
                        cursor.deleteChar()
                        cursor.deleteChar()
                        cursor.deleteChar()
                        cursor.deleteChar()
                    if not cursor.movePosition(QTextCursor.MoveOperation.Down):
                        break
                return
        # 处理回车自动缩进以及在配对符/标签中按回车时插入空行并缩进
        if event.key() in ( _Qt.Key.Key_Return, _Qt.Key.Key_Enter ):
            cursor = self.textCursor()
            if cursor.hasSelection():
                super().keyPressEvent(event)
                return
            # 获取前后字符
            doc = self.document()
            pos = cursor.position()
            prev_char = doc.characterAt(pos-1) if pos-1 >= 0 else ''
            next_char = doc.characterAt(pos) if pos < doc.characterCount() else ''
            # 获取接下来若干字符用于检测 HTML 关闭标签
            right_text = ''
            if pos < doc.characterCount():
                # 获取当前块剩余文本
                block = cursor.block()
                offset_in_block = pos - block.position()
                right_text = block.text()[offset_in_block:]
                # 如果闭合标签跨块，读取后续块开头
                if right_text.startswith('</'):
                    pass
                else:
                    # also get next block start
                    next_block = block.next()
                    if next_block.isValid():
                        right_text += '\n' + next_block.text()
            # 计算当前行的缩进
            cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
            line = cursor.block().text()
            leading_ws = ''
            for ch in line:
                if ch == ' ':
                    leading_ws += ' '
                elif ch == '\t':
                    leading_ws += '    '
                else:
                    break
            indent_unit = '    '
            # 检查 brace 对或 HTML 标签情形
            pairs = {'{': '}', '[': ']', '(': ')'}
            is_brace_pair = prev_char in pairs and next_char == pairs.get(prev_char)
            is_html_between = False
            try:
                import re as _re
                # left portion ending with '>' and right starts with '</'
                left_block = cursor.block().text()[:pos - cursor.block().position()]
                if left_block.rstrip().endswith('>') and _re.match(r'^\s*</', right_text):
                    is_html_between = True
            except Exception:
                is_html_between = False

            if is_brace_pair or is_html_between:
                # 插入两次换行并添加缩进
                # 插入文本: '\n' + leading_ws + indent_unit + '\n' + leading_ws
                insert_text = '\n' + leading_ws + indent_unit + '\n' + leading_ws
                cursor.insertText(insert_text)
                # 将光标移动到中间缩进后的位置
                new_pos = pos + 1 + len(leading_ws) + len(indent_unit)
                nc = self.textCursor()
                nc.setPosition(new_pos)
                self.setTextCursor(nc)
                return
            # 默认回车行为（保留行缩进）
            super().keyPressEvent(event)
            # 插入原行缩进
            self.insertPlainText(leading_ws)
            return

        # 处理删除配对行为：当删除开括号或闭合括号时自动删除对应配对（无弹窗）
        ch = event.text()
        fmt = getattr(self, 'current_file_format', 'text')
        cursor = self.textCursor()
        pairs = {'{': '}', '[': ']', '(': ')', '"': '"', "'": "'"}
        rev_pairs = {v:k for k,v in pairs.items()}
        # Backspace 自动删除配对
        from PyQt6.QtCore import Qt as _Qt
        if event.key() == _Qt.Key.Key_Backspace and not cursor.hasSelection():
            doc = self.document()
            pos = cursor.position()
            prev_char = doc.characterAt(pos-1) if pos-1 >= 0 else ''
            next_char = doc.characterAt(pos) if pos < doc.characterCount() else ''
            if prev_char in pairs and next_char == pairs[prev_char]:
                # 删除一对
                # 删除后一个（next_char）再删除前一个
                cursor.deleteChar()  # deletes next_char
                cursor.deletePreviousChar()  # deletes prev_char
                return
        # Delete 键在成对位置也删除配对
        if event.key() == _Qt.Key.Key_Delete and not cursor.hasSelection():
            doc = self.document()
            pos = cursor.position()
            next_char = doc.characterAt(pos) if pos < doc.characterCount() else ''
            prev_char = doc.characterAt(pos-1) if pos-1 >= 0 else ''
            if next_char in pairs.values() and prev_char == rev_pairs.get(next_char, None):
                # 删除后一再删除前一
                cursor.deleteChar()
                cursor.deletePreviousChar()
                return

        # 自动补对（括号、引号、花括号等）以及 HTML 标签自动闭合
        ch = event.text()
        if ch in pairs and fmt in ('json','js','javascript','html','htm'):
            # 包裹选择或插入配对
            if cursor.hasSelection():
                sel = cursor.selectedText()
                cursor.insertText(ch + sel + pairs[ch])
                return
            else:
                # 插入 pair 并将光标置于中间
                cursor.insertText(ch + pairs[ch])
                cursor.movePosition(QTextCursor.MoveOperation.Left)
                self.setTextCursor(cursor)
                return

        # HTML 标签自动闭合：在输入 '>' 后检测前面的标签并插入对应的闭合标签（除自闭合和 void tags）
        if ch == '>' and fmt in ('html','htm'):
            # 先执行默认行为（插入 '>')，然后分析当前行
            super().keyPressEvent(event)
            cursor = self.textCursor()
            block = cursor.block()
            line = block.text()
            pos_in_block = cursor.position() - block.position()
            # 截取到当前位置之前的文本
            left = line[:pos_in_block]
            # 匹配 '<tag ...>' 末尾
            import re as _re
            m = _re.search(r'<\s*([a-zA-Z0-9\-]+)([^>]*)>$', left)
            if m:
                tag = m.group(1)
                attrs = m.group(2) or ''
                # 自闭合检测
                if attrs.strip().endswith('/'):
                    return
                void_tags = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
                if tag.lower() in void_tags:
                    return
                # 不在自闭合则插入闭合标签
                closing = f'</{tag}>'
                # 插入并将光标保持在标签内部（即在 '>' 之后）
                cursor.insertText(closing)
                # 将光标移回到插入的闭合标签之前
                new_pos = cursor.position() - len(closing)
                cursor.setPosition(new_pos)
                self.setTextCursor(cursor)
                return

        # 否则保留原行为并提供补全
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