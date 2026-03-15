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

import sys
import os

# 添加当前目录到模块搜索路径
current_dir = os.path.dirname(__file__)
lib_1_path = os.path.join(current_dir, 'lib_1')
lib_2_path = os.path.join(current_dir, 'Lib_2')

sys.path.insert(0, lib_1_path)
sys.path.insert(0, lib_2_path)

from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *
from advanced_text_edit import *
from syntax_checker import *
from config_manager import *
from plugin_manager import *
from preview_window import *
from system_integration import *
from language_manager import *

# 导入系统监控相关的库
import psutil
import platform


class MainWindow(QMainWindow):
    def __init__(self, file_to_open=None):
        super().__init__()
        self.system_monitor_timer = None
        self.version_label = None
        self.ram_cpu_label = None
        self.file_to_open = file_to_open
        # 获取全局语言管理器
        self.lang_mgr = get_language_manager()
        self.initUI()

    def initUI(self):
        self.setWindowTitle('云墨笔记 - Yunmo Note')

        # 从配置中恢复窗口大小
        width = config_manager.get("window_width", 800)
        height = config_manager.get("window_height", 600)
        self.resize(width, height)

        # 创建中央高级文本编辑区域
        self.text_edit = AdvancedTextEdit()
        self.setCentralWidget(self.text_edit)

        # 从配置中恢复字体设置
        font_family = config_manager.get("font_family", "Microsoft YaHei")
        font_size = config_manager.get("font_size", 10)
        font = QFont(font_family, font_size)
        self.text_edit.setFont(font)

        # 连接语法检查结果信号
        self.text_edit.syntax_check_result.connect(self.on_syntax_check_result)

        # 创建菜单栏
        self.createMenus()

        # 创建工具栏
        self.createToolBars()

        # 创建状态栏
        self.createStatusBar()

        # 设置窗口图标（预留）
        # self.setWindowIcon(QIcon('assets/icon.png'))

        # 当前打开的文件路径
        self.current_file_path = ''

        # 从配置中恢复主题
        theme = config_manager.get("theme", "default")
        self.applyTheme(theme)

        # 如果有指定文件需要打开，则打开它
        if self.file_to_open and os.path.exists(self.file_to_open):
            self.openSpecificFile(self.file_to_open)

    def createMenus(self):
        menubar = self.menuBar()

        # 文件菜单
        file_menu = menubar.addMenu(self.lang_mgr.t('menus', 'file'))

        # 新建文件
        new_action = QAction(self.lang_mgr.t('file_menu', 'new'), self)
        new_action.setShortcut('Ctrl+N')
        new_action.triggered.connect(self.newFile)
        file_menu.addAction(new_action)

        # 打开文件
        open_action = QAction(self.lang_mgr.t('file_menu', 'open'), self)
        open_action.setShortcut('Ctrl+O')
        open_action.triggered.connect(self.openFile)
        file_menu.addAction(open_action)

        # 保存文件
        save_action = QAction(self.lang_mgr.t('file_menu', 'save'), self)
        save_action.setShortcut('Ctrl+S')
        save_action.triggered.connect(self.saveFile)
        file_menu.addAction(save_action)

        # 另存为
        save_as_action = QAction(self.lang_mgr.t('file_menu', 'save_as'), self)
        save_as_action.setShortcut('Ctrl+Shift+S')
        save_as_action.triggered.connect(self.saveAsFile)
        file_menu.addAction(save_as_action)

        # 最近打开的文件
        file_menu.addSeparator()
        recent_menu = file_menu.addMenu(self.lang_mgr.t('file_menu', 'recent_files'))
        self.updateRecentFilesMenu(recent_menu)

        # 分割线
        file_menu.addSeparator()

        # 退出
        exit_action = QAction(self.lang_mgr.t('file_menu', 'exit'), self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # 编辑菜单
        edit_menu = menubar.addMenu(self.lang_mgr.t('menus', 'edit'))

        # 撤销
        undo_action = QAction(self.lang_mgr.t('edit_menu', 'undo'), self)
        undo_action.setShortcut('Ctrl+Z')
        undo_action.triggered.connect(self.text_edit.undo)
        edit_menu.addAction(undo_action)

        # 重做
        redo_action = QAction(self.lang_mgr.t('edit_menu', 'redo'), self)
        redo_action.setShortcut('Ctrl+Y')
        redo_action.triggered.connect(self.text_edit.redo)
        edit_menu.addAction(redo_action)

        # 分割线
        edit_menu.addSeparator()

        # 剪切
        cut_action = QAction(self.lang_mgr.t('edit_menu', 'cut'), self)
        cut_action.setShortcut('Ctrl+X')
        cut_action.triggered.connect(self.text_edit.cut)
        edit_menu.addAction(cut_action)

        # 复制
        copy_action = QAction(self.lang_mgr.t('edit_menu', 'copy'), self)
        copy_action.setShortcut('Ctrl+C')
        copy_action.triggered.connect(self.text_edit.copy)
        edit_menu.addAction(copy_action)

        # 粘贴
        paste_action = QAction(self.lang_mgr.t('edit_menu', 'paste'), self)
        paste_action.setShortcut('Ctrl+V')
        paste_action.triggered.connect(self.text_edit.paste)
        edit_menu.addAction(paste_action)

        # 全选
        select_all_action = QAction(self.lang_mgr.t('edit_menu', 'select_all'), self)
        select_all_action.setShortcut('Ctrl+A')
        select_all_action.triggered.connect(self.text_edit.selectAll)
        edit_menu.addAction(select_all_action)

        # 查找替换菜单
        find_menu = menubar.addMenu(self.lang_mgr.t('menus', 'find'))

        # 查找
        find_action = QAction(self.lang_mgr.t('find_menu', 'find'), self)
        find_action.setShortcut('Ctrl+F')
        find_action.triggered.connect(self.findText)
        find_menu.addAction(find_action)

        # 替换
        replace_action = QAction(self.lang_mgr.t('find_menu', 'replace'), self)
        replace_action.setShortcut('Ctrl+H')
        replace_action.triggered.connect(self.replaceText)
        find_menu.addAction(replace_action)

        # 格式菜单
        format_menu = menubar.addMenu(self.lang_mgr.t('menus', 'format'))

        # 字体设置
        font_action = QAction(self.lang_mgr.t('format_menu', 'font'), self)
        font_action.triggered.connect(self.setFont)
        format_menu.addAction(font_action)

        # 语法检查
        syntax_check_action = QAction(self.lang_mgr.t('format_menu', 'syntax_check'), self)
        syntax_check_action.setShortcut('F5')
        syntax_check_action.triggered.connect(self.performSyntaxCheck)
        format_menu.addAction(syntax_check_action)

        # 预览菜单
        preview_menu = menubar.addMenu(self.lang_mgr.t('menus', 'preview'))

        # Markdown 分屏预览（实时）
        markdown_split_action = QAction('Markdown 分屏实时预览 (&M)', self)
        markdown_split_action.setShortcut('Ctrl+M')
        markdown_split_action.triggered.connect(lambda: self.previewContent('markdown', split_screen=True))
        preview_menu.addAction(markdown_split_action)
        
        # HTML 分屏预览（实时）
        html_split_action = QAction('HTML 分屏实时预览 (&H)', self)
        html_split_action.setShortcut('Ctrl+J')
        html_split_action.triggered.connect(lambda: self.previewContent('html', split_screen=True))
        preview_menu.addAction(html_split_action)
        
        # 分割线
        preview_menu.addSeparator()
        
        # Markdown 传统预览（手动更新）
        markdown_preview_action = QAction(self.lang_mgr.t('preview_menu', 'markdown_preview'), self)
        markdown_preview_action.triggered.connect(lambda: self.previewContent('markdown', split_screen=False))
        preview_menu.addAction(markdown_preview_action)

        # HTML 传统预览（手动更新）
        html_preview_action = QAction(self.lang_mgr.t('preview_menu', 'html_preview'), self)
        html_preview_action.triggered.connect(lambda: self.previewContent('html', split_screen=False))
        preview_menu.addAction(html_preview_action)

        # 系统集成菜单
        system_integration_menu = menubar.addMenu(self.lang_mgr.t('menus', 'system'))

        # 注册文件关联
        register_assoc_action = QAction(self.lang_mgr.t('system_menu', 'register_assoc'), self)
        register_assoc_action.triggered.connect(self.registerFileAssociations)
        system_integration_menu.addAction(register_assoc_action)

        # 注销文件关联
        unregister_assoc_action = QAction(self.lang_mgr.t('system_menu', 'unregister_assoc'), self)
        unregister_assoc_action.triggered.connect(self.unregisterFileAssociations)
        system_integration_menu.addAction(unregister_assoc_action)

        # 主题菜单
        theme_menu = menubar.addMenu(self.lang_mgr.t('menus', 'theme'))

        # 默认主题
        default_theme = QAction(self.lang_mgr.t('theme_menu', 'default_theme'), self, checkable=True)
        default_theme.setChecked(config_manager.get("theme", "default") == "default")
        default_theme.triggered.connect(lambda: self.changeTheme('default'))
        theme_menu.addAction(default_theme)

        # 深色主题
        dark_theme = QAction(self.lang_mgr.t('theme_menu', 'dark_theme'), self, checkable=True)
        dark_theme.setChecked(config_manager.get("theme", "default") == "dark")
        dark_theme.triggered.connect(lambda: self.changeTheme('dark'))
        theme_menu.addAction(dark_theme)

        # 插件菜单
        plugin_menu = menubar.addMenu(self.lang_mgr.t('menus', 'plugin'))

        # 加载插件
        load_plugin_action = QAction(self.lang_mgr.t('plugin_menu', 'load_plugin'), self)
        load_plugin_action.triggered.connect(self.loadPlugin)
        plugin_menu.addAction(load_plugin_action)

        # 执行插件
        exec_plugin_action = QAction(self.lang_mgr.t('plugin_menu', 'exec_plugin'), self)
        exec_plugin_action.triggered.connect(self.executePlugin)
        plugin_menu.addAction(exec_plugin_action)

        # 插件管理
        manage_plugin_action = QAction(self.lang_mgr.t('plugin_menu', 'manage_plugins'), self)
        manage_plugin_action.triggered.connect(self.managePlugins)
        plugin_menu.addAction(manage_plugin_action)

        # 分割线
        plugin_menu.addSeparator()

        # 查看支持的插件类型
        plugin_help_action = QAction(self.lang_mgr.t('plugin_menu', 'plugin_help'), self)
        plugin_help_action.triggered.connect(self.showPluginHelp)
        plugin_menu.addAction(plugin_help_action)

        # 语言菜单
        language_menu = menubar.addMenu(self.lang_mgr.t('language_menu', 'language'))
        self._createLanguageMenu(language_menu)

    def _createLanguageMenu(self, menu):
        """创建语言选择菜单"""
        languages = self.lang_mgr.get_available_languages()
        
        # 获取当前保存的语言设置
        current_lang = config_manager.get("language", "zh-CN")
        
        for lang_code, lang_name in languages.items():
            action = QAction(lang_name, self, checkable=True)
            action.setChecked(lang_code == current_lang)
            action.triggered.connect(lambda checked, code=lang_code: self.changeLanguage(code))
            menu.addAction(action)
    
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
            self.lang_mgr.t('file_filters', 'all_files')
        )
    
    def _getPluginFilters(self):
        """获取插件文件过滤器字符串"""
        return (
            self.lang_mgr.t('file_filters', 'plugin_files') + ';;' +
            self.lang_mgr.t('file_filters', 'javascript') + ';;' +
            self.lang_mgr.t('file_filters', 'batch') + ';;' +
            self.lang_mgr.t('file_filters', 'vbscript') + ';;' +
            self.lang_mgr.t('file_filters', 'all_files')
        )
    
    def changeLanguage(self, language_code):
        """切换语言"""
        if self.lang_mgr.change_language(language_code):
            # 保存语言设置
            config_manager.set("language", language_code)
            # 提示用户重启应用
            QMessageBox.information(
                self,
                self.lang_mgr.t('language_messages', 'language_changed_title', default='语言切换'),
                self.lang_mgr.t('language_messages', 'language_changed_message', default='语言已切换，需要重启应用程序才能完全生效。'),
            )

        # 语言菜单
        language_menu = menubar.addMenu(self.lang_mgr.t('menus', 'language', default='语言 (&L)'))
        self._createLanguageMenu(language_menu)

    def createToolBars(self):
        # 主工具栏
        toolbar = self.addToolBar('Main')

        # 新建
        new_btn = QAction(self.lang_mgr.t('toolbar', 'new'), self)
        new_btn.triggered.connect(self.newFile)
        toolbar.addAction(new_btn)

        # 打开
        open_btn = QAction(self.lang_mgr.t('toolbar', 'open'), self)
        open_btn.triggered.connect(self.openFile)
        toolbar.addAction(open_btn)

        # 保存
        save_btn = QAction(self.lang_mgr.t('toolbar', 'save'), self)
        save_btn.triggered.connect(self.saveFile)
        toolbar.addAction(save_btn)

        # 分割线
        toolbar.addSeparator()

        # 撤销
        undo_btn = QAction(self.lang_mgr.t('toolbar', 'undo'), self)
        undo_btn.triggered.connect(self.text_edit.undo)
        toolbar.addAction(undo_btn)

        # 重做
        redo_btn = QAction(self.lang_mgr.t('toolbar', 'redo'), self)
        redo_btn.triggered.connect(self.text_edit.redo)
        toolbar.addAction(redo_btn)

        # 分割线
        toolbar.addSeparator()

        # 剪切
        cut_btn = QAction(self.lang_mgr.t('toolbar', 'cut'), self)
        cut_btn.triggered.connect(self.text_edit.cut)
        toolbar.addAction(cut_btn)

        # 复制
        copy_btn = QAction(self.lang_mgr.t('toolbar', 'copy'), self)
        copy_btn.triggered.connect(self.text_edit.copy)
        toolbar.addAction(copy_btn)

        # 粘贴
        paste_btn = QAction(self.lang_mgr.t('toolbar', 'paste'), self)
        paste_btn.triggered.connect(self.text_edit.paste)
        toolbar.addAction(paste_btn)

        # 语法检查按钮
        syntax_check_btn = QAction(self.lang_mgr.t('toolbar', 'syntax_check'), self)
        syntax_check_btn.triggered.connect(self.performSyntaxCheck)
        toolbar.addAction(syntax_check_btn)

        # 预览按钮（根据当前文件格式自动选择）
        preview_btn = QAction(self.lang_mgr.t('toolbar', 'preview'), self)
        preview_btn.triggered.connect(lambda: self.previewContent(None, split_screen=True))
        toolbar.addAction(preview_btn)
        
        # Markdown 分屏预览按钮
        markdown_preview_btn = QAction('📝 MD 预览', self)
        markdown_preview_btn.setToolTip('Markdown 分屏实时预览')
        markdown_preview_btn.triggered.connect(lambda: self.previewContent('markdown', split_screen=True))
        toolbar.addAction(markdown_preview_btn)
        
        # HTML 分屏预览按钮
        html_preview_btn = QAction('🌐 HTML 预览', self)
        html_preview_btn.setToolTip('HTML 分屏实时预览')
        html_preview_btn.triggered.connect(lambda: self.previewContent('html', split_screen=True))
        toolbar.addAction(html_preview_btn)

    def createStatusBar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        # 添加状态标签
        self.status_label = QLabel(self.lang_mgr.t('status_bar', 'ready'))
        self.status_bar.addWidget(self.status_label)

        # 添加文件格式信息
        self.format_label = QLabel(f"{self.lang_mgr.t('status_bar', 'format')}: 文本")
        self.status_bar.addWidget(self.format_label)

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

        # 连接文本变化事件以更新光标位置
        self.text_edit.cursorPositionChanged.connect(self.updateCursorPosition)

        # 启动系统监控定时器
        self.start_system_monitoring()

    def update_version_info(self):
        """更新版本信息"""
        # 从main.py向上两级目录到达项目根目录
        main_py_dir = os.path.dirname(os.path.abspath(__file__))  # src目录
        project_root = os.path.dirname(main_py_dir)  # 项目根目录
        version_file_path = os.path.join(project_root, "version.dat")
        version = "UNKNOWN"

        if os.path.exists(version_file_path):
            try:
                with open(version_file_path, 'r', encoding='utf-8') as f:
                    version = f.read().strip()
            except Exception:
                version = "ERROR"

        self.version_label.setText(f"VERSION {version}")

    def update_system_resources(self):
        """更新系统资源使用情况"""
        # 获取内存使用情况
        memory = psutil.virtual_memory()
        total_memory = memory.total / (1024 ** 2)  # MB
        available_memory = memory.available / (1024 ** 2)  # MB
        used_memory = memory.used / (1024 ** 2)  # MB
        memory_percent = memory.percent

        # 获取CPU使用率
        cpu_percent = psutil.cpu_percent(interval=0.1)

        # 更新RAM和CPU标签
        ram_cpu_text = f"RAM {used_memory:.0f}MB/{total_memory:.0f}MB | CPU {cpu_percent}%"
        self.ram_cpu_label.setText(ram_cpu_text)

    def start_system_monitoring(self):
        """启动系统监控定时器"""
        self.system_monitor_timer = QTimer(self)
        self.system_monitor_timer.timeout.connect(self.update_system_resources)
        self.system_monitor_timer.start(2000)  # 每2秒更新一次

    def stop_system_monitoring(self):
        """停止系统监控定时器"""
        if self.system_monitor_timer:
            self.system_monitor_timer.stop()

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

        if reply == QMessageBox.StandardButton.Yes:
            success = system_integration.unregister_file_associations()
            if success:
                QMessageBox.information(self, self.lang_mgr.t('messages', 'success', default='成功'), self.lang_mgr.t('messages', 'unregister_assoc_success'))
            else:
                QMessageBox.critical(self, self.lang_mgr.t('messages', 'failed', default='失败'), self.lang_mgr.t('messages', 'unregister_assoc_failed'))

    def previewContent(self, file_type, split_screen=True):
        """预览内容
        
        Args:
            file_type: 文件类型 ('markdown', 'html' 等)
            split_screen: 是否使用分屏模式（默认 True）
        """
        content = self.text_edit.toPlainText()
        current_format = self.text_edit.get_current_file_format()
        
        # 如果没有指定文件类型，使用当前文件格式
        if not file_type:
            file_type = current_format
        
        if split_screen:
            # 创建分屏实时预览窗口
            preview_window = PreviewWindow(self, content, file_type, auto_update=True)
            preview_window.show()  # 使用 show 而不是 exec，使其成为独立窗口
        else:
            # 传统模式，弹出对话框
            preview_window = PreviewWindow(self, content, file_type, auto_update=False)
            preview_window.exec()

    def openSpecificFile(self, file_path):
        """打开指定的文件"""
        if self.text_edit.load_file_with_highlighting(file_path):
            self.current_file_path = file_path
            file_ext = os.path.splitext(file_path)[1].lstrip('.').lower()
            self.setWindowTitle(f'云墨笔记 - {file_path}')
            self.status_label.setText(f'已打开: {file_path}')
            self.format_label.setText(f'格式: {file_ext}')

            # 更新最近打开的文件列表
            config_manager.update_recent_files(file_path)

    def newFile(self):
        """新建文件"""
        self.text_edit.clear()
        self.current_file_path = ''
        self.setWindowTitle('云墨笔记 - Yunmo Note - 新建文件')
        self.status_label.setText('新建文件')
        self.format_label.setText('格式: 文本')

    def openFile(self):
        """打开文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, self.lang_mgr.t('dialogs', 'open_file'), '',
            self._getFileFilters()
        )
        
        if file_path:
            # 使用高级文本编辑器加载文件
            if self.text_edit.load_file_with_highlighting(file_path):
                self.current_file_path = file_path
                file_ext = os.path.splitext(file_path)[1].lstrip('.').lower()
                self.setWindowTitle(f'{self.lang_mgr.t("app_name")} - {file_path}')
                self.status_label.setText(self.lang_mgr.t('status_bar', 'opened', path=file_path))
                self.format_label.setText(f"{self.lang_mgr.t('status_bar', 'format')}: {file_ext}")

                # 更新最近打开的文件列表
                config_manager.update_recent_files(file_path)

    def saveFile(self):
        """保存文件"""
        if self.current_file_path:
            if self.text_edit.save_file():
                self.status_label.setText(self.lang_mgr.t('status_bar', 'saved', path=self.current_file_path))
        else:
            self.saveAsFile()

    def saveAsFile(self):
        """另存为文件"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, self.lang_mgr.t('dialogs', 'save_file'), '',
            self._getFileFilters()
        )

        if file_path:
            if self.text_edit.save_file(file_path):
                self.current_file_path = file_path
                file_ext = os.path.splitext(file_path)[1].lstrip('.').lower()
                self.setWindowTitle(f'{self.lang_mgr.t("app_name")} - {file_path}')
                self.status_label.setText(self.lang_mgr.t('status_bar', 'saved', path=file_path))
                self.format_label.setText(f"{self.lang_mgr.t('status_bar', 'format')}: {file_ext}")

                # 更新最近打开的文件列表
                config_manager.update_recent_files(file_path)

    def updateRecentFilesMenu(self, menu):
        """更新最近打开的文件菜单"""
        menu.clear()
        recent_files = config_manager.get_recent_files()

        for file_path in recent_files:
            action = QAction(file_path, self)
            action.triggered.connect(lambda checked, fp=file_path: self.loadRecentFile(fp))
            menu.addAction(action)

    def loadRecentFile(self, file_path):
        """加载最近打开的文件"""
        if os.path.exists(file_path):
            if self.text_edit.load_file_with_highlighting(file_path):
                self.current_file_path = file_path
                file_ext = os.path.splitext(file_path)[1].lstrip('.').lower()
                self.setWindowTitle(f'云墨笔记 - {file_path}')
                self.status_label.setText(f'已打开: {file_path}')
                self.format_label.setText(f'格式: {file_ext}')
        else:
            QMessageBox.warning(self, '错误', f'文件不存在: {file_path}')
            # 从最近文件列表中移除不存在的文件
            recent_files = config_manager.get_recent_files()
            if file_path in recent_files:
                recent_files.remove(file_path)
                config_manager.set("recent_files", recent_files)

    def findText(self):
        """查找文本"""
        # 这里可以实现查找对话框
        find_dialog = FindReplaceDialog(self, self.text_edit)
        find_dialog.exec()

    def replaceText(self):
        """替换文本"""
        # 这里可以实现替换对话框
        find_dialog = FindReplaceDialog(self, self.text_edit, replace_mode=True)
        find_dialog.exec()

    def setFont(self):
        """设置字体"""
        font, ok = QFontDialog.getFont(self.text_edit.font(), self, '选择字体')
        if ok:
            self.text_edit.setFont(font)
            # 保存字体设置到配置
            config_manager.set("font_family", font.family())
            config_manager.set("font_size", font.pointSize())

    def performSyntaxCheck(self):
        """执行语法检查"""
        is_valid, messages = self.text_edit.check_syntax()

        if is_valid and not messages:  # 没有任何问题
            QMessageBox.information(self, '语法检查',
                                    f'{self.text_edit.get_current_file_format().upper()} 语法检查通过！')
        elif is_valid and messages:  # 有警告但没有错误
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Icon.Information)
            msg_box.setWindowTitle('语法检查')
            msg_box.setText(f'{self.text_edit.get_current_file_format().upper()} 语法检查完成，发现一些警告：')
            msg_box.setDetailedText('\n'.join(messages))
            msg_box.exec()
        else:  # 存在错误
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Icon.Warning)
            msg_box.setWindowTitle('语法检查')
            msg_box.setText(f'{self.text_edit.get_current_file_format().upper()} 语法检查发现问题：')
            msg_box.setDetailedText('\n'.join(messages))
            msg_box.exec()

    def on_syntax_check_result(self, is_valid, messages):
        """语法检查结果回调"""
        # 可以在这里处理语法检查结果，比如在状态栏显示提示
        if is_valid and not messages:
            self.status_label.setText('语法检查: 通过')
        elif is_valid and messages:
            self.status_label.setText('语法检查: 有警告')
        else:
            self.status_label.setText('语法检查: 发现错误')

    def applyTheme(self, theme_name):
        """应用主题"""
        if theme_name == 'dark':
            # 设置深色主题样式
            self.setStyleSheet("""
                QMainWindow {
                    background-color: #2d2d2d;
                }
                QTextEdit {
                    background-color: #1e1e1e;
                    color: #dcdcdc;
                    border: 1px solid #3d3d3d;
                }
                QMenuBar {
                    background-color: #333333;
                    color: white;
                }
                QMenuBar::item {
                    background: transparent;
                }
                QMenuBar::item:selected {
                    background: #555555;
                }
                QToolBar {
                    background-color: #333333;
                    border: 1px solid #555555;
                }
                QStatusBar {
                    background-color: #333333;
                    color: white;
                }
                QPushButton {
                    background-color: #444444;
                    border: 1px solid #666666;
                    padding: 5px;
                }
                QPushButton:hover {
                    background-color: #555555;
                }
                QComboBox {
                    background-color: #444444;
                    color: white;
                    border: 1px solid #666666;
                }
            """)
        elif theme_name == 'default':
            # 恢复默认主题
            self.setStyleSheet("")

    def changeTheme(self, theme_name):
        """更改主题"""
        self.applyTheme(theme_name)
        # 保存主题设置到配置
        config_manager.set("theme", theme_name)

    def updateCursorPosition(self):
        """更新光标位置显示"""
        cursor = self.text_edit.textCursor()
        line = cursor.blockNumber() + 1
        col = cursor.columnNumber() + 1
        self.cursor_pos_label.setText(f'行: {line}, 列: {col}')

    def loadPlugin(self):
        """加载插件"""
        plugin_path, _ = QFileDialog.getOpenFileName(
            self, self.lang_mgr.t('dialogs', 'select_plugin', default='选择插件'), 'plugins/',
            self._getPluginFilters()
        )

        if plugin_path:
            # 将插件复制到插件目录
            import shutil
            plugin_filename = os.path.basename(plugin_path)
            dest_path = os.path.join("plugins", plugin_filename)

            try:
                os.makedirs("plugins", exist_ok=True)
                shutil.copy2(plugin_path, dest_path)
                QMessageBox.information(self, '成功', f'插件 {plugin_filename} 已加载到插件目录')
            except Exception as e:
                QMessageBox.critical(self, '错误', f'加载插件失败: {str(e)}')

    def executePlugin(self):
        """执行插件"""
        available_plugins = plugin_manager.get_available_plugins()

        if not available_plugins:
            QMessageBox.information(self, '提示', '没有找到可用的插件')
            return

        # 显示插件选择对话框
        plugin_name, ok = QInputDialog.getItem(
            self, '执行插件', '选择要执行的插件:', available_plugins, 0, False
        )

        if ok and plugin_name:
            plugin_path = os.path.join("plugins", plugin_name)
            success, output = plugin_manager.execute_plugin(plugin_path)

            if success:
                QMessageBox.information(self, '插件执行成功', f'插件 {plugin_name} 执行成功:\n{output}')
            else:
                QMessageBox.critical(self, '插件执行失败', f'插件 {plugin_name} 执行失败:\n{output}')

    def managePlugins(self):
        """管理插件"""
        dialog = PluginManagementDialog(self)
        dialog.exec()

    def showPluginHelp(self):
        """显示插件帮助"""
        help_text = """
云墨笔记插件系统说明：

支持的插件类型：
- JavaScript (.js) - 需要Node.js环境
- 批处理 (.bat) - Windows批处理脚本
- VBScript (.vbs) - Windows VBScript脚本

插件目录：当前目录下的 plugins/ 文件夹

安全说明：
- 仅执行您信任的插件
- 插件可能访问您的文件系统和网络
- 建议在执行前检查插件源码

开发说明：
- 用户可以使用JavaScript编写插件
- 默认提供OS、MySQL、PyQt6、Numpy、OpenCV、Pillow、Math等库支持
- 其他库需要用户自行编写适配脚本
- 建议用户编写EXE/BAT/VBS命令脚本，然后利用OS库调用
        """
        QMessageBox.information(self, '插件帮助', help_text)

    def closeEvent(self, event):
        """关闭事件处理"""
        # 停止系统监控
        self.stop_system_monitoring()

        # 保存窗口尺寸到配置
        config_manager.set("window_width", self.width())
        config_manager.set("window_height", self.height())

        # 检查是否有未保存的更改
        if self.text_edit.document().isModified():
            reply = QMessageBox.question(
                self, '确认', '文档已被修改，是否保存?',
                QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel
            )

            if reply == QMessageBox.StandardButton.Save:
                self.saveFile()
                event.accept()
            elif reply == QMessageBox.StandardButton.Discard:
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()


