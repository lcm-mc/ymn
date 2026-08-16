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
import logging

from PyQt6.QtWidgets import QPlainTextEdit, QMessageBox, QFileDialog
from PyQt6.QtCore import pyqtSignal, QTimer, Qt
from PyQt6.QtWidgets import QCompleter
from PyQt6.QtCore import QStringListModel
import threading

MAX_AUTO_HIGHLIGHT_LINES = 5000
# 大文件流传输的阈值
LARGE_FILE_STREAM_THRESHOLD = 20 * 1024 * 1024  # 20 MB — 大于这个文件就分块传输
CHUNK_SIZE = 1 * 1024 * 1024  # 1 MB 的块

from PyQt6.QtGui import QTextCursor
import os
import sys
import importlib.util
import re

from language_manager import get_language_manager

def _ui_t(*keys, default=None, **kwargs):
    """便捷获取当前语言的 UI 文案翻译（找不到时回退到 default）"""
    try:
        return get_language_manager().t(*keys, default=default, **kwargs)
    except Exception:
        return default or '.'.join(keys)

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
        # 回退到扩展
        if file_path:
            _, ext = os.path.splitext(file_path)
            return ext.lstrip('.').lower() or 'text'
        return 'text'

    s = content.lstrip()[:2000].lower()
    # HTML 启发式
    if s.startswith('<!doctype') or '<html' in s or s.strip().startswith('<!doctype') or s.strip().startswith('<html') or re.search(r'<\s*[a-zA-Z]+\b', s):
        return 'html'
    # JSON 启发式
    if s.startswith('{') or s.startswith('['):
        try:
            import json
            json.loads(s)
            return 'json'
        except Exception:
            # 如果以 { 或 [ 开头，仍然视作类似 JSON
            return 'json'

    # Shebang 识别（Python 脚本等）
    first_line = s.split('\n', 1)[0]
    if first_line.startswith('#!'):
        if 'python' in first_line:
            return 'py'
        if 'node' in first_line or 'js' in first_line:
            return 'js'
        if 'sh' in first_line or 'bash' in first_line:
            return 'sh'
        if 'sql' in first_line:
            return 'sql'
        if 'perl' in first_line or 'ruby' in first_line:
            return 'text'

    if re.search(r'^(#|>|\* |\-|\d+\.)', s, re.M) or '```' in s:    ## Markdown 启发式（以 #、-、>、``` 开头的行）
        return 'md'
    # 备用：如果有提供扩展，就使用扩展
    if file_path:
        _, ext = os.path.splitext(file_path)
        return ext.lstrip('.').lower() or 'text'
    return 'text'


