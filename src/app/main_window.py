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

import sys
import os
import re
import threading
import time
import logging
import subprocess
import shutil
import platform
from logging.handlers import RotatingFileHandler
from PySide6.QtWidgets import *
from PySide6.QtGui import *
from PySide6.QtCore import *
from lib_1.advanced_text_edit import *
from lib_2.syntax_checker import *
from lib_2.syntax_checker import SyntaxChecker
from lib_1.config_manager import *
from lib_1.plugin_manager import *
from lib_1 import plugin_manager
from lib_1.preview_window import PreviewPanel
from lib_1.system_integration import *
from language_manager import *
from language_manager import get_language_manager
from app.app_utils import run_in_background, clear_log_files
from app.find_replace_dialog import FindReplaceDialog
from app.plugin_management_dialog import PluginManagementDialog


class MainWindow(QMainWindow):
    def __init__(self, file_to_open=None):
        super().__init__()
        self.system_monitor_timer = None
        self.version_label = None
        self.ram_cpu_label = None
        self.file_to_open = file_to_open
        #  获取全局语言管理器
        self.lang_mgr = get_language_manager()
        logging.info("正在初始化主窗口")            # 侬个小风树噶子桑句四宁过话咯那阿姆宗撒来撇恩子徐头刮起噶宁。
        self.initUI()
        logging.info("主窗口初始化完成")

    def initUI(self):
        self.setWindowTitle(self.lang_mgr.t('app', 'title', default='Yunmo Note'))
        logging.debug("设置窗口标题: %s", self.windowTitle())

        #  从配置中恢复窗口大小
        width = config_manager.get("window_width", 800)
        height = config_manager.get("window_height", 600)
        self.resize(width, height)
        logging.debug("窗口大小设置为: %dx%d", width, height)

        #  --- 多标签：每个打开的文档一个 EditorTabPage（输入框 + 它专属的实时预览） ---
        #  self.text_edit / self.preview_panel 始终指向“当前活动标签页”的对象，
        #  以便既有方法(保存/语法检查/查找等)无需改动即可作用于当前文档。


        #  插件面板：供 Node.js 插件添加 GUI 控件（全局，不被切标签影响）
        self.plugin_panel_container = QScrollArea()
        self.plugin_panel_container.setWidgetResizable(True)
        self.plugin_panel_widget = QWidget()
        self.plugin_panel_layout = QVBoxLayout(self.plugin_panel_widget)
        self.plugin_panel_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.plugin_panel_layout.addStretch(1)
        self.plugin_panel_container.setWidget(self.plugin_panel_widget)
        self.plugin_panel_container.setMinimumWidth(240)
        self.plugin_panel_container.setVisible(False)

        #  文档标签容器（无标签时显示欢迎页）
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.tabCloseRequested.connect(self._close_tab)
        self.tabs.currentChanged.connect(self._on_tab_changed)

        #  欢迎页：无任何文档/设置标签时居中显示“早上/中午/晚上好，<用户名>”
        self.welcome_page = self._build_welcome_page()

        #  中央堆叠：0=文档工作区(tabs+插件)，1=欢迎页
        self.content_stack = QStackedWidget()
        self.workspace = QSplitter(Qt.Orientation.Horizontal)
        self.workspace.addWidget(self.tabs)
        self.workspace.addWidget(self.plugin_panel_container)
        self.workspace.setStretchFactor(0, 1)
        self.workspace.setStretchFactor(1, 0)
        self.content_stack.addWidget(self.workspace)     # index 0
        self.content_stack.addWidget(self.welcome_page)  # index 1
        self.setCentralWidget(self.content_stack)
        self.workspace.setSizes([1000, 0])

        #  不再自动创建“新建文件”空文档标签；标签页栏默认无标签(显示欢迎页)。
        self._titles_added = []       # 记录新建标签计数用于标题
        self._node_plugin_hosts = []
        self._doc_font = None
        logging.debug("多标签中央区域就绪（无默认空标签）")

        #  从配置中恢复字体设置，供后续新标签使用
        font_family = config_manager.get("font_family", "Microsoft YaHei")
        font_size = config_manager.get("font_size", 10)
        self._doc_font = QFont(font_family, font_size)

        #  初始展示欢迎页（除非带文件参数启动）
        self._refresh_central_view(show_welcome=self.file_to_open is None)
        #  无文档时给 self.text_edit 一个兜底空白编辑器，避免空引用
        if self.tabs.count() == 0:
            self.text_edit = self._blank_editor()
            self.preview_panel = None

        #  创建菜单栏
        self.createMenus()

        #  创建工具栏
        self.createToolBars()

        #  创建状态栏
        self.createStatusBar()

        #  设置窗口图标
        self.setWindowIcon(QIcon('favicon.ico'))
        logging.debug("窗口图标已设置")

        #  当前打开的文件路径
        self.current_file_path = ''

        #  应用全局 QSS 样式（主题可由 config['theme'] 指定并在设置窗口中即时切换）。
        #  'default' 主题等价于 src/style.qss；其余预设位于 src/QSS/*.qss。
        try:
            from app.settings_dialog import current_theme_safe, load_theme_qss, get_src_dir
            theme = current_theme_safe()
            qss = load_theme_qss(theme) or ''
            app = QApplication.instance()
            if app is not None:
                app.setStyleSheet(qss)
                logging.debug("已应用主题样式: %s (%d 字符)", theme, len(qss))
            else:
                self.setStyleSheet(qss)
        except Exception:
            #  主题读取失败也保证后续 build 正常（清空样式兜底）
            try:
                app = QApplication.instance()
                if app:
                    app.setStyleSheet("")
                else:
                    self.setStyleSheet("")
            except Exception as err:
                logging.error(err)

        #  如果有指定文件需要打开，则打开它
        if self.file_to_open and os.path.exists(self.file_to_open):
            self.openSpecificFile(self.file_to_open)

    # ================= 欢迎页 & 中央视图切换 =================

    def _system_username(self):
        """返回当前系统用户名。"""
        try:
            import getpass
            name = getpass.getuser()
        except Exception:
            name = ''
        if not name:
            for var in ('USERNAME', 'USER', 'LOGNAME'):
                try:
                    v = os.environ.get(var)
                    if v:
                        name = v
                        break
                except Exception:
                    pass
        return name or ''

    def _greeting_text(self):
        """按系统时间返回问候语前缀：<12 早上好 / <18 中午好 / 其余晚上好。"""
        try:
            import datetime
            hour = datetime.datetime.now().hour
        except Exception:
            hour = 12
        if hour < 12:
            return self.lang_mgr.t('welcome', 'morning', default='早上好')
        if hour < 18:
            return self.lang_mgr.t('welcome', 'noon', default='中午好')
        return self.lang_mgr.t('welcome', 'evening', default='晚上好')

    def _build_welcome_page(self):
        """构造居中欢迎页：'早上/中午/晚上好，<用户名>'。"""
        page = QWidget()
        lay = QVBoxLayout(page)
        greet = self._greeting_text()
        user = self._system_username()
        text = f'{greet}，{user}' if user else greet
        label = QLabel(text, page)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setObjectName('welcomeGreetingLabel')
        label.setStyleSheet(
            'font-size: 34pt; font-weight: 600; color: palette(WindowText); background: transparent;')
        lay.addStretch(2)
        lay.addWidget(label)
        lay.addStretch(3)
        self.welcome_label = label
        return page

    def _refresh_central_view(self, show_welcome=None):
        """根据当前是否有标签决定显示工作区(tabs)还是欢迎页。

        show_welcome 可显式指定；缺省则：无任何标签(含设置页)时显示欢迎页，
        否则显示工作区。
        """
        if not hasattr(self, 'content_stack'):
            return
        if show_welcome is None:
            show_welcome = self.tabs.count() == 0
        if show_welcome:
            self.content_stack.setCurrentWidget(self.welcome_page)
        else:
            self.content_stack.setCurrentWidget(self.workspace)

    def _welcome_if_empty(self):
        """当且仅当既无文档也无设置页时回到欢迎页。"""
        self._refresh_central_view()

    # ================= 多标签页辅助 =================

    def _new_editor(self):
        """创建一个新 AdvancedTextEdit，并应用当前文档字体。"""
        ed = AdvancedTextEdit()
        try:
            if getattr(self, '_doc_font', None):
                ed.setFont(self._doc_font)
        except Exception:
            pass
        return ed

    def _blank_editor(self):
        """供“无任何打开文件”状态使用的兜底编辑器（不加入标签，避免空引用崩溃）。"""
        if getattr(self, '_blank_editor_obj', None) is None:
            self._blank_editor_obj = AdvancedTextEdit()
        return self._blank_editor_obj

    def _make_page(self, editor=None):
        """用一个编辑器创建一个 EditorTabPage（输入框 + 它专属的实时预览）。"""
        from lib_1.preview_window import EditorTabPage
        editor = editor or self._new_editor()
        page = EditorTabPage(editor)
        try:
            editor.syntax_check_result.connect(self.on_syntax_check_result)
            editor.cursorPositionChanged.connect(self.updateCursorPosition)
        except Exception:
            pass
        return page, editor

    def _add_new_document_tab(self, msg_new='新建文件'):
        """追加一个空白文档标签并激活。"""
        page, editor = self._make_page()
        n = len(self._titles_added) + 1
        self._titles_added.append(n)
        title = f'{msg_new} {n}' if n > 1 else msg_new
        self.tabs.addTab(page, title)
        self._refresh_central_view(show_welcome=False)
        self.tabs.setCurrentWidget(page)
        self._activate_page(page)
        editor.current_file_path = ''
        self.current_file_path = ''
        self._update_window_title_from_state()
        return editor

    def _activate_page(self, page=None):
        """使 self.text_edit / self.preview_panel 指向当前标签页对象。

        既有方法（保存、语法检查、查找、预览等）均通过这两个属性作用于当前文档。
        """
        if page is None:
            idx = self.tabs.currentIndex()
            page = self.tabs.widget(idx) if idx >= 0 else None
        if page is None:
            return
        self._page_widget = page
        self.text_edit = getattr(page, 'source', None) or self.text_edit
        self._page_text_edit = self.text_edit
        self.preview_panel = getattr(page, 'preview_panel', None)
        self._page_preview_panel = self.preview_panel
        if self.preview_panel is not None:
            self.preview_panel.refresh_current()
            # 工具栏“预览”开关状态跟随当前页
            if getattr(self, 'preview_btn', None) is not None:
                self.preview_btn.blockSignals(True)
                self.preview_btn.setChecked(self.preview_panel.isVisible())
                self.preview_btn.blockSignals(False)

    def _on_tab_changed(self, index):
        """切换标签页：若切到设置页则停在那里；否则 re-point 活动编辑器/面板到该文档页并同步 UI。"""
        if index < 0:
            return
        page = self.tabs.widget(index)
        if page is None:
            return
        if self.is_settings_page_obj(page):
            # 设置页不改变当前文档焦点
            self._settings_active = True
            try:
                self.settings_page_is_active = True
            except Exception:
                pass
            return
        self._settings_active = False
        try:
            self.settings_page_is_active = False
        except Exception:
            pass
        self._activate_page(page)
        try:
            fmt = self.text_edit.get_current_file_format()
        except Exception:
            fmt = 'text'
        try:
            self.format_label.setText(f"{self.lang_mgr.t('status_bar', 'format')}: {fmt}")
        except Exception:
            pass
        try:
            self.updateCursorPosition()
        except Exception:
            pass
        self._update_window_title_from_state()
        logging.debug('切换到标签页 %d (%s)', index, self.tabs.tabText(index))

    def is_settings_page_obj(self, page):
        return page is getattr(self, '_settings_page', None)

    def _update_window_title_from_state(self):
        """根据当前标签内容刷新主窗口标题。"""
        appname = '云墨笔记'
        try:
            appname = self.lang_mgr.t('app', 'window_title', default='云墨笔记')
        except Exception:
            pass
        path = getattr(self, 'current_file_path', '')
        editor = self.get_current_editor()
        if not path and editor is not None and getattr(editor, 'current_file_path', ''):
            path = editor.current_file_path
        idx = self.tabs.currentIndex()
        tab_title = self.tabs.tabText(idx) if idx >= 0 else ''
        shown = path if path else tab_title
        self.setWindowTitle(f'{appname} - {shown}')

    def _tab_title_for_path(self, path):
        """由文件路径生成标签标题。"""
        return os.path.basename(path)

    def _settings_active_check(self):
        return bool(getattr(self, '_settings_active', False))

    def _close_tab(self, index):
        """关闭指定标签页；设置页与文档都可关；若关空标签则显示欢迎页。"""
        if not (0 <= index < self.tabs.count()):
            return
        target = self.tabs.widget(index)
        was_settings = self.is_settings_page_obj(target)
        # 先切到该页，统一走 _close_active_tab；设置页需允许真正移除
        self.tabs.setCurrentIndex(index)
        # settings 页 special removal: 不触发保存询问
        if was_settings:
            self._settings_active = True   # 让 _close_active_tab 走设置分支
        self._close_active_tab()
        if was_settings:
            self._settings_active = False

    def _close_active_tab(self):
        """关闭当前标签页(含设置页/文档)。关闭后若标签清空则退回欢迎页。"""
        # 设置页：只移除设置页，不关闭任何文档
        if self._settings_active_check():
            idx = self.tabs.currentIndex()
            sp = self.tabs.widget(idx) if idx >= 0 else None
            if sp is not None:
                self.tabs.removeTab(idx)
                sp.deleteLater()
            self._settings_page = None
            self._settings_dialog_ref = None
            self._settings_active = False
            if self.tabs.count():
                self.tabs.setCurrentIndex(min(idx, self.tabs.count() - 1))
                self._activate_page()
                self._refresh_central_view(show_welcome=False)
            else:
                self.text_edit = self._blank_editor()
                self._page_text_edit = self.text_edit
                self.preview_panel = None
                self._refresh_central_view(show_welcome=True)
                self.setWindowTitle(self.lang_mgr.t('app', 'title', default='云墨笔记'))
            self._update_window_title_from_state()
            return

        idx = self.tabs.currentIndex()
        if idx < 0:
            self._refresh_central_view(show_welcome=True)
            self._update_window_title_from_state()
            return
        editor = self.get_current_editor()
        if editor is not None and getattr(editor, 'document', None) and editor.document().isModified():
            res = QMessageBox.question(
                self, self.lang_mgr.t('dialogs', 'save_file', default='保存'),
                self.lang_mgr.t('messages', 'save_before_close', default='文件已修改，是否保存？'),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes)
            if res == QMessageBox.StandardButton.Yes:
                self.saveFile()
        page = self.tabs.widget(idx)
        self.tabs.removeTab(idx)
        if page is not None:
            page.deleteLater()
        # 若还有标签，切到相邻；否则退回欢迎页
        if self.tabs.count():
            self.tabs.setCurrentIndex(min(idx, self.tabs.count() - 1))
            self._activate_page()
            self._refresh_central_view(show_welcome=False)
        else:
            self.text_edit = self._blank_editor()
            self._page_text_edit = self.text_edit
            self.preview_panel = None
            self._refresh_central_view(show_welcome=True)
            self.setWindowTitle(self.lang_mgr.t('app', 'title', default='云墨笔记'))
        self._update_window_title_from_state()

    def get_current_editor(self):
        return getattr(self, '_page_text_edit', None) or self.text_edit

    #  ---- 针对当前标签的编辑器操作代理（供菜单/工具栏绑定，切换标签后仍指向当前编辑器） ----
    def undo_current(self):
        ed = self.get_current_editor()
        if ed is not None:
            ed.undo()

    def redo_current(self):
        ed = self.get_current_editor()
        if ed is not None:
            ed.redo()

    def cut_current(self):
        ed = self.get_current_editor()
        if ed is not None:
            ed.cut()

    def copy_current(self):
        ed = self.get_current_editor()
        if ed is not None:
            ed.copy()

    def paste_current(self):
        ed = self.get_current_editor()
        if ed is not None:
            ed.paste()

    def select_all_current(self):
        ed = self.get_current_editor()
        if ed is not None:
            ed.selectAll()

    def get_current_preview_panel(self):
        return getattr(self, '_page_preview_panel', None)

    def get_current_splitter(self):
        page = getattr(self, '_page_widget', None)
        return getattr(page, 'splitter', None) if page is not None else None

    def any_editor(self):
        return self.tabs.widget(0).source if self.tabs.count() else None

    # ================= 设置做成标签页（不再单独弹窗） =================

    def _open_settings_page(self):
        """打开设置页：以标签形式打开（懒建一次），并切到工作区。"""
        # 懒创建唯一的设置页标签
        if getattr(self, '_settings_page', None) is None:
            from app.settings_dialog import SettingsDialog
            settings_dlg = SettingsDialog(parent=self)
            settings_dlg.setWindowFlags(settings_dlg.windowFlags() &
                                        ~Qt.WindowType.Window &
                                        ~Qt.WindowType.Dialog)  # 去掉顶层/对话框壳
            settings_dlg.setWindowFlags(settings_dlg.windowFlags() | Qt.WindowType.Widget)
            settings_dlg.setParent(self)
            settings_dlg.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)
            self._settings_dialog_ref = settings_dlg   # 防 GC
            # 页内“关闭”：仅重绑设置页自己的关闭按钮，不要误伤其他按钮的 clicked 信号。
            try:
                settings_dlg.close_btn.clicked.disconnect()
            except TypeError:
                pass
            except Exception:
                pass
            settings_dlg.close_btn.clicked.connect(self._close_settings_tab_by_button)
            self._settings_page = settings_dlg
            self.tabs.addTab(settings_dlg, self.lang_mgr.t('menus', 'settings', default='设置'))
        # 切换为工作区并选中设置页
        self._refresh_central_view(show_welcome=False)
        i = self.tabs.indexOf(self._settings_page)
        if i >= 0:
            self.tabs.setCurrentIndex(i)
        else:
            try:
                self._settings_page.reload_all()
            except Exception:
                pass

    def _close_settings_tab_by_button(self):
        """设置页内“关闭”按钮：关闭设置标签页(可再次打开)。"""
        if getattr(self, '_settings_page', None) is not None:
            i = self.tabs.indexOf(self._settings_page)
            if i >= 0:
                self._close_tab(i)

    def _back_to_documents(self):
        """设置页“关闭”回到最近一个文档标签/欢迎页。"""
        if getattr(self, '_settings_page', None) is not None:
            i = self.tabs.indexOf(self._settings_page)
            if i >= 0:
                self._close_tab(i)
                return
        if self.tabs.count() == 0:
            self._refresh_central_view(show_welcome=True)
        else:
            self._refresh_central_view(show_welcome=False)

    def createMenus(self):
        logging.debug("开始创建菜单栏")
        menubar = self.menuBar()

        #  文件菜单
        file_menu = menubar.addMenu(self.lang_mgr.t('menus', 'file'))

        #  新建文件
        new_action = QAction(self.lang_mgr.t('file_menu', 'new'), self)
        new_action.setShortcut('Ctrl+N')
        new_action.triggered.connect(self.newFile)
        file_menu.addAction(new_action)
        # 我不要上学
        #  打开文件
        open_action = QAction(self.lang_mgr.t('file_menu', 'open'), self)
        open_action.setShortcut('Ctrl+O')
        open_action.triggered.connect(self.openFile)
        file_menu.addAction(open_action)

        #  保存文件
        save_action = QAction(self.lang_mgr.t('file_menu', 'save'), self)
        save_action.setShortcut('Ctrl+S')
        save_action.triggered.connect(self.saveFile)
        file_menu.addAction(save_action)

        #  另存为
        save_as_action = QAction(self.lang_mgr.t('file_menu', 'save_as'), self)
        save_as_action.setShortcut('Ctrl+Shift+S')
        save_as_action.triggered.connect(self.saveAsFile)
        file_menu.addAction(save_as_action)

        #  最近打开的文件
        file_menu.addSeparator()
        recent_menu = file_menu.addMenu(self.lang_mgr.t('file_menu', 'recent_files'))
        self.updateRecentFilesMenu(recent_menu)

        #  分割线
        file_menu.addSeparator()

        #  关闭标签页（多标签）
        close_tab_action = QAction(self.lang_mgr.t('file_menu', 'close_tab', default='关闭标签页'), self)
        close_tab_action.setShortcut('Ctrl+Shift+W')
        close_tab_action.triggered.connect(self._close_active_tab)
        file_menu.addAction(close_tab_action)

        #  退出
        exit_action = QAction(self.lang_mgr.t('file_menu', 'exit'), self)
        exit_action.setShortcut('Ctrl+Q')

        # C你M的华*
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        #  编辑菜单
        edit_menu = menubar.addMenu(self.lang_mgr.t('menus', 'edit'))

        #  撤销
        undo_action = QAction(self.lang_mgr.t('edit_menu', 'undo'), self)
        undo_action.setShortcut('Ctrl+Z')
        undo_action.triggered.connect(self.undo_current)
        edit_menu.addAction(undo_action)

        #  重做
        redo_action = QAction(self.lang_mgr.t('edit_menu', 'redo'), self)
        redo_action.setShortcut('Ctrl+Y')
        redo_action.triggered.connect(self.redo_current)
        edit_menu.addAction(redo_action)    # 傻*学校提前开学

        #  分割线
        edit_menu.addSeparator()

        #  剪切
        cut_action = QAction(self.lang_mgr.t('edit_menu', 'cut'), self)
        cut_action.setShortcut('Ctrl+X')
        cut_action.triggered.connect(self.cut_current)
        edit_menu.addAction(cut_action)

        #  复制
        copy_action = QAction(self.lang_mgr.t('edit_menu', 'copy'), self)
        copy_action.setShortcut('Ctrl+C')
        copy_action.triggered.connect(self.copy_current)
        edit_menu.addAction(copy_action)

        #  粘贴
        paste_action = QAction(self.lang_mgr.t('edit_menu', 'paste'), self)
        paste_action.setShortcut('Ctrl+V')
        paste_action.triggered.connect(self.paste_current)
        edit_menu.addAction(paste_action)

        #  全选
        select_all_action = QAction(self.lang_mgr.t('edit_menu', 'select_all'), self)
        select_all_action.setShortcut('Ctrl+A')
        # 中国人能飞~中国人能飞~黄皮肤才对~讲中文才飞~
        select_all_action.triggered.connect(self.select_all_current)
        edit_menu.addAction(select_all_action)

        #  查找
        find_action = QAction(self.lang_mgr.t('edit_menu', 'find', default='查找'), self)
        find_action.setShortcut('Ctrl+F')
        find_action.triggered.connect(self.findText)
        edit_menu.addAction(find_action)

        #  替换
        replace_action = QAction(self.lang_mgr.t('edit_menu', 'replace', default='替换'), self)
        replace_action.setShortcut('Ctrl+H')
        replace_action.triggered.connect(self.replaceText)
        edit_menu.addAction(replace_action)

        #  注：字体、主题、插件、文件关联(默认打开方式)、语言、日志等设置已统一迁移
        #  到单独设置窗口（见 _createSettingsCorner / SettingsDialog）。
        self._createSettingsCorner()
        logging.debug("菜单栏创建完成")

    def _createSettingsCorner(self):
        """在菜单栏最右侧放置“设置”图标入口（assets/settings.jpg）。

        图片文件（src/assets/settings.jpg）可能暂不存在，届时退回文字入口，
        用户自行放入图片后自动生效。
        """
        from app.settings_dialog import get_theme_icon_path

        icon_path = get_theme_icon_path()

        #  菜单栏最右侧使用 cornerWidget 承载图标按钮，保持原生菜单布局不被挤占。
        corner_container = QWidget(self)
        corner_layout = QHBoxLayout(corner_container)
        corner_layout.setContentsMargins(0, 0, 6, 0)
        corner_layout.setSpacing(0)

        self.settings_btn = QToolButton(corner_container)
        self.settings_btn.setObjectName('settingsEntryButton')
        self.settings_btn.setToolTip(self.lang_mgr.t('menus', 'settings', default='设置'))
        self.settings_btn.setText(self.lang_mgr.t('menus', 'settings', default='设置'))
        self.settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        if os.path.exists(icon_path):
            self.settings_btn.setIcon(QIcon(icon_path))
            self.settings_btn.setIconSize(QSize(20, 20))
            self.settings_btn.setText('')
            self.settings_btn.setFixedSize(32, 32)
            self.settings_btn.setAutoRaise(True)
        else:
            logging.debug('设置图标尚不存在，使用文字入口: %s', icon_path)
            self.settings_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.settings_btn.clicked.connect(self._open_settings_page)
        corner_layout.addWidget(self.settings_btn)

        self.menuBar().setCornerWidget(corner_container, Qt.Corner.TopRightCorner)
        corner_container.setVisible(True)
        logging.debug("已完成设置入口（菜单栏最右侧）")

        #  记录图标路径供外部使用（如测试/主题刷新）
        self._settings_icon_path = icon_path
    
    def _getFileFilters(self):
        """获取文件过滤器字符串"""
        return (
            self.lang_mgr.t('file_filters', 'all_supported') + ';;' +
            self.lang_mgr.t('file_filters', 'json') + ';;' +
            self.lang_mgr.t('file_filters', 'yaml') + ';;' +
            self.lang_mgr.t('file_filters', 'xml') + ';;' +
            self.lang_mgr.t('file_filters', 'html') + ';;' +
            self.lang_mgr.t('file_filters', 'css') + ';;' +
            self.lang_mgr.t('file_filters', 'qss') + ';;' +
            self.lang_mgr.t('file_filters', 'markdown') + ';;' +
            self.lang_mgr.t('file_filters', 'ini') + ';;' +
            self.lang_mgr.t('file_filters', 'log') + ';;' +
            self.lang_mgr.t('file_filters', 'dat') + ';;' +
            self.lang_mgr.t('file_filters', 'text') + ';;' +
            self.lang_mgr.t('file_filters', 'python') + ';;' +
            self.lang_mgr.t('file_filters', 'javascript') + ';;' +
            self.lang_mgr.t('file_filters', 'vbs') + ';;' +
            self.lang_mgr.t('file_filters', 'bat') + ';;' +
            self.lang_mgr.t('file_filters', 'all_files')
        )
            # 你为什么要来看我这猎奇代码
    def _getPluginFilters(self):
        """获取插件文件过滤器字符串"""
        return (
            self.lang_mgr.t('file_filters', 'plugin_files') + ';;' +
            self.lang_mgr.t('file_filters', 'javascript') + ';;' +
            self.lang_mgr.t('file_filters', 'qt_style') + ';;' +
            self.lang_mgr.t('file_filters', 'all_files')
        )
    
    def changeLanguage(self, language_code:str):
        """切换语言并立即重启应用，避免弹框阻塞导致看起来像“点击了但没有反应”。"""
        logging.info("用户切换语言: %s", language_code)
        if not self.lang_mgr.change_language(language_code):
            logging.warning("语言切换失败: %s", language_code)
            return

        config_manager.set("language", language_code)
        logging.info("语言已写入配置，准备立即重启应用: %s", language_code)

        try:
            self.stopActivePlugins()
        except Exception:
            logging.exception("切换语言时停止插件失败")

        # 立即重启，不再弹出模态消息框阻塞主事件循环；否则点击后会出现
        # “看起来没有反应”的假象，且新进程启动会被延后。
        try:
            cmd = [sys.executable] + sys.argv[1:]
            if not cmd or not cmd[0]:
                cmd = [sys.argv[0]] if sys.argv else []
            if cmd:
                subprocess.Popen(cmd, cwd=os.getcwd(), close_fds=True)
                logging.info("已发起重启命令: %s", cmd)
        except Exception:
            logging.exception("语言切换后重启应用失败")

        try:
            app = QApplication.instance()
            if app is not None:
                app.closeAllWindows()
                app.quit()
        except Exception:
            logging.exception("退出当前 Qt 应用失败")

        try:
            self.close()
        except Exception:
            pass

    def createToolBars(self):
        logging.debug("开始创建工具栏")
        #  主工具栏
        toolbar = self.addToolBar('Main')

        #  新建
        new_btn = QAction(self.lang_mgr.t('toolbar', 'new'), self)
        new_btn.triggered.connect(self.newFile)
        toolbar.addAction(new_btn)

        #  打开
        open_btn = QAction(self.lang_mgr.t('toolbar', 'open'), self)
        open_btn.triggered.connect(self.openFile)    # 你知道吗这行代码是作者穿女装写的
        toolbar.addAction(open_btn)

        #  保存
        save_btn = QAction(self.lang_mgr.t('toolbar', 'save'), self)
        save_btn.triggered.connect(self.saveFile)
        toolbar.addAction(save_btn)

        #  分割线
        toolbar.addSeparator()

        #  撤销
        undo_btn = QAction(self.lang_mgr.t('toolbar', 'undo'), self)
        undo_btn.triggered.connect(self.undo_current)
        toolbar.addAction(undo_btn)

        #  重做
        redo_btn = QAction(self.lang_mgr.t('toolbar', 'redo'), self)
        redo_btn.triggered.connect(self.redo_current)
        toolbar.addAction(redo_btn)

        #  分割线
        toolbar.addSeparator()

        #  剪切
        cut_btn = QAction(self.lang_mgr.t('toolbar', 'cut'), self)
        cut_btn.triggered.connect(self.cut_current)

        toolbar.addAction(cut_btn)

        #  复制
        copy_btn = QAction(self.lang_mgr.t('toolbar', 'copy'), self)
        copy_btn.triggered.connect(self.copy_current)
        toolbar.addAction(copy_btn)

        #  粘贴
        paste_btn = QAction(self.lang_mgr.t('toolbar', 'paste'), self)
        paste_btn.triggered.connect(self.paste_current)
        toolbar.addAction(paste_btn)

        #  查找 / 替换
        find_btn = QAction(self.lang_mgr.t('toolbar', 'find', default='查找'), self)
        find_btn.triggered.connect(self.findText)
        toolbar.addAction(find_btn)

        replace_btn = QAction(self.lang_mgr.t('toolbar', 'replace', default='替换'), self)
        replace_btn.triggered.connect(self.replaceText)
        toolbar.addAction(replace_btn)

        #  语法检查按钮
        syntax_check_btn = QAction(self.lang_mgr.t('toolbar', 'syntax_check'), self)
        syntax_check_btn.triggered.connect(self.performSyntaxCheck)
        toolbar.addAction(syntax_check_btn)

        #  预览开关（唯一入口）：显示/隐藏内嵌 QToolBox 实时预览面板
        self.preview_btn = QAction(self.lang_mgr.t('toolbar', 'preview'), self)
        self.preview_btn.setCheckable(True)
        self.preview_btn.triggered.connect(self.toggle_preview)
        toolbar.addAction(self.preview_btn)
        logging.debug("工具栏创建完成")

    def createStatusBar(self):
        logging.debug("开始创建状态栏")
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        #  添加状态标签
        self.status_label = QLabel(self.lang_mgr.t('status_bar', 'ready'))
        self.status_bar.addWidget(self.status_label)

        #  添加文件格式信息
        self.format_label = QLabel(f"{self.lang_mgr.t('status_bar', 'format')}: {self.lang_mgr.t('formats','text', default='文本')}")
        self.status_bar.addWidget(self.format_label)
        # 你是Gay吗

        # 添加光标位置信息
        self.cursor_pos_label = QLabel(self.lang_mgr.t('status_bar', 'line_col', line=1, col=1))
        self.status_bar.addPermanentWidget(self.cursor_pos_label)

        # 添加版本信息标签
        self.version_label = QLabel()
        self.update_version_info()
        self.status_bar.addPermanentWidget(self.version_label)

        # 添加 RAM 和 CPU 使用率标签
        self.ram_cpu_label = QLabel()
        self.status_bar.addPermanentWidget(self.ram_cpu_label)

        # 每个标签的编辑器将在 _make_page 里连接 cursorPositionChanged

        # 启动系统监控定时器
        self.start_system_monitoring()
        logging.debug("状态栏创建完成")

    def update_version_info(self):
        """更新版本信息"""
        # 版本文件位于 src/data/version.txt，按 main.py 所在目录解析绝对路径，
        # 避免依赖启动时的当前工作目录（否则打包/换目录启动时找不到）。
        # 注意：本模块已移入 src/app/ 包，__file__ 位于 src/app 下，需上溯一级到 src
        main_py_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # src目录
        version_file_path = os.path.join(main_py_dir, 'data', 'version.txt')
        version = "UNKNOWN"

        if os.path.exists(version_file_path):
            try:
                with open(version_file_path, 'r', encoding='utf-8') as f:
                    version = f.read().strip()
            except Exception:
                version = "ERROR"

        logging.debug("版本信息: %s", version)
        self.version_label.setText(f"VERSION {version}")

    def update_system_resources(self):
        """更新系统资源使用情况（尽量非阻塞，减少 UI 更新）。"""
        import psutil  # 懒加载以加快启动
        # 获取内存使用情况
        memory = psutil.virtual_memory()
        total_memory = memory.total / (1024 ** 2)  # MB
        used_memory = memory.used / (1024 ** 2)  # MB

        # 获取CPU使用率（非阻塞）
        try:
            cpu_percent = psutil.cpu_percent(interval=None)
        except Exception:
            cpu_percent = 0.0

        # 只在显示内容变化时更新 UI，减少重绘
        ram_cpu_text = f"RAM {used_memory:.0f}MB/{total_memory:.0f}MB | CPU {cpu_percent:.0f}%"
        if getattr(self, '_last_ram_cpu_text', None) != ram_cpu_text:
            self.ram_cpu_label.setText(ram_cpu_text)
            self._last_ram_cpu_text = ram_cpu_text

    def start_system_monitoring(self):
        """启动系统监控定时器（间隔可通过配置修改，默认为2000ms）。"""
        import psutil  # 懒加载以加快启动
        # 预热 CPU 采样，避免首次读取阻塞或不准确
        try:
            psutil.cpu_percent(interval=None)
        except Exception:
            pass

        self.system_monitor_timer = QTimer(self)
        self.system_monitor_timer.timeout.connect(self.update_system_resources)
        interval_ms = config_manager.get("system_monitor_interval_ms", 2000)
        try:
            interval_ms = int(interval_ms)
        except Exception:
            interval_ms = 2000
        self.system_monitor_timer.start(interval_ms)
        logging.info(f"启动系统监控定时器 (interval={interval_ms}ms)")

    def stop_system_monitoring(self):
        """停止系统监控定时器"""
        if self.system_monitor_timer:
            self.system_monitor_timer.stop()
            logging.info("停止系统监控定时器")

    def registerFileAssociations(self):
        """注册文件关联"""
        reply = QMessageBox.question(
            self, self.lang_mgr.t('messages', 'confirm_register_assoc_title', default='确认注册'),
            self.lang_mgr.t('messages', 'confirm_register_assoc'),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            success = system_integration.register_file_associations()
            if success:
                QMessageBox.information(self, self.lang_mgr.t('messages', 'success', default='成功'), self.lang_mgr.t('messages', 'register_assoc_success'))
            else:
                QMessageBox.critical(self, self.lang_mgr.t('messages', 'failed', default='失败'), self.lang_mgr.t('messages', 'register_assoc_failed'))

    def unregisterFileAssociations(self):
        """注销文件关联"""
        reply = QMessageBox.question(
            self, self.lang_mgr.t('messages', 'confirm_unregister_assoc_title', default='确认注销'),
            self.lang_mgr.t('messages', 'confirm_unregister_assoc'),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        logging.info("注销文件关联")

        if reply == QMessageBox.StandardButton.Yes:
            success = system_integration.unregister_file_associations()
            if success:
                QMessageBox.information(self, self.lang_mgr.t('messages', 'success', default='成功'), self.lang_mgr.t('messages', 'unregister_assoc_success'))
                logging.info("成功")
            else:
                QMessageBox.critical(self, self.lang_mgr.t('messages', 'failed', default='失败'), self.lang_mgr.t('messages', 'unregister_assoc_failed'))
                logging.error(f"错误:{self.lang_mgr.t('messages', 'unregister_assoc_failed')}")



    def clearLogs(self):
        """清理日志文件（关闭日志处理器 → 删除日志文件 → 重建处理器）"""
        # 日志目录在 src/log（由 main.py 初始化）；本模块在 src/app/ 下需上溯一级
        log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'log')
        logging.info("用户触发日志清理，日志目录: %s", log_dir)

        if not os.path.isdir(log_dir):
            QMessageBox.information(
                self,
                self.lang_mgr.t('messages', 'info', default='提示'),
                self.lang_mgr.t('messages', 'clear_logs_none', default='没有找到日志文件，无需清理。')
            )
            logging.info("未找到日志目录，跳过日志清理")
            return

        reply = QMessageBox.question(
            self,
            self.lang_mgr.t('messages', 'confirm_clear_logs_title', default='确认清理'),
            self.lang_mgr.t('messages', 'confirm_clear_logs', default='确定要清理所有日志文件吗？\n清理后，当前日志内容将无法恢复。'),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            logging.info("用户取消日志清理")
            return

        removed, errors = clear_log_files(log_dir)
        logging.info("日志清理完成，删除 %d 个文件: %s", len(removed), removed)
        for err in errors:
            logging.error("日志清理错误: %s", err)

        if errors:
            err_text = '; '.join(errors)
            QMessageBox.warning(
                self,
                self.lang_mgr.t('messages', 'warning', default='警告'),
                self.lang_mgr.t('messages', 'clear_logs_failed', error=err_text, default=f'部分日志文件清理失败：{err_text}')
            )
        else:
            QMessageBox.information(
                self,
                self.lang_mgr.t('messages', 'success', default='成功'),
                self.lang_mgr.t('messages', 'clear_logs_success', count=len(removed), default=f'日志清理完成，共删除 {len(removed)} 个文件。')
            )



    def _open_file_path(self, file_path:str, warn_on_failure:bool=False):
        """在【新标签页】中打开指定文件：后台加载并按扩展名自动选预览引擎，成功后更新标签标题/标题栏/最近文件。

        每次打开都会新开一个标签页，因此可同时打开多个文件。
        """
        # 预判：若已在某个标签打开同一文件，直接切到该标签而不重复打开
        for i in range(self.tabs.count()):
            pg = self.tabs.widget(i)
            ed = getattr(pg, 'source', None)
            if ed is not None and getattr(ed, 'current_file_path', '') == os.path.abspath(file_path):
                self.tabs.setCurrentIndex(i)
                return

        # 建立专属于本文件的新页（输入框 + 预览），确保切标签后内容互不干扰
        page, editor = self._make_page()
        idx = self.tabs.addTab(page, os.path.basename(file_path))
        self._refresh_central_view(show_welcome=False)
        self.tabs.setCurrentIndex(idx)
        self._activate_page(page)

        self.current_file_path = os.path.abspath(file_path)
        editor.current_file_path = self.current_file_path

        def _load():
            return editor.load_file_with_highlighting(file_path)

        def _on_done(result):
            editor.current_file_path = self.current_file_path
            if result:
                file_ext = os.path.splitext(file_path)[1].lstrip('.').lower()
                # 更新所属标签标题与窗口标题
                tab_i = self.tabs.indexOf(page)
                if tab_i >= 0:
                    self.tabs.setTabText(tab_i, os.path.basename(file_path))
                self.setWindowTitle(f"{self.lang_mgr.t('app', 'window_title', default='云墨笔记')} - {file_path}")
                self.status_label.setText(self.lang_mgr.t('status_bar', 'opened', path=file_path, default=f'已打开: {file_path}'))
                self.format_label.setText(f"{self.lang_mgr.t('status_bar', 'format')}: {file_ext}")
                if self.tabs.currentWidget() is page:
                    # 当前标签是它，预览按格式选引擎
                    page.preview_panel.set_format(file_ext)
                config_manager.update_recent_files(file_path)
                logging.info(f"文件已加载: {file_path} @ tab")
            else:
                logging.warning(f"加载文件失败或被取消: {file_path}")
                if warn_on_failure:
                    QMessageBox.warning(self, self.lang_mgr.t('messages', 'warning', default='警告'),
                                        self.lang_mgr.t('messages', 'file_load_failed', default='加载文件失败'))

        file_ext = os.path.splitext(file_path)[1].lstrip('.').lower()
        if file_ext in ('html', 'htm'):
            try:
                _on_done(_load())
            except Exception as e:
                logging.exception('同步加载 HTML 文件失败，退回到后台加载: %s', e)
                run_in_background(_load, on_done=_on_done, on_error=lambda e: QMessageBox.critical(self, self.lang_mgr.t('messages', 'error', default='错误'), str(e)))
        else:
            run_in_background(_load, on_done=_on_done, on_error=lambda e: QMessageBox.critical(self, self.lang_mgr.t('messages', 'error', default='错误'), str(e)))

    def openSpecificFile(self, file_path:str):
        """打开指定的文件（新标签）。"""
        self._open_file_path(file_path)

    def toggle_preview(self, checked):
        """工具栏“预览”开关：显示/隐藏当前标签页的实时预览面板。"""
        if getattr(self, 'preview_btn', None) is not None:
            self.preview_btn.blockSignals(True)
            self.preview_btn.setChecked(bool(checked))
            self.preview_btn.blockSignals(False)
        page = self.tabs.currentWidget() if self.tabs.count() else None
        if page is None:
            return
        if hasattr(page, 'toggle_preview'):
            page.toggle_preview(checked)
        else:
            # 兼容旧结构（无 EditorTabPage 时的面板）
            self.preview_panel.setVisible(bool(checked))

    def newFile(self):
        """新建文件：另开一个新标签页（不再复用当前编辑器）。"""
        msg_new = self.lang_mgr.t('titles', 'new_file', default='+')
        editor = self._add_new_document_tab(msg_new=msg_new)
        self.setWindowTitle(f"{self.lang_mgr.t('app','window_title', default='云墨笔记')} - {msg_new}")
        self.status_label.setText(self.lang_mgr.t('status_bar','new', default='新建文件'))
        self.format_label.setText(f"{self.lang_mgr.t('status_bar','format')}: {self.lang_mgr.t('formats','text', default='文本')}")
        if editor is not None:
            editor.current_file_path = ''
            editor.set_syntax_highlighting_for_format('text')
        logging.info("用户选择新建文件（新标签）")

    def openFile(self):
        """打开文件（弹出文件选择对话框）。"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, self.lang_mgr.t('dialogs', 'open_file'), '',
            self._getFileFilters()
        )
        logging.info(f"用户选择打开文件路径: {file_path}")
        if not file_path:
            return
        self._open_file_path(file_path, warn_on_failure=True)

    def _update_active_tab_title(self, editor):
        """以当前编辑器的文件名刷新其标签标题。"""
        i = self.tabs.currentIndex()
        if i < 0:
            return
        path = getattr(editor, 'current_file_path', '') or self.current_file_path
        title = os.path.basename(path) if path else self.tabs.tabText(i)
        self.tabs.setTabText(i, title)

    def saveFile(self):
        """保存文件（后台保存以避免阻塞）。作用于当前标签页的编辑器。"""
        editor = self.get_current_editor()
        if editor is None:
            return
        path = editor.current_file_path or self.current_file_path
        if not path:
            logging.debug("当前无文件路径，转入另存为")
            self.saveAsFile()
            return

        self.current_file_path = path

        def _save():
            return editor.save_file()

        def _on_done(result):
            if result:
                self.status_label.setText(self.lang_mgr.t('status_bar', 'saved', path=path))
                self._update_active_tab_title(editor)
                self._update_window_title_from_state()
                logging.info(f"文件已保存: {path}")
            else:
                QMessageBox.warning(self, self.lang_mgr.t('messages','warning', default='警告'), self.lang_mgr.t('messages','file_save_failed', default='保存文件失败'))

        run_in_background(_save, on_done=_on_done, on_error=lambda e: QMessageBox.critical(self, self.lang_mgr.t('messages','error', default='错误'), str(e)))

    def saveAsFile(self):
        """另存为文件（后台保存以避免阻塞）。"""
        editor = self.get_current_editor()
        file_path, _ = QFileDialog.getSaveFileName(
            self, self.lang_mgr.t('dialogs', 'save_file'), '',
            self._getFileFilters()
        )
        logging.info(f"用户选择另存为路径: {file_path}")
        if not file_path:
            return

        def _save():
            return editor.save_file(file_path)

        def _on_done(result):
            if result:
                editor.current_file_path = file_path
                self.current_file_path = file_path
                file_ext = os.path.splitext(file_path)[1].lstrip('.').lower()
                self._update_active_tab_title(editor)
                self._update_window_title_from_state()
                self.status_label.setText(self.lang_mgr.t('status_bar', 'saved', path=file_path))
                self.format_label.setText(f"{self.lang_mgr.t('status_bar', 'format')}: {file_ext}")
                if self.tabs.currentWidget() is not None and hasattr(self.tabs.currentWidget(), 'preview_panel'):
                    # 另存为后预览按新扩展名自动选引擎
                    self.tabs.currentWidget().preview_panel.set_format(file_ext)
                config_manager.update_recent_files(file_path)
                logging.info(f"文件已保存: {file_path}")
            else:
                QMessageBox.warning(self, self.lang_mgr.t('messages','warning', default='警告'), self.lang_mgr.t('messages','file_save_failed', default='保存文件失败'))

        run_in_background(_save, on_done=_on_done, on_error=lambda e: QMessageBox.critical(self, self.lang_mgr.t('messages','error', default='错误'), str(e)))

    def updateRecentFilesMenu(self, menu):
        """更新最近打开的文件菜单"""
        menu.clear()
        recent_files = config_manager.get_recent_files()

        for file_path in recent_files:
            action = QAction(file_path, self)
            action.triggered.connect(lambda checked, fp=file_path: self.loadRecentFile(fp))
            menu.addAction(action)

    def loadRecentFile(self, file_path:str):
        """加载最近打开的文件。"""
        if not os.path.exists(file_path):
            QMessageBox.warning(self, self.lang_mgr.t('messages','error', default='错误'), self.lang_mgr.t('messages','file_not_exist', path=file_path, default=f'文件不存在: {file_path}'))
            logging.warning(f"尝试加载不存在的文件: {file_path}")
            recent_files = config_manager.get_recent_files()
            if file_path in recent_files:
                recent_files.remove(file_path)
                config_manager.set("recent_files", recent_files)
            return
        self._open_file_path(file_path)

    def findText(self):
        """查找文本"""
        logging.debug("打开查找对话框")
        # 这里可以实现查找对话框
        find_dialog = FindReplaceDialog(self, self.text_edit)
        find_dialog.exec()

    def replaceText(self):
        """替换文本"""
        logging.debug("打开替换对话框")
        # 这里可以实现替换对话框
        find_dialog = FindReplaceDialog(self, self.text_edit, replace_mode=True)
        find_dialog.exec()

    def setFont(self):
        """设置字体"""
        font, ok = QFontDialog.getFont(self.text_edit.font(), self, self.lang_mgr.t('dialogs','select_font', default='选择字体'))
        if ok:
            self.text_edit.setFont(font)
            # 保存字体设置到配置
            config_manager.set("font_family", font.family())
            config_manager.set("font_size", font.pointSize())
            logging.info(f"用户设置字体: {font.family()} {font.pointSize()}pt")

    def performSyntaxCheck(self):
        """执行语法检查（后台线程执行，避免大文件阻塞 UI；结果在主线程弹出并同步返回）。

        返回 (is_valid, messages)，与历史行为保持一致。
        """
        # 主线程安全读取内容与格式快照，纯计算交给后台线程
        try:
            content = self.text_edit.toPlainText()
            fmt = self.text_edit.get_current_file_format()
        except Exception as e:
            QMessageBox.critical(self, self.lang_mgr.t('messages','error', default='错误'), str(e))
            logging.exception("读取文档内容用于语法检查时发生异常")
            return False, [str(e)]

        # 空前缀（新建/清空文档）无须跑语法检查，避免误报“Expecting value”等解析错误
        if not content.strip():
            _conf = self.lang_mgr.t('messages', 'syntax_check_passed', default='语法检查通过！')
            QMessageBox.information(
                self,
                self.lang_mgr.t('messages', 'syntax_check', default='语法检查'),
                f"{fmt.upper()} {_conf}（空文档）",
            )
            self.on_syntax_check_result(True, [])
            return True, []

        def _check():
            try:
                checker = SyntaxChecker()
                return checker.check_syntax_by_format(fmt, content)
            except Exception as e:
                logging.exception("语法检查执行时发生异常")
                return False, [str(e)]

        # 后台执行，避免阻塞 UI；on_done 经主线程回调
        run_in_background(_check, on_done=lambda res: self._on_syntax_check_done(res))
        return True, []

    def _on_syntax_check_done(self, res):
        """语法检查主线程回调：弹出结果并更新状态栏。"""
        is_valid = True
        messages = []
        if isinstance(res, tuple) and len(res) == 2:
            is_valid, messages = res
        elif isinstance(res, Exception):
            is_valid, messages = False, [str(res)]

        logging.info(f"语法检查结果: is_valid={is_valid}, messages_count={len(messages) if messages else 0}")
        self.on_syntax_check_result(is_valid, messages)

        fmt = ''
        try:
            fmt = self.text_edit.get_current_file_format()
        except Exception:
            pass

        if is_valid and not messages:
            # 语法通过提示
            msg = f"{fmt.upper()} {self.lang_mgr.t('messages','syntax_check_passed', default='语法检查通过！')}"
            QMessageBox.information(self, self.lang_mgr.t('messages','syntax_check', default='语法检查'), msg)
        elif is_valid and messages:
            # 仅有警告，显示详细信息
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Icon.Information)
            msg_box.setWindowTitle(self.lang_mgr.t('messages','syntax_check', default='语法检查'))
            msg_box.setText(f"{fmt.upper()} {self.lang_mgr.t('messages','syntax_check_completed_warnings', default='语法检查完成，发现一些警告：')}")
            msg_box.setDetailedText('\n'.join(messages))
            msg_box.exec()
        else:
            # 存在错误，使用警告图标并显示详细信息
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Icon.Warning)
            msg_box.setWindowTitle(self.lang_mgr.t('messages','syntax_check', default='语法检查'))
            msg_box.setText(f"{fmt.upper()} {self.lang_mgr.t('messages','syntax_check_found_issues', default='语法检查发现问题：')}")
            msg_box.setDetailedText('\n'.join(messages))
            msg_box.exec()
            logging.info("语法检查发现问题: " + '\n'.join(messages))

    def on_syntax_check_result(self, is_valid:bool, messages:list):
        """语法检查结果回调"""
        # 可以在这里处理语法检查结果，比如在状态栏显示提示
        logging.debug("语法检查结果回调: is_valid=%s, messages_count=%d", is_valid, len(messages) if messages else 0)
        if is_valid and not messages:
            self.status_label.setText(self.lang_mgr.t('status_bar','syntax_ok', default='语法检查: 通过'))
        elif is_valid and messages:
            self.status_label.setText(self.lang_mgr.t('status_bar','syntax_warning', default='语法检查: 警告'))
        else:
            self.status_label.setText(self.lang_mgr.t('status_bar','syntax_error', default='语法检查: 发现错误'))       #傻*学校，提前开学的是GAY!!!!!!!!!!


    def updateCursorPosition(self):
        """更新光标位置显示"""
        cursor = self.text_edit.textCursor()
        line = cursor.blockNumber() + 1
        col = cursor.columnNumber() + 1
        self.cursor_pos_label.setText(self.lang_mgr.t('status_bar','line_col', line=line, col=col))

    def loadPlugin(self):
        """加载插件（复制到插件目录；Node.js 插件随后可经「执行插件」启动）。"""
        plugin_path, _ = QFileDialog.getOpenFileName(
            self, self.lang_mgr.t('dialogs', 'select_plugin', default='选择插件'), 'plugins/',
            self._getPluginFilters()
        )
        logging.info(f"用户选择加载插件: {plugin_path}")

        if not plugin_path:
            return

        plugin_filename = os.path.basename(plugin_path)

        def _copy():
            # 使用绝对插件目录（不依赖 CWD，与 plugin_manager.PLUGINS_DIR 一致）
            os.makedirs(plugin_manager.PLUGINS_DIR, exist_ok=True)
            dest = os.path.join(plugin_manager.PLUGINS_DIR, plugin_filename)
            shutil.copy2(plugin_path, dest)
            # 复制成功即记录到已加载列表（Node 插件还没启动，仅登记）
            if plugin_manager.is_supported_plugin(dest):
                plugin_manager.add_loaded_plugin(plugin_filename)
            return dest

        def _on_done(res):
            if isinstance(res, Exception):
                QMessageBox.critical(self, self.lang_mgr.t('messages', 'error', default='错误'),
                                     self.lang_mgr.t('messages', 'plugin_load_failed', error=str(res),
                                                     default=f'加载插件失败: {str(res)}'))
                return
            QMessageBox.information(
                self, self.lang_mgr.t('messages', 'success', default='成功'),
                self.lang_mgr.t('messages', 'plugin_loaded', plugin=plugin_filename,
                                default=f'插件 {plugin_filename} 已加载到插件目录。请使用「执行插件」来运行 Node.js 插件。'))

        run_in_background(_copy, on_done=_on_done,
                          on_error=lambda e: QMessageBox.critical(self, self.lang_mgr.t('messages', 'error', default='错误'), str(e)))

    def executePlugin(self):
        """执行插件。Node.js 插件通过 QProcess 以 JSON 桥接启动（可添加 GUI 控件）。"""
        available_plugins = plugin_manager.get_available_plugins()

        if not available_plugins:
            QMessageBox.information(self, self.lang_mgr.t('messages', 'info', default='提示'),
                                    self.lang_mgr.t('messages', 'no_plugins', default='没有找到可用的插件'))
            return

        plugin_name, ok = QInputDialog.getItem(
            self, self.lang_mgr.t('dialogs', 'execute_plugin', default='执行插件'),
            self.lang_mgr.t('dialogs', 'select_plugin_to_run', default='选择要执行的插件:'),
            available_plugins, 0, False
        )
        logging.info(f"用户选择执行插件: {plugin_name}, 确认: {ok}")

        if not (ok and plugin_name):
            return

        plugin_path = os.path.join(plugin_manager.PLUGINS_DIR, plugin_name)

        if not plugin_manager.is_node_plugin(plugin_path):
            # 非 Node 插件（如 .qss 样式包）沿用原有逻辑
            def _exec():
                return plugin_manager.execute_plugin(plugin_path)

            def _on_done(res):
                if isinstance(res, Exception):
                    QMessageBox.critical(self, self.lang_mgr.t('messages', 'plugin_exec_failed_title', default='插件执行失败'), str(res))
                    logging.exception("插件执行异常")
                    return
                if res[0]:
                    QMessageBox.information(self, self.lang_mgr.t('messages', 'plugin_exec_success_title', default='插件执行成功'),
                                            self.lang_mgr.t('messages', 'plugin_exec_success_msg', plugin=plugin_name, output=res[1],
                                                            default=f'插件 {plugin_name} 执行成功:\n{res[1]}'))
                else:
                    QMessageBox.critical(self, self.lang_mgr.t('messages', 'plugin_exec_failed_title', default='插件执行失败'),
                                         self.lang_mgr.t('messages', 'plugin_exec_failed_msg', plugin=plugin_name, output=res[1],
                                                         default=f'插件 {plugin_name} 执行失败:\n{res[1]}'))

            run_in_background(_exec, on_done=_on_done,
                              on_error=lambda e: QMessageBox.critical(self, self.lang_mgr.t('messages', 'error', default='错误'), str(e)))
            return

        # Node.js 插件：必须在 Qt 主线程启动（QProcess + 控件创建）
        try:
            from lib_1.node_plugin_host import NodePluginHost
            host = NodePluginHost(self, plugin_path)
            self._node_plugin_hosts.append(host)

            def _on_finish(success, output):
                if host in self._node_plugin_hosts:
                    self._node_plugin_hosts.remove(host)
                if success:
                    QMessageBox.information(self, self.lang_mgr.t('messages', 'plugin_exec_success_title', default='插件执行成功'),
                                            self.lang_mgr.t('messages', 'plugin_exec_success_msg', plugin=plugin_name, output=output,
                                                            default=f'插件 {plugin_name} 执行成功:\n{output}'))
                else:
                    QMessageBox.critical(self, self.lang_mgr.t('messages', 'plugin_exec_failed_title', default='插件执行失败'),
                                         self.lang_mgr.t('messages', 'plugin_exec_failed_msg', plugin=plugin_name, output=output,
                                                         default=f'插件 {plugin_name} 执行失败:\n{output}'))

            host.set_on_finish(_on_finish)
            host.start()
        except Exception as e:
            logging.exception("启动 Node 插件失败")
            QMessageBox.critical(self, self.lang_mgr.t('messages', 'plugin_exec_failed_title', default='插件执行失败'),
                                 self.lang_mgr.t('messages', 'plugin_exec_failed_msg', plugin=plugin_name, output=str(e),
                                                 default=f'插件 {plugin_name} 执行失败:\n{str(e)}'))

    def stopActivePlugins(self):
        """停止所有正在运行的 Node.js 插件。"""
        for host in list(self._node_plugin_hosts):
            try:
                host.stop()
            except Exception:
                logging.exception("停止插件失败")
        self._node_plugin_hosts.clear()

    # ---- NodePluginHost 控制器接口 --------------------------------------
    def get_editor_text(self):
        if self.text_edit:
            try:
                return self.text_edit.toPlainText()
            except Exception:
                return ''
        return ''

    def set_editor_text(self, text:str):
        if self.text_edit:
            self.text_edit.setPlainText(text)

    def get_selected_text(self):
        if self.text_edit:
            try:
                return self.text_edit.textCursor().selectedText()
            except Exception:
                return ''
        return ''

    def replace_selected_text(self, text:str):
        if self.text_edit:
            cursor = self.text_edit.textCursor()
            if cursor.hasSelection():
                cursor.insertText(text)
                self.text_edit.setTextCursor(cursor)

    def insert_text(self, text:str):
        if self.text_edit:
            self.text_edit.textCursor().insertText(text)

    def get_editor_path(self):
        return getattr(self, 'current_file_path', '') or ''

    def add_plugin_widget(self, widget):
        """把 Node 插件创建的控件放进插件面板布局。"""
        if self.plugin_panel_container is None:
            return
        self.plugin_panel_container.setVisible(True)
        # 去掉末尾的伸缩，把控件加到其前
        items = self.plugin_panel_layout.count()
        last = self.plugin_panel_layout.itemAt(items - 1) if items else None
        if last is not None and last.spacerItem() is not None:
            self.plugin_panel_layout.removeItem(last)
        self.plugin_panel_layout.addWidget(widget)
        self.plugin_panel_layout.addStretch(1)

    def clear_plugin_panel(self):
        """清空插件面板中的所有控件。"""
        if getattr(self, 'plugin_panel_layout', None) is None:
            return
        while self.plugin_panel_layout.count():
            item = self.plugin_panel_layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.setParent(None)
        self.plugin_panel_layout.addStretch(1)
        if getattr(self, 'plugin_panel_container', None):
            self.plugin_panel_container.setVisible(False)

    def get_parent_widget(self):
        """供 Node 插件宿主作为消息框等弹窗的父窗口。"""
        return self

    def get_cursor_position(self):
        """返回 (block, column)，块序从 0 开始。"""
        if not self.text_edit:
            return 0, 0
        c = self.text_edit.textCursor()
        return c.blockNumber(), c.positionInBlock()

    def set_cursor_position(self, block, column):
        """将光标移动到指定的 (block, column)。"""
        if not self.text_edit:
            return
        c = self.text_edit.textCursor()
        doc = self.text_edit.document()
        if block < 0 or block >= doc.blockCount():
            return
        target = doc.findBlockByNumber(block)
        block_len = len(target.text())
        col = max(0, min(int(column), block_len))
        c.setPosition(target.position() + col)
        self.text_edit.setTextCursor(c)

    def get_block_count(self):
        return self.text_edit.document().blockCount() if self.text_edit else 0

    def get_line_text(self, line):
        if not self.text_edit:
            return ''
        doc = self.text_edit.document()
        if line < 0 or line >= doc.blockCount():
            return ''
        return doc.findBlockByNumber(int(line)).text()

    # ---- 编辑器增强（供插件桥调用） --------------------------------------
    def set_selection(self, start, end):
        """把 [start, end) 设为选区。"""
        if not self.text_edit:
            return
        cursor = self.text_edit.textCursor()
        cursor.setPosition(max(0, int(start)))
        cursor.setPosition(max(0, int(end)), QTextCursor.MoveMode.KeepAnchor)
        self.text_edit.setTextCursor(cursor)

    def get_selection(self):
        """返回 (start, end, text)。"""
        if not self.text_edit:
            return 0, 0, ''
        cursor = self.text_edit.textCursor()
        start = cursor.selectionStart()
        end = cursor.selectionEnd()
        return start, end, cursor.selectedText()

    def insert_text_at(self, position:int, text:str):
        """在指定文档位置插入文本。"""
        if not self.text_edit:
            return
        cursor = self.text_edit.textCursor()
        cursor.setPosition(int(position))
        cursor.insertText(str(text))

    def get_character_count(self):
        if not self.text_edit:
            return 0
        return len(self.text_edit.toPlainText())

    def get_document_modified(self):
        if not self.text_edit:
            return False
        return self.text_edit.document().isModified()

    def set_document_modified(self, modified:bool):
        if not self.text_edit:
            return False
        self.text_edit.document().setModified(bool(modified))
        return True

    def get_current_file_format(self):
        try:
            return self.text_edit.get_current_file_format()
        except Exception:
            return ''

    def show_status_message(self, text:str, timeout:int=0):
        """在状态栏显示临时消息。"""
        if not hasattr(self, 'status_bar') or self.status_bar is None:
            return
        self.status_bar.showMessage(str(text), int(timeout))

    def managePlugins(self):
        """管理插件"""
        logging.info("打开插件管理对话框")
        dialog = PluginManagementDialog(self)
        dialog.exec()

    def showPluginHelp(self):
        """显示插件帮助"""
        help_text = self.lang_mgr.t('dialogs', 'plugin_help', default="""
云墨笔记插件系统说明：

支持的插件类型：
- Node.js (.js/.mjs) - 需要 Node.js 环境，可添加 GUI 控件、调用外部 Python 库与 Node.js 扩展
- 样式包 (.qss) - Qt 样式

插件目录：当前目录下的 plugins/ 文件夹

安全说明：
- 仅执行您信任的插件
- 插件可能访问您的文件系统和网络
- 建议在执行前检查插件源码

开发说明：
- 使用 JavaScript 编写插件，可访问全局对象 yunmo
- 支持读取/写入编辑器内容、创建控件、调用外部 Python 库
- 需要帮助请前往 README.MD
""")
        QMessageBox.information(self, self.lang_mgr.t('dialogs', 'plugin_help_title', default='插件帮助'), help_text)
        logging.info("显示插件帮助信息")

    def closeEvent(self, event:QCloseEvent):
        """关闭事件处理"""
        # 停止系统监控
        self.stop_system_monitoring()
        logging.info("系统监控已停止")

        # 停止正在运行的 Node.js 插件
        self.stopActivePlugins()

        # 保存窗口尺寸到配置
        config_manager.set("window_width", self.width())
        config_manager.set("window_height", self.height())      #都看到这了不给个STAR吗
        logging.info(f"窗口尺寸已保存: {self.width()}x{self.height()}")

        # 检查是否有未保存的更改
        logging.info("检查文档是否有未保存的更改")
        if self.text_edit.document().isModified():
            reply = QMessageBox.question(
                self, self.lang_mgr.t('messages','confirm', default='确认'), self.lang_mgr.t('messages','document_modified_save', default='文档已被修改，是否保存?'),
                QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel
            )

            if reply == QMessageBox.StandardButton.Save:
                logging.info("保存更改")
                self.saveFile()
                event.accept()
            elif reply == QMessageBox.StandardButton.Discard:
                logging.info("丢弃更改")
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()