class FindReplaceDialog(QDialog):
    """查找和替换对话框"""

    def __init__(self, parent=None, text_edit=None, replace_mode=False):
        super().__init__(parent)
        self.text_edit = text_edit
        self.replace_mode = replace_mode
        self.initUI()

    def initUI(self):
        self.setWindowTitle('查找' + ('和替换' if self.replace_mode else ''))
        self.setModal(True)
        layout = QVBoxLayout()

        # 查找部分
        find_layout = QHBoxLayout()
        find_layout.addWidget(QLabel('查找:'))
        self.find_input = QLineEdit()
        find_layout.addWidget(self.find_input)
        layout.addLayout(find_layout)

        # 替换部分（仅在替换模式下显示）
        if self.replace_mode:
            replace_layout = QHBoxLayout()
            replace_layout.addWidget(QLabel('替换为:'))
            self.replace_input = QLineEdit()
            replace_layout.addWidget(self.replace_input)
            layout.addLayout(replace_layout)

        # 选项
        self.case_sensitive = QCheckBox('区分大小写')
        layout.addWidget(self.case_sensitive)

        # 按钮
        button_layout = QHBoxLayout()
        self.find_button = QPushButton('查找下一个')
        self.find_button.clicked.connect(self.find_next)
        button_layout.addWidget(self.find_button)

        if self.replace_mode:
            self.replace_button = QPushButton('替换')
            self.replace_button.clicked.connect(self.replace_current)
            button_layout.addWidget(self.replace_button)

            self.replaceAll_button = QPushButton('全部替换')
            self.replaceAll_button.clicked.connect(self.replace_all)
            button_layout.addWidget(self.replaceAll_button)

        self.close_button = QPushButton('关闭')
        self.close_button.clicked.connect(self.close)
        button_layout.addWidget(self.close_button)

        layout.addLayout(button_layout)
        self.setLayout(layout)

    def find_next(self):
        """查找下一个匹配项"""
        text_to_find = self.find_input.text()
        if not text_to_find:
            return

        cursor = self.text_edit.textCursor()
        flags = QTextDocument.FindFlag(0)
        if self.case_sensitive.isChecked():
            flags |= QTextDocument.FindFlag.FindCaseSensitively

        found = self.text_edit.find(text_to_find, flags)
        if not found:
            QMessageBox.information(self, '查找', '找不到指定的文本')

    def replace_current(self):
        """替换当前选中的文本"""
        if self.replace_mode and self.text_edit.textCursor().hasSelection():
            self.text_edit.insertPlainText(self.replace_input.text())
            self.find_next()  # 继续查找下一个

    def replace_all(self):
        """替换所有匹配的文本"""
        if not self.replace_mode:
            return

        text_to_find = self.find_input.text()
        text_to_replace = self.replace_input.text()
        if not text_to_find:
            return

        document = self.text_edit.document()
        cursor = QTextCursor(document)

        # 移动到文档开头
        cursor.movePosition(QTextCursor.MoveOperation.Start)

        count = 0
        flags = QTextDocument.FindFlag(0)
        if self.case_sensitive.isChecked():
            flags |= QTextDocument.FindFlag.FindCaseSensitively

        # 循环替换所有匹配项
        while True:
            found = self.text_edit.find(text_to_find, flags)
            if found and self.text_edit.textCursor().hasSelection():
                self.text_edit.insertPlainText(text_to_replace)
                count += 1
            else:
                break

        QMessageBox.information(self, '替换完成', f'共替换了 {count} 处匹配项')