class AdvancedTextEdit(QPlainTextEdit):
    """
    增强补充：支持后台加载、自动类型识别、受控自动刷新与简单补全
    """
    # 用于将任意可调用调度到主线程执行（线程安全）
    run_in_main_signal = pyqtSignal(object)

    """
    增强型文本编辑器，支持语法高亮和语法检查
    """
    # 定义信号，用于通知语法检查结果
    syntax_check_result = pyqtSignal(bool, list)  # (is_valid, messages)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_file_path = ''
        self.current_file_format = 'text'
        #关注我关注我关注我关注我关注我关注我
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
        # 块关注我B站！

        # 将 run_in_main_signal 连接到执行回调（确保在主线程运行）
        try:
            self.run_in_main_signal.connect(lambda f: f())
        except Exception:
            # 运行时容错：如果连接失败，保持兼容性
            pass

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
            #Noway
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
        # 优先处理 HTML 文件：直接读取完整内容并在主线程设置（避免预览子进程或流式加载导致编辑器空白）
        _, ext = os.path.splitext(file_path)
        ext = ext.lstrip('.').lower()
        if ext in ('html', 'htm'):
            try:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                except Exception:
                    # 回退：二进制读取并替换错误以确保不会抛出
                    with open(file_path, 'rb') as bf:
                        content = bf.read().decode('utf-8', errors='replace')
                in_background_thread = threading.current_thread() is not threading.main_thread()
                if in_background_thread:
                    def finish_in_main():
                        try:
                            logging.debug('finish_in_main(html): 开始在主线程设置文本 (len=%d) for %s', len(content), file_path)
                            self.setPlainText(content)
                            logging.debug('finish_in_main(html): setPlainText 已完成')
                        except Exception:
                            logging.exception('finish_in_main(html): setPlainText 失败')
                        try:
                            self.current_file_path = file_path
                            detected = detect_file_type(content, file_path)
                            self.set_syntax_highlighting_for_format(detected)
                            self._last_text_snapshot = content
                            logging.debug('finish_in_main(html): 语法高亮与路径设置完成')
                        except Exception:
                            logging.exception('finish_in_main(html): 更新格式/路径失败')
                    try:
                        # 从任意线程安全地调度回主线程执行
                        self.run_in_main_signal.emit(finish_in_main)
                    except Exception:
                        logging.debug('run_in_main_signal.emit 失败，退回到直接调用 finish_in_main (html)')
                        try:
                            finish_in_main()
                        except Exception:
                            logging.exception('直接调用 finish_in_main 也失败 (html)')
                    return True
                else:
                    try:
                        self.setPlainText(content)
                        self.current_file_path = file_path
                        detected = detect_file_type(content, file_path)
                        self.set_syntax_highlighting_for_format(detected)
                        self._last_text_snapshot = content
                        return True
                    except Exception as e:
                        QMessageBox.critical(None, _ui_t('messages', 'error', default='错误'), _ui_t('messages', 'file_open_failed', error=str(e), default=f'无法打开文件: {str(e)}'))
                        return False
            except Exception as e:
                QMessageBox.critical(None, _ui_t('messages', 'error', default='错误'), _ui_t('messages', 'file_open_failed', error=str(e), default=f'无法打开文件: {str(e)}'))
                return False

        # 小于 1MB 同步读取以避免异步调度问题
        if size is not None and size <= 1_000_000:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()                                  #这个项目咋样? A.很好 B.非常好 C.我见过最好的项目
                # 如果当前在后台线程中被调用，所有 GUI 操作必须调度回主线程
                in_background_thread = threading.current_thread() is not threading.main_thread()
                if in_background_thread:
                    def finish_in_main():
                        try:
                            logging.debug('finish_in_main: 开始在主线程设置文本 (len=%d) for %s', len(content), file_path)
                            self.setPlainText(content)
                            logging.debug('finish_in_main: setPlainText 已完成')
                        except Exception:
                            logging.exception('finish_in_main: setPlainText 失败')
                        try:
                            self.current_file_path = file_path
                            detected = detect_file_type(content, file_path)
                            self.set_syntax_highlighting_for_format(detected)
                            self._last_text_snapshot = content
                            logging.debug('finish_in_main: 语法高亮与路径设置完成')
                        except Exception:
                            logging.exception('finish_in_main: 更新格式/路径失败')
                    try:
                        # 从任意线程安全地调度回主线程执行
                        self.run_in_main_signal.emit(finish_in_main)
                    except Exception:
                        logging.debug('run_in_main_signal.emit 失败，退回到直接调用 finish_in_main')
                        try:
                            finish_in_main()
                        except Exception:
                            logging.exception('直接调用 finish_in_main 也失败')
                    return True
                else:
                    # 同步在主线程安全执行 GUI 更新
                    try:
                        self.setPlainText(content)
                        self.current_file_path = file_path
                        detected = detect_file_type(content, file_path)
                        self.set_syntax_highlighting_for_format(detected)
                        self._last_text_snapshot = content
                        return True
                    except Exception as e:
                        QMessageBox.critical(None, _ui_t('messages', 'error', default='错误'), _ui_t('messages', 'file_open_failed', error=str(e), default=f'无法打开文件: {str(e)}'))
                        return False
            except Exception as e:
                QMessageBox.critical(None, _ui_t('messages', 'error', default='错误'), _ui_t('messages', 'file_open_failed', error=str(e), default=f'无法打开文件: {str(e)}'))
                return False

        # 大文件处理：如果非常大则以流方式分块加载，避免在内存中一次性创建超大字符串
        try:
            size = os.path.getsize(file_path)
        except Exception:
            size = None

        if size is not None and size > LARGE_FILE_STREAM_THRESHOLD:
            import codecs
            def worker_stream():
                err = None
                first_chunk = True
                decoder = codecs.getincrementaldecoder('utf-8')()
                try:
                    with open(file_path, 'rb') as bf:
                        while True:
                            b = bf.read(CHUNK_SIZE)
                            if not b:
                                break
                            try:
                                text_chunk = decoder.decode(b)
                            except Exception:
                                # 回退：尝试替换错误
                                text_chunk = b.decode('utf-8', errors='replace')
                            def append_chunk(chunk=text_chunk, first=first_chunk):
                                try:
                                    logging.debug('append_chunk: append len=%d first=%s', len(chunk), first)
                                    if first:
                                        # replace initial content
                                        self.setPlainText(chunk)
                                    else:
                                        cursor = self.textCursor()
                                        cursor.movePosition(QTextCursor.MoveOperation.End)
                                        cursor.insertText(chunk)
                                    logging.debug('append_chunk: completed')
                                except Exception:
                                    logging.exception('append_chunk: 追加文本失败')
                            try:
                                # 调度到主线程追加片段
                                self.run_in_main_signal.emit(append_chunk)
                            except Exception:
                                try:
                                    append_chunk()
                                except Exception:
                                    logging.exception('append_chunk 直接追加失败')
                            first_chunk = False
                    # 清空解码器缓冲的字节
                    try:
                        tail = decoder.decode(b'', final=True)
                        if tail:
                            QTimer.singleShot(0, lambda t=tail: self.insertPlainText(t))
                    except Exception:
                        pass
                except Exception as e:
                    err = e
                def finish_stream():
                    if err:
                        QMessageBox.critical(None, _ui_t('messages', 'error', default='错误'), _ui_t('messages', 'file_open_failed', error=str(err), default=f'无法打开文件: {str(err)}'))
                        return
                    # 设置当前路径并根据大小决定高亮显示
                    self.current_file_path = file_path
                    # 使用前 N 个字符来检测类型 — 不要对大文件触发完整高亮
                    try:
                        doc_text = self.document().toPlainText()[:4000]
                    except Exception:
                        doc_text = ''
                    detected = detect_file_type(doc_text, file_path)
                    # 对于大文件，避免大量高亮
                    logging.info(f"大文件已分块加载: {file_path} (size={size}) — 禁用自动高亮以避免卡顿")
                    self.highlighter = None
                    self._last_text_snapshot = None
                try:
                    self.run_in_main_signal.emit(finish_stream)
                except Exception:
                    try:
                        finish_stream()
                    except Exception:
                        logging.exception('finish_stream 直接调用失败')
            threading.Thread(target=worker_stream, daemon=True).start()
            return True

        # 其它大文件但不超出流阈值：采用原先的后台一次性读取（保留现有行为）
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
                    QMessageBox.critical(None, _ui_t('messages', 'error', default='错误'), _ui_t('messages', 'file_open_failed', error=str(err), default=f'无法打开文件: {str(err)}'))
                    return
                self.setPlainText(content)
                self.current_file_path = file_path
                detected = detect_file_type(content, file_path)
                # 优先使用内容识别
                self.set_syntax_highlighting_for_format(detected)
                # 保存快照
                self._last_text_snapshot = content

            # 在主线程上调度
            try:
                # 将 finish 调度到主线程执行
                self.run_in_main_signal.emit(finish)
            except Exception:
                try:
                    finish()
                except Exception:
                    logging.exception('finish 直接调用失败')

        threading.Thread(target=worker, daemon=True).start()
        return True
    
    def save_file(self, file_path=None):
        """
        保存文件，如果提供了路径则使用该路径，否则使用当前文件路径
        """
        save_path = file_path or self.current_file_path
        
        if not save_path:
            logging.warning("保存文件失败: 未指定保存路径")
            return False

        logging.info("开始保存文件: %s", save_path)
        try:
            with open(save_path, 'w', encoding='utf-8') as file:
                file.write(self.toPlainText())
            logging.info("文件保存完成: %s", save_path)
            return True
        except Exception as e:
            logging.exception("保存文件失败: %s", save_path)
            QMessageBox.critical(None, _ui_t('messages', 'error', default='错误'), _ui_t('messages', 'file_save_failed_detail', error=str(e), default=f'无法保存文件: {str(e)}'))   #捷克人我Chovy Mud IDE卖那么贵
                                                                         #虽然确实很好用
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
        logging.debug("设置语法高亮格式: %s", file_format)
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
        logging.debug("语法检查开始: format=%s, length=%d", self.current_file_format, len(content))
        checker = SyntaxChecker()
        is_valid, messages = checker.check_syntax_by_format(self.current_file_format, content)
        logging.debug("语法检查完成: is_valid=%s, messages_count=%d", is_valid, len(messages) if messages else 0)
        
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
        # 处理回车自动缩进（保留当前行缩进）
        if event.key() in ( _Qt.Key.Key_Return, _Qt.Key.Key_Enter ):
            cursor = self.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
            line = cursor.block().text()
            leading_ws = ''
            for ch in line:
                if ch in (' ', '\t'):
                    leading_ws += ' ' if ch == ' ' else '    '
                else:
                    break
            super().keyPressEvent(event)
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
            # 自行插入 '>' 并基于当前行（未插入之前）判断是否需要插入闭合标签
            cursor = self.textCursor()
            block = cursor.block()
            pos_in_block = cursor.position() - block.position()
            left = block.text()[:pos_in_block]
            left_plus = left + '>'
            import re as _re
            m = _re.search(r'<\s*([a-zA-Z0-9\-]+)([^>]*)>$', left_plus)
            # 先插入 '>'
            cursor.insertText('>')
            # 如果匹配到开始标签，且非自闭合/void 则插入闭合标签
            if m:
                tag = m.group(1)
                attrs = m.group(2) or ''
                if not attrs.strip().endswith('/'):
                    void_tags = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
                    if tag.lower() not in void_tags:
                        closing = f'</{tag}>'
                        cursor.insertText(closing)
                        new_pos = cursor.position() - len(closing)
                        cursor.setPosition(new_pos)
                        self.setTextCursor(cursor)
                        return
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
            # 自动弹窗提示已禁用（以前在这里触发补全弹窗），保留未来手动触发的可能性
            pass
        # JSON 补全（常量/常用键）
        elif fmt in ('json','js'):
            # 自动弹窗提示已禁用（以前在这里触发补全弹窗）
            pass
    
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