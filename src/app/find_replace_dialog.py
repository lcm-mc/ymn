"""
Copyright (C) LCM_MC (https://github.com/lcm-mc/ https://gitee.com/liu-chimo/) 2022-2026
Copyright (C) Konrad Müller (https://gitee.com/konard_muller) 2025-2026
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

import re
import bisect
import threading
import time
import logging
from PySide6.QtWidgets import *
from PySide6.QtGui import *
from PySide6.QtCore import *
from language_manager import get_language_manager
from app.app_utils import run_in_background


class FindReplaceDialog(QDialog):
    """查找/替换对话框，搜索与替换在后台线程执行以免卡顿。"""

    search_result_ready = Signal(object)
    replace_result_ready = Signal(object)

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
        # 编辑代计数：全部替换期间用户继续编辑会使代变化，用于放弃用旧快照覆盖
        self._edit_generation = 0
        if self.editor is not None and hasattr(self.editor, 'textChanged'):
            try:
                self.editor.textChanged.connect(self._invalidate_text_cache)
            except Exception:
                pass
        #  对话框关闭时断开与编辑器的连接：否则每个关闭的查找对话框都会永久
        #  留在编辑器的信号连接表里（多次 Ctrl+F 后反复触发已销毁对话框的回调）。
        self.finished.connect(self._detach_editor)
        self.search_result_ready.connect(self._on_search_result_ready)
        self.replace_result_ready.connect(self._on_replace_result_ready)
        self.initUI()

    def _detach_editor(self, *_args):
        """断开与编辑器的 textChanged 连接，避免已关闭的对话框被继续回调。"""
        if self.editor is not None and hasattr(self.editor, 'textChanged'):
            try:
                self.editor.textChanged.disconnect(self._invalidate_text_cache)
            except Exception:
                pass

    def _invalidate_text_cache(self):
        """文本变化时标记缓存失效，并递增编辑代（用于检测替换期间的并发编辑）。"""
        self._text_dirty = True
        self._edit_generation = getattr(self, '_edit_generation', 0) + 1

    def _current_cursor(self):
        """安全获取编辑器光标；编辑器已被销毁（C++ 对象删除）时返回 None。"""
        if self.editor is None:
            return None
        try:
            return self.editor.textCursor()
        except (RuntimeError, AttributeError):
            logging.debug('编辑器已销毁，无法获取光标')
            return None

    def _matches_selected(self, selected, query):
        """判断当前选中文本是否等于查询串（与区分大小写开关一致）。"""
        if not selected:
            return False
        if self.case_checkbox.isChecked():
            return selected == query
        return selected.lower() == query.lower()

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
        self.status_label.setStyleSheet('color: #5f6c7b;')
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
            from PySide6.QtCore import QTimer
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
            #  空匹配（如 a* / (?:) / ^）会产生大量零长度结果并让高亮/替换行为
            #  异常（零宽度 Selection 无法显示，替换会插到同一位置）。直接视为无效。
            try:
                if pattern.match('') is not None and pattern.search('') is not None:
                    probe = pattern.search('')
                    if probe is not None and probe.start() == probe.end():
                        return []
            except Exception:
                pass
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
                    if start == end:
                        continue
                    if (start > 0 and text[start - 1].isalnum()) or (end < n_text and text[end].isalnum()):
                        continue
                    append((start, end))
                    if cap and len(matches) >= cap:
                        break
            else:
                for match in pattern.finditer(text):
                    span = match.span()
                    if span[0] == span[1]:
                        continue
                    append(span)
                    if cap and len(matches) >= cap:
                        break
            return matches

        matches = []
        append = matches.append
        cap = self._match_cap

        if case_on:
            #  区分大小写：无长度问题，沿用快速 str.find
            n = len(query)
            if n == 0:
                return []
            find = text.find
            if whole_on:
                index = 0
                while True:
                    idx = find(query, index)
                    if idx < 0:
                        break
                    before = idx == 0 or not text[idx - 1].isalnum()
                    after = idx + n >= n_text or not text[idx + n].isalnum()
                    if before and after:
                        append((idx, idx + n))
                        if cap and len(matches) >= cap:
                            break
                    index = idx + n
                return matches
            start = 0
            while True:
                idx = find(query, start)
                if idx == -1:
                    break
                append((idx, idx + n))
                if cap and len(matches) >= cap:
                    break
                start = idx + n
            return matches

        #  忽略大小写：用 re（IGNORECASE）在原串上匹配，避免 lower() 长度变化
        #  （如 'İ'）导致匹配位置与原串偏移错位。
        pattern = re.compile(re.escape(query), re.IGNORECASE)
        if whole_on:
            for m in pattern.finditer(text):
                s, e = m.span()
                if s == e:
                    continue
                if (s > 0 and text[s - 1].isalnum()) or (e < n_text and text[e].isalnum()):
                    continue
                append((s, e))
                if cap and len(matches) >= cap:
                    break
            return matches
        for m in pattern.finditer(text):
            s, e = m.span()
            if s == e:
                continue
            append((s, e))
            if cap and len(matches) >= cap:
                break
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
            cursor = self._current_cursor()
            if cursor is None:
                return
            cur_start = cursor.selectionStart()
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
            cursor = self._current_cursor()
            if cursor is None:
                return
            cur_start = cursor.selectionStart()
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
        """返回第一个匹配 start >= position 的索引；无则 0（循环）。

        _matches 由 _collect_matches 按顺序生成（起点升序），因此可用二分查找，
        避免在匹配数很大时（上限 10 万）每次「查找下一个」都线性扫描。
        """
        matches = self._matches
        if not matches:
            return 0
        i = bisect.bisect_left(matches, (position, -1))
        return i if i < len(matches) else 0

    def _prev_index_from(self, position):
        """返回最后一个匹配 start < position 的索引；无则最后一个（循环）。"""
        matches = self._matches
        if not matches:
            return -1
        i = bisect.bisect_left(matches, (position, -1))
        return i - 1 if i > 0 else len(matches) - 1

    def _go_to_match(self, index, loop=False):
        """定位到第 index 个匹配，更新索引与状态栏。"""
        matches = self._matches
        if not matches:
            self.status_label.setText(self.lang_mgr.t('messages', 'no_matches_found', default='未找到匹配项'))
            return
        #  编辑器可能在对话框打开期间被关闭/销毁（多标签），此时不要再操作它
        if self.editor is None:
            self.status_label.setText(self.lang_mgr.t('messages', 'error', default='错误') + ': ' + self.lang_mgr.t('messages', 'editor_missing', default='编辑器不可用'))
            return
        index = index % len(matches)
        self._match_index = index
        start, end = matches[index]
        try:
            cursor = self.editor.textCursor()
            cursor.setPosition(start)
            cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
            self.editor.setTextCursor(cursor)
            self.editor.centerCursor()
        except RuntimeError:
            #  底层 C++ 对象已删除
            logging.debug('编辑器已销毁，跳过定位')
            return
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
            fmt.setBackground(QColor('#ffd54f'))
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
        cur_fmt_amber = QTextCharFormat(); cur_fmt_amber.setBackground(QColor('#ffd54f'))
        fmt_yellow = QTextCharFormat(); fmt_yellow.setBackground(QColor('#fff59d'))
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
        cursor = self._current_cursor()
        if cursor is None:
            return
        cur_start = cursor.selectionStart()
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

        cursor = self._current_cursor()
        if cursor is None:
            return
        if cursor.hasSelection():
            sel = cursor.selectedText()
            if self._matches_selected(sel, query):
                self._do_replace_current(cursor, replace_text)
                return

        #  没有选中匹配：先确保有匹配列表（若过期/为空则同步收集一次），
        #  直接定位到下一处再替换，避免依赖异步 findNext() 的时序导致首次点击无效。
        if not self._matches or self._query != query:
            text = self._get_text()
            self._matches = self._collect_matches(text, query, self._grab_options())
            self._query = query
            self._match_index = -1
        if not self._matches:
            self.status_label.setText(self.lang_mgr.t('messages', 'no_matches_found', default='未找到匹配项'))
            return
        cur = self._current_cursor()
        if cur is None:
            return
        self._go_to_match(self._next_index_from(cur.selectionStart()))
        cursor = self._current_cursor()
        if cursor is not None and cursor.hasSelection():
            self._do_replace_current(cursor, replace_text)

    def _do_replace_current(self, cursor, replace_text):
        """执行替换并把光标放到替换文本尾部，随后后台重搜并定位下一个匹配。"""
        cursor.insertText(replace_text)
        self._cached_text = None
        self._text_dirty = True
        #  替换后匹配坐标失效，后台重搜全文（避免在大文件上同步重搜卡界面）
        query = self.search_edit.text().strip()
        text = self._get_text()
        options = self._grab_options()
        self._search_generation += 1
        gen = self._search_generation

        def _worker():
            return self._collect_matches(text, query, options)

        def _done(matches):
            if gen != self._search_generation:
                return  # 期间又发起了新的搜索/替换，丢弃过期结果
            self._query = query
            self._matches = matches
            self._match_index = -1
            if matches:
                cur = self._current_cursor()
                nxt = self._next_index_from(cur.selectionStart()) if cur is not None else 0
                self._go_to_match(nxt)
                self.status_label.setText(
                    self.lang_mgr.t('messages', 'replace_success', default='已替换当前匹配项') + ' · ' +
                    self.lang_mgr.t('messages', 'match_index_status', default='第 {cur}/{total} 处').format(cur=nxt + 1, total=len(matches)))
            else:
                self._clear_highlight()
                self.status_label.setText(self.lang_mgr.t('messages', 'replace_success', default='已替换当前匹配项'))

        run_in_background(_worker, on_done=_done)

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
        #  记录当前编辑代：替换期间用户继续编辑（代变化）则放弃用旧快照覆盖，避免数据丢失
        gen = self._edit_generation
        worker = threading.Thread(target=self._replace_all_worker, args=(query, replace_text, text, options, gen), daemon=True)
        worker.start()

    def _replace_all_worker(self, query, replace_text, original, options, gen=None):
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
                self.replace_result_ready.emit({'count': 0, 'text': original, 'gen': gen})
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
                #  整词替换：用 re 在原串上匹配（IGNORECASE 不改变偏移），逐段拼接，
                #  避免 lower() 长度变化（如 'İ'）导致切片位置错位。
                flags = 0 if case_on else re.IGNORECASE
                pattern = re.compile(re.escape(query), flags)
                result_parts = []
                cursor = 0
                n_orig = len(original)
                for m in pattern.finditer(original):
                    s, e = m.span()
                    if s == e:
                        continue
                    before_ok = s == 0 or not original[s - 1].isalnum()
                    after_ok = e >= n_orig or not original[e].isalnum()
                    if before_ok and after_ok:
                        result_parts.append(original[cursor:s])
                        result_parts.append(replace_text)
                        cursor = e
                        count += 1
                result_parts.append(original[cursor:])
                replaced_text = ''.join(result_parts)
            else:
                if case_on:
                    count = original.count(query)
                    replaced_text = original.replace(query, replace_text)
                else:
                    #  忽略大小写：替换串一律按字面处理（lambda），避免 \1/\g<1> 被
                    #  当作反向引用模板抛 re.PatternError 导致后台线程崩溃。
                    pattern_text = re.escape(query)
                    replaced_text, count = re.subn(
                        pattern_text, lambda m: replace_text, original, flags=re.IGNORECASE)

        t1 = time.time()
        logging.debug(f"替换完成: query={query!r} count={count} time={t1-t0:.3f}s")
        self.replace_result_ready.emit({'count': count, 'text': replaced_text, 'gen': gen})

    def _on_replace_result_ready(self, payload):
        count = payload.get('count', 0)
        text = payload.get('text', '')
        gen = payload.get('gen')
        if gen is not None and gen != self._edit_generation:
            #  替换期间用户继续编辑过，放弃用旧快照覆盖，避免数据丢失
            self.status_label.setText(self.lang_mgr.t('messages', 'replace_aborted_changed', default='文本已变化，全部替换已取消'))
            return
        if count == 0:
            self.status_label.setText(self.lang_mgr.t('messages', 'no_matches_found', default='未找到匹配项')) # 提示
            return
        if self.editor is None:
            return
        #  setPlainText 会重置文档 modified 标志；若不重新置位，
        #  大文件（软分段加载、_raw_content 存在）保存时会原样写回原始内容，
        #  导致替换结果静默丢失。
        try:
            self.editor.setPlainText(text)
            self.editor.document().setModified(True)
        except RuntimeError:
            logging.debug('编辑器已销毁，跳过替换结果应用')
            return
        #  文本已被整体替换：本地缓存的快照必须立即失效，否则下一次
        #  _get_text() 仍返回替换前的旧文本（缓存依赖 textChanged 信号，
        #  但 setPlainText 后缓存标志可能尚未被置脏）。
        self._cached_text = None
        self._text_dirty = True
        #  替换后所有匹配坐标失效，清空匹配列表与高亮
        self._matches = []
        self._match_index = -1
        self._clear_highlight()
        #  语言包里的 replace_all_success 通常已含 {count} 占位符，直接格式化即可；
        #  原实现又在后面追加一次「（N 处）」，会出现「已替换 5 处（5 处）」的重复。
        try:
            msg = self.lang_mgr.t('messages', 'replace_all_success', count=count,
                                  default=f'已替换 {count} 处匹配')
        except Exception:
            msg = f'已替换 {count} 处匹配'
        self.status_label.setText(msg)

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


