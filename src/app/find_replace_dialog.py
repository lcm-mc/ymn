"""
Copyright (C) LCM_MC(https://github.com/lcm-mc/ https://gitee.com/liu-chimo/) 2022-2026
Copyright (C) Konrad Müller(https://gitee.com/konard_muller) 2025-2026
Copyright (C) LCMLCMLCM_(https://github.com/LCMLCMLCMLCMM/) 2022-2023
This program is free software. You can redistribute it and/or modify it
under the terms of the WTFPL (Do What The F**k You Want To Public License),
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
import threading
import time
import logging
from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *
from language_manager import get_language_manager


class FindReplaceDialog(QDialog):
    """查找/替换对话框，搜索与替换在后台线程执行以免卡顿。"""

    search_result_ready = pyqtSignal(object)
    replace_result_ready = pyqtSignal(object)

    def __init__(self, parent=None, editor=None, replace_mode=False):
        super().__init__(parent)
        self.parent_window = parent
        self.lang_mgr = get_language_manager()
        self.editor = editor or getattr(parent, 'text_edit', None)
        self.replace_mode = replace_mode
        self._last_result = None
        #  优化：维护完整匹配列表与当前索引，支持高亮全部/循环导航/第N处状态
        self._matches = []          #  [(start, end), ...]
        self._match_index = -1      #  当前匹配在 _matches 内的索引（-1 无）
        self._query = ''
        #  性能：搜索代计数器用于丢弃过期后台搜索结果；高亮数量上限避免卡顿
        self._search_generation = 0
        self._highlight_limit = 2000
        #  性能：匹配收集上限——避免超长文本/高频词产生数百万条匹配拖慢查找
        self._match_cap = 100000
        #  性能：文本快照缓存——文本未变化时避免重复 toPlainText()（长文本复制是主要开销）
        self._cached_text = None
        self._text_dirty = False
        if self.editor is not None and hasattr(self.editor, 'textChanged'):
            try:
                self.editor.textChanged.connect(self._invalidate_text_cache)
            except Exception:
                pass
        self.search_result_ready.connect(self._on_search_result_ready)
        self.replace_result_ready.connect(self._on_replace_result_ready)
        self.initUI()

    def _invalidate_text_cache(self):
        """文本变化时标记缓存失效。"""
        self._text_dirty = True

    def _get_text(self):
        """获取编辑器文本，带快照缓存（文本未变化时直接复用）。"""
        if self.editor is None:
            return ''
        if self._text_dirty or self._cached_text is None:
            self._cached_text = self.editor.toPlainText()
            self._text_dirty = False
        return self._cached_text        # awa

    def initUI(self):
        self.setWindowTitle(self.lang_mgr.t('dialogs', 'find_replace', default='查找和替换'))
        self.resize(440, 210)
        self.setModal(False)
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)

        layout = QVBoxLayout(self)
        form = QGridLayout()

        self.search_label = QLabel(self.lang_mgr.t('dialogs', 'find', default='查找:'))
        self.search_edit = QLineEdit()          # 西那母撇
        self.search_edit.returnPressed.connect(self.findNext)
        self.search_edit.textChanged.connect(self._on_query_changed)
        form.addWidget(self.search_label, 0, 0)
        form.addWidget(self.search_edit, 0, 1)

        self.replace_label = QLabel(self.lang_mgr.t('dialogs', 'replace', default='替换为:'))
        self.replace_edit = QLineEdit()
        form.addWidget(self.replace_label, 1, 0)
        form.addWidget(self.replace_edit, 1, 1)
        self.replace_label.setVisible(self.replace_mode)
        self.replace_edit.setVisible(self.replace_mode)

        self.case_checkbox = QCheckBox(self.lang_mgr.t('dialogs', 'match_case', default='区分大小写'))
        self.whole_word_checkbox = QCheckBox(self.lang_mgr.t('dialogs', 'whole_word', default='全词匹配'))
        self.regex_checkbox = QCheckBox(self.lang_mgr.t('dialogs', 'regex', default='正则表达式'))
        #  选项变化时自动重新搜索 + 更新高亮
        for cb in (self.case_checkbox, self.whole_word_checkbox, self.regex_checkbox):
            cb.toggled.connect(lambda _=None: self._on_options_changed())

        options_layout = QHBoxLayout()
        options_layout.addWidget(self.case_checkbox)
        options_layout.addWidget(self.whole_word_checkbox)
        options_layout.addWidget(self.regex_checkbox)
        form.addLayout(options_layout, 2, 0, 1, 2)

        layout.addLayout(form)

        self.status_label = QLabel(self.lang_mgr.t('status_bar', 'ready', default='就绪'))
        self.status_label.setStyleSheet('color: # 5f6c7b;')
        layout.addWidget(self.status_label)

        button_layout = QHBoxLayout()
        prev_btn = QPushButton(self.lang_mgr.t('dialogs', 'find_previous', default='上一个'))
        prev_btn.clicked.connect(self.findPrevious)
        button_layout.addWidget(prev_btn)

        self.find_btn = QPushButton(self.lang_mgr.t('dialogs', 'find_next', default='查找下一个'))
        self.find_btn.clicked.connect(self.findNext)
        button_layout.addWidget(self.find_btn)

        self.highlight_btn = QPushButton(self.lang_mgr.t('dialogs', 'highlight_all', default='全部高亮'))
        self.highlight_btn.setCheckable(True)
        self.highlight_btn.clicked.connect(self._toggle_highlight)
        button_layout.addWidget(self.highlight_btn)

        self.replace_btn = QPushButton(self.lang_mgr.t('dialogs', 'replace', default='替换'))
        self.replace_btn.clicked.connect(self.replaceCurrent)
        button_layout.addWidget(self.replace_btn)

        self.replace_all_btn = QPushButton(self.lang_mgr.t('dialogs', 'replace_all', default='全部替换'))
        self.replace_all_btn.clicked.connect(self.replaceAll)
        button_layout.addWidget(self.replace_all_btn)

        self.close_btn = QPushButton(self.lang_mgr.t('dialogs', 'close', default='关闭'))
        self.close_btn.clicked.connect(self.close)
        button_layout.addWidget(self.close_btn)
        layout.addLayout(button_layout)

        if self.replace_mode:
            self.setWindowTitle(self.lang_mgr.t('dialogs', 'replace', default='替换'))
            self.find_btn.setText(self.lang_mgr.t('dialogs', 'find_next', default='查找下一个'))
            self.replace_btn.setText(self.lang_mgr.t('dialogs', 'replace', default='替换'))

        #  快捷键：F3 下一个 / Shift+F3 上一个 / Ctrl+Enter 下一个 / Shift+Enter 上一个
        for shortcut, slot in (
            ('F3', self.findNext),
            ('Shift+F3', self.findPrevious),
            ('Ctrl+Return', self.findNext),
            ('Shift+Return', self.findPrevious),
        ):
            action = QAction(self)
            action.setShortcut(shortcut)
            action.triggered.connect(slot)
            self.addAction(action)

        self.search_edit.setFocus()

    #  -- 选项 / 输入变化自动重搜 ----------------------------------------
    def _on_query_changed(self, _text):
        self._schedule_research()

    def _on_options_changed(self):
        self._schedule_research()

    def _schedule_research(self):
        query = self.search_edit.text().strip()
        if not query:
            self._clear_search_state()
            return
        #  输入防抖：延迟 250ms 自动搜索并高亮
        try:
            self._research_timer.timeout.disconnect()
        except Exception:
            pass
        if not hasattr(self, '_research_timer'):
            from PyQt6.QtCore import QTimer
            self._research_timer = QTimer(self)
            self._research_timer.setSingleShot(True)
            self._research_timer.timeout.connect(self._do_research)
        self._research_timer.start(250)

    def _do_research(self):
        """静默重搜（后台线程执行，避免大文件卡 UI）：更新匹配列表与计数。"""
        query = self.search_edit.text().strip()
        if not query:
            return
        #  代 +1：使任何进行中的旧搜索结果作废
        self._search_generation += 1
        gen = self._search_generation
        #  主线程取文本和选项（避免后台线程访问 QWidget），线程只处理纯字符串
        text = self._get_text()
        options = self._grab_options()
        self.status_label.setText(self.lang_mgr.t('status_bar', 'searching', default='正在查找...'))
        worker = threading.Thread(target=self._search_worker, args=(query, text, True, gen, False, options), daemon=True)
        worker.start()

    def _match_status_text(self, matches, idx):
        total = len(matches)
        prefix_t = self.lang_mgr.t('messages', 'matches_found', default='已找到')
        if idx is None or idx < 0:
            return f'{prefix_t} {total} 处'
        cur = idx + 1
        return self.lang_mgr.t('messages', 'match_index_status', default='第 {cur}/{total} 处').format(cur=cur, total=total)

    def _grab_options(self):
        """在主线程抓取搜索选项（供后台线程使用，避免跨线程访问控件）。"""
        return {
            'regex': self.regex_checkbox.isChecked(),
            'case': self.case_checkbox.isChecked(),
            'whole': self.whole_word_checkbox.isChecked(),
        }

    def _collect_matches(self, text, query, _opt=None):
        #  选项优先用传入 dict（后台线程用），否则从控件读取（主线程用）
        if _opt is None:
            regex_on = self.regex_checkbox.isChecked()
            case_on = self.case_checkbox.isChecked()
            whole_on = self.whole_word_checkbox.isChecked()
        else:
            regex_on = _opt.get('regex', False)
            case_on = _opt.get('case', False)
            whole_on = _opt.get('whole', False)

        if regex_on:
            flags = 0 if case_on else re.IGNORECASE
            try:
                pattern = re.compile(query, flags)
            except re.error:
                return []
        else:
            pattern = query

        n_text = len(text)

        #  正则表达式搜索
        if regex_on:
            matches = []
            append = matches.append
            cap = self._match_cap
            if whole_on:
                for match in pattern.finditer(text):
                    start, end = match.span()
                    if (start > 0 and text[start - 1].isalnum()) or (end < n_text and text[end].isalnum()):
                        continue
                    append((start, end))
                    if cap and len(matches) >= cap:
                        break
            else:
                for match in pattern.finditer(text):
                    append(match.span())
                    if cap and len(matches) >= cap:
                        break
            return matches

        #  忽略大小写时避免重复调用 lower()：一次归一化
        if case_on:
            source = text
            needle = query
        else:
            source = text.lower()
            needle = query.lower()

        n = len(needle)
        matches = []
        append = matches.append
        find = source.find

        if whole_on:
            #  整词：边界判断使用原生 isalnum（完整 Unicode 支持）
            index = 0
            cap = self._match_cap
            while True:
                idx = find(needle, index)
                if idx < 0:
                    break
                before = idx == 0 or not source[idx - 1].isalnum()
                after = idx + n >= n_text or not source[idx + n].isalnum()
                if before and after:
                    append((idx, idx + n))
                    if cap and len(matches) >= cap:
                        break
                index = idx + n
            return matches

        #  普通匹配：find 循环已是最快的 C 实现
        if n == 0:
            return []
        start = 0
        cap = self._match_cap
        while True:
            idx = find(needle, start)
            if idx == -1:
                break
            append((idx, idx + n))
            if cap and len(matches) >= cap:
                break
            start = idx + n
        return matches


    def findNext(self):
        query = self.search_edit.text().strip()
        if not query:
            self.status_label.setText(self.lang_mgr.t('messages', 'empty_search', default='请输入要查找的内容'))
            return
        if self.editor is None:
            self.status_label.setText(self.lang_mgr.t('messages', 'error', default='错误') + ': ' + self.lang_mgr.t('messages', 'editor_missing', default='编辑器不可用'))
            return

        #  若已有当前结果（query/size 匹配），直接按下一次（循环）
        if self._matches and self._query == query:
            matches = self._matches
            cur_start = self.editor.textCursor().selectionStart()
            #  指向严格大于当前匹配起点（光标）的下一个；若用当前索引则 +1
            if 0 <= self._match_index < len(matches) and matches[self._match_index][0] <= cur_start:
                nxt = (self._match_index + 1) % len(matches)
            else:
                nxt = self._next_index_from(cur_start)
            self._go_to_match(nxt, loop=True)
            return

        self.status_label.setText(self.lang_mgr.t('status_bar', 'searching', default='正在查找...'))
        self._search_generation += 1
        gen = self._search_generation
        text = self._get_text()
        options = self._grab_options()
        worker = threading.Thread(target=self._search_worker, args=(query, text, True, gen, True, options), daemon=True)
        worker.start()

    def findPrevious(self):
        query = self.search_edit.text().strip()
        if not query:
            self.status_label.setText(self.lang_mgr.t('messages', 'empty_search', default='请输入要查找的内容'))
            return
        if self.editor is None:
            self.status_label.setText(self.lang_mgr.t('messages', 'error', default='错误') + ': ' + self.lang_mgr.t('messages', 'editor_missing', default='编辑器不可用'))
            return

        if self._matches and self._query == query:
            matches = self._matches
            cur_start = self.editor.textCursor().selectionStart()
            prev = self._prev_index_from(cur_start)
            self._go_to_match(prev, loop=True)
            return

        self.status_label.setText(self.lang_mgr.t('status_bar', 'searching', default='正在查找...'))
        self._search_generation += 1
        gen = self._search_generation
        text = self._get_text()
        options = self._grab_options()
        worker = threading.Thread(target=self._search_worker, args=(query, text, False, gen, True, options), daemon=True)
        worker.start()

    def _next_index_from(self, position):
        """返回第一个匹配 start >= position 的索引；无则 0（循环）。"""
        for i, (s, e) in enumerate(self._matches):
            if s >= position:
                return i
        return 0

    def _prev_index_from(self, position):
        """返回最后一个匹配 start < position 的索引；无则最后一个（循环）。"""
        for i in range(len(self._matches) - 1, -1, -1):
            if self._matches[i][0] < position:
                return i
        return len(self._matches) - 1

    def _go_to_match(self, index, loop=False):
        """定位到第 index 个匹配，更新索引与状态栏。"""
        matches = self._matches
        if not matches:
            self.status_label.setText(self.lang_mgr.t('messages', 'no_matches_found', default='未找到匹配项'))
            return
        index = index % len(matches)
        self._match_index = index
        start, end = matches[index]
        cursor = self.editor.textCursor()
        cursor.setPosition(start)
        cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
        self.editor.setTextCursor(cursor)
        self.editor.centerCursor()
        #  高亮：开关开启则高亮全部，否则仅高亮当前匹配作导航反馈
        if self.highlight_btn.isChecked():
            self._refresh_highlight()
        else:
            self._highlight_current_only()
        total = len(matches)
        cur = index + 1
        msg = self.lang_mgr.t('messages', 'match_index_status', default='第 {cur}/{total} 处').format(cur=cur, total=total)
        self.status_label.setText(msg)

    def _highlight_current_only(self):
        """仅高亮当前匹配。"""
        editor = self.editor
        if editor is None:
            return
        doc = editor.document()
        selections = []
        i = self._match_index
        if 0 <= i < len(self._matches):
            s, e = self._matches[i]
            extra = QTextEdit.ExtraSelection()
            fmt = QTextCharFormat()
            fmt.setBackground(QColor('# ffd54f'))
            extra.format = fmt
            cur = QTextCursor(doc)
            cur.setPosition(s)
            cur.setPosition(e, QTextCursor.MoveMode.KeepAnchor)
            extra.cursor = cur
            selections.append(extra)
        editor.setExtraSelections(selections)

    def _clear_search_state(self):
        self._matches = []
        self._match_index = -1
        self._query = ''
        self._clear_highlight()
        self.status_label.setText(self.lang_mgr.t('status_bar', 'ready', default='就绪'))

    #  -- 高亮 -------------------------------------------------------------
    def _toggle_highlight(self, checked):
        if checked:
            self._refresh_highlight()
            if not self._matches:
                self.status_label.setText(self.lang_mgr.t('messages', 'no_matches_found', default='未找到匹配项'))
        else:
            self._clear_highlight()

    def _refresh_highlight(self):
        """高亮全部匹配；当前匹配用更醒目的颜色。超出上限只显示前 N 条，当前匹配始终包含。"""
        editor = self.editor
        if editor is None:
            return
        doc = editor.document() if hasattr(editor, 'document') else None
        if doc is None:
            return
        limit = self._highlight_limit
        matches = self._matches
        total = len(matches)
        current = self._match_index

        #  决定要渲染的匹配：优先当前匹配，其余截取前 limit 条
        indexes = list(range(min(total, limit)))
        if 0 <= current < total and current not in indexes:
            indexes.append(current)

        selections = []
        cur_fmt_amber = QTextCharFormat(); cur_fmt_amber.setBackground(QColor('# ffd54f'))
        fmt_yellow = QTextCharFormat(); fmt_yellow.setBackground(QColor('# fff59d'))
        for i in indexes:
            s, e = matches[i]
            extra = QTextEdit.ExtraSelection()
            extra.format = cur_fmt_amber if i == current else fmt_yellow
            cur = QTextCursor(doc)
            cur.setPosition(s)
            cur.setPosition(e, QTextCursor.MoveMode.KeepAnchor)
            extra.cursor = cur
            selections.append(extra)
        editor.setExtraSelections(selections)

    def _clear_highlight(self):
        if self.editor is not None:
            try:
                self.editor.setExtraSelections([])
            except Exception:
                pass

    def _search_worker(self, query, text, forward, gen, locate=True, options=None):
        t0 = time.time()
        matches = self._collect_matches(text, query, options)
        t1 = time.time()
        logging.debug(f"搜索完成: query={query!r} count={len(matches)} time={t1-t0:.3f}s")
        self.search_result_ready.emit(
            {'count': len(matches), 'matches': matches, 'query': query,
             'forward': forward, 'gen': gen, 'locate': locate})

    def _on_search_result_ready(self, payload):
        #  丢弃过期结果（用户又输入了新内容或触发新搜索）
        if payload.get('gen') is not None and payload.get('gen') != self._search_generation:
            return
        count = payload.get('count', 0)
        matches = payload.get('matches') or []
        self._query = payload.get('query', '')
        self._matches = matches
        self._match_index = -1

        if count == 0:
            self._clear_highlight()
            self.status_label.setText(self.lang_mgr.t('messages', 'no_matches_found', default='未找到匹配项'))
            return

        #  自动重搜（locate=False）只更新列表/计数/高亮，不移动光标
        if not payload.get('locate', True):
            self.status_label.setText(self._match_status_text(matches, -1))
            if self.highlight_btn.isChecked():
                self._refresh_highlight()
            return

        forward = payload.get('forward', True)
        #  定位：以当前光标为准找第一个（向后/向前）
        cur_start = self.editor.textCursor().selectionStart()
        if forward:
            index = self._next_index_from(cur_start)
        else:
            index = self._prev_index_from(cur_start)
        self._go_to_match(index)

    def replaceCurrent(self):
        query = self.search_edit.text().strip()
        replace_text = self.replace_edit.text()
        if not query:
            self.status_label.setText(self.lang_mgr.t('messages', 'empty_search', default='请输入要查找的内容'))
            return
        if self.editor is None:
            self.status_label.setText(self.lang_mgr.t('messages', 'error', default='错误') + ': ' + self.lang_mgr.t('messages', 'editor_missing', default='编辑器不可用'))
            return

        cursor = self.editor.textCursor()
        if cursor.hasSelection():
            sel = cursor.selectedText()
            if sel and (sel == query or (not self.case_checkbox.isChecked() and sel.lower() == query.lower())):
                self._do_replace_current(cursor, replace_text)
                return

        #  没有选中匹配：先定位下一个匹配再替换
        self.findNext()
        cursor = self.editor.textCursor()
        if cursor.hasSelection():
            sel = cursor.selectedText()
            if sel and (sel == query or (not self.case_checkbox.isChecked() and sel.lower() == query.lower())):
                self._do_replace_current(cursor, replace_text)

    def _do_replace_current(self, cursor, replace_text):
        """执行替换并把光标放到替换文本尾部，随后重新搜索并定位下一个匹配。"""
        cursor.insertText(replace_text)
        #  替换后匹配坐标失效，重新搜索并从当前光标位置向后定位下一个
        query = self.search_edit.text().strip()
        text = self._get_text()
        matches = self._collect_matches(text, query, self._grab_options())
        self._query = query
        self._matches = matches
        if matches:
            pos = self.editor.textCursor().selectionStart()
            nxt = self._next_index_from(pos)
            self._go_to_match(nxt)
            self.status_label.setText(
                self.lang_mgr.t('messages', 'replace_success', default='已替换当前匹配项') + ' · ' +
                self.lang_mgr.t('messages', 'match_index_status', default='第 {cur}/{total} 处').format(cur=nxt + 1, total=len(matches)))
        else:
            self._clear_highlight()
            self.status_label.setText(self.lang_mgr.t('messages', 'replace_success', default='已替换当前匹配项'))

    def replaceAll(self):
        query = self.search_edit.text().strip()
        replace_text = self.replace_edit.text()
        if not query:
            self.status_label.setText(self.lang_mgr.t('messages', 'empty_search', default='请输入要查找的内容'))
            return
        if self.editor is None:
            self.status_label.setText(self.lang_mgr.t('messages', 'error', default='错误') + ': ' + self.lang_mgr.t('messages', 'editor_missing', default='编辑器不可用'))
            return

        self.status_label.setText(self.lang_mgr.t('status_bar', 'replacing', default='正在替换...'))
        #  主线程预取文本与选项（避免后台线程访问 QWidget / 重复 toPlainText）
        text = self._get_text()
        options = self._grab_options()
        worker = threading.Thread(target=self._replace_all_worker, args=(query, replace_text, text, options), daemon=True)
        worker.start()

    def _replace_all_worker(self, query, replace_text, original, options):
        t0 = time.time()
        regex_on = options.get('regex', False)
        case_on = options.get('case', False)
        whole_on = options.get('whole', False)
        replaced_text = original
        count = 0

        if regex_on:
            flags = 0 if case_on else re.IGNORECASE
            try:
                pattern = re.compile(query, flags)
            except re.error:
                self.replace_result_ready.emit({'count': 0, 'text': original})
                return
            #  正则：替换串含反向引用（$1 等）才用 lambda expand；否则 subn 一次扫描
            try:
                if re.search(r'\\(\d+)|\\g<|\\g\{', replace_text):
                    def repl(match):
                        nonlocal count
                        count += 1
                        return match.expand(replace_text)
                    replaced_text = pattern.sub(repl, original)
                else:
                    replaced_text, count = pattern.subn(replace_text, original)
            except Exception:
                def repl(match):
                    nonlocal count
                    count += 1
                    return match.expand(replace_text)
                replaced_text = pattern.sub(repl, original)
        else:
            if whole_on:
                #  整词替换：isalnum（Unicode 感知）逐段拼接
                result_parts = []
                cursor = 0
                if case_on:
                    text_source = original
                    query_source = query
                else:
                    text_source = original.lower()
                    query_source = query.lower()
                n = len(query_source)
                n_src = len(text_source)
                while True:
                    idx = text_source.find(query_source, cursor)
                    if idx < 0:
                        break
                    before_ok = idx == 0 or not text_source[idx - 1].isalnum()
                    after_ok = idx + n >= n_src or not text_source[idx + n].isalnum()
                    if before_ok and after_ok:
                        result_parts.append(original[cursor:idx])
                        result_parts.append(replace_text)
                        cursor = idx + len(query)
                        count += 1
                        continue
                    result_parts.append(original[cursor:idx + len(query)])
                    cursor = idx + len(query)
                result_parts.append(original[cursor:])
                replaced_text = ''.join(result_parts)
            else:
                if case_on:
                    count = original.count(query)
                    replaced_text = original.replace(query, replace_text)
                else:
                    #  忽略大小写：subn 一次扫描既替换又计数（比 findall+sub 快近一倍）
                    pattern_text = re.escape(query)
                    replaced_text, count = re.subn(pattern_text, replace_text, original, flags=re.IGNORECASE)

        t1 = time.time()
        logging.debug(f"替换完成: query={query!r} count={count} time={t1-t0:.3f}s")
        self.replace_result_ready.emit({'count': count, 'text': replaced_text})

    def _on_replace_result_ready(self, payload):
        count = payload.get('count', 0)
        text = payload.get('text', '')
        if count == 0:
            self.status_label.setText(self.lang_mgr.t('messages', 'no_matches_found', default='未找到匹配项')) # 提示
            return
        #  记录替换前的光标位置与滚动，尽量保持视口稳定
        before_pos = self.editor.textCursor().position() if self.editor else 0
        self.editor.setPlainText(text)
        #  setPlainText 会重置文档 modified 标志；若不重新置位，
        #  大文件（软分段加载、_raw_content 存在）保存时会原样写回原始内容，
        #  导致替换结果静默丢失。
        self.editor.document().setModified(True)
        #  替换后所有匹配坐标失效，清空匹配列表与高亮
        self._matches = []
        self._match_index = -1
        self._clear_highlight()
        msg = self.lang_mgr.t('messages', 'replace_all_success', default='已替换全部匹配项').format(count=count) \
            if hasattr(self.lang_mgr, 't') else f'已替换 {count} 处匹配'
        self.status_label.setText(f'{msg}（{count} 处）')

    def closeEvent(self, event):
        #  关闭对话框时移除高亮，避免残留
        try:
            self._clear_search_state()
        except Exception:
            self._clear_highlight()
        super().closeEvent(event)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            return
        super().keyPressEvent(event)