class PluginManagementDialog(QDialog):
    """插件管理对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.initUI()

    def initUI(self):
        self.setWindowTitle('插件管理')
        self.resize(500, 400)

        layout = QVBoxLayout()

        # 插件列表
        self.plugin_list = QListWidget()
        self.refreshPluginList()
        layout.addWidget(self.plugin_list)

        # 按钮布局
        button_layout = QHBoxLayout()

        self.refresh_btn = QPushButton('刷新')
        self.refresh_btn.clicked.connect(self.refreshPluginList)
        button_layout.addWidget(self.refresh_btn)

        self.delete_btn = QPushButton('删除')
        self.delete_btn.clicked.connect(self.deleteSelectedPlugin)
        button_layout.addWidget(self.delete_btn)

        self.close_btn = QPushButton('关闭')
        self.close_btn.clicked.connect(self.close)
        button_layout.addWidget(self.close_btn)

        layout.addLayout(button_layout)
        self.setLayout(layout)

    def refreshPluginList(self):
        """刷新插件列表"""
        self.plugin_list.clear()
        available_plugins = plugin_manager.get_available_plugins()
        self.plugin_list.addItems(available_plugins)

    def deleteSelectedPlugin(self):
        """删除选中的插件"""
        selected_items = self.plugin_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, '警告', '请先选择要删除的插件')
            return

        for item in selected_items:
            plugin_name = item.text()
            reply = QMessageBox.question(
                self, '确认删除', f'确定要删除插件 {plugin_name} 吗？',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                plugin_path = os.path.join("plugins", plugin_name)
                try:
                    os.remove(plugin_path)
                    self.plugin_list.takeItem(self.plugin_list.row(item))
                    QMessageBox.information(self, '成功', f'插件 {plugin_name} 已删除')
                except Exception as e:
                    QMessageBox.critical(self, '错误', f'删除插件失败: {str(e)}')


def main():
    app = QApplication(sys.argv)
    app.setApplicationName('云墨笔记')
    app.setOrganizationName('Yunmo')
    
    # 初始化语言管理器
    from language_manager import init_language_manager
    current_lang = config_manager.get("language", "zh-CN")
    init_language_manager(current_lang)

    # 检查是否有命令行参数传入文件名
    file_to_open = None
    if len(sys.argv) > 1:
        file_to_open = sys.argv[1]  # 获取第一个参数作为文件路径

    window = MainWindow(file_to_open)
    window.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()