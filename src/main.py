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

import sys
import os
import re
import threading

# 添加当前目录到模块搜索路径
current_dir = os.path.dirname(__file__)
lib_1_path = os.path.join(current_dir, 'lib_1')
lib_2_path = os.path.join(current_dir, 'lib_2')

sys.path.insert(0, lib_1_path)
sys.path.insert(0, lib_2_path)

# Prefer the lib_1 plugin_manager module for QSS plugin support and logging
try:
    from lib_1 import plugin_manager as plugin_manager
except Exception:
    # Fallback to plain plugin_manager import if lib_1 import fails
    try:
        import plugin_manager as plugin_manager
    except Exception:
        plugin_manager = None

from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *
from advanced_text_edit import *
from syntax_checker import *
from config_manager import *   #你知道吗，这段代码看起来狗屁不通，但是他就是能跑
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
        self.setWindowTitle(self.lang_mgr.t('app', 'title', default='云墨笔记 - Yunmo Note'))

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

        # 从 src/style.qss 加载全局样式（如果不存在则清空样式）
        try:
            style_path = os.path.join(os.path.dirname(__file__), 'style.qss')
            if os.path.exists(style_path):
                with open(style_path, 'r', encoding='utf-8') as f:
                    qss = f.read()
                app = QApplication.instance()
                if app:
                    app.setStyleSheet(qss)
                else:
                    self.setStyleSheet(qss)  #捷克人我*你M
            else:
                app = QApplication.instance()
                if app:
                    app.setStyleSheet("")
                else:
                    self.setStyleSheet("")
        except Exception:
            # 任何异常时确保不抛出，保持默认样式
            try:
                app = QApplication.instance()
                if app:
                    app.setStyleSheet("")
                else:
                    self.setStyleSheet("")
            except Exception:
                pass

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
        #我不要上学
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

        #C你M的华*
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
        edit_menu.addAction(redo_action)    #傻*学校提前开学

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
        #中国人能飞~中国人能飞~黄皮肤才对~讲中文才飞~
        select_all_action.triggered.connect(self.text_edit.selectAll)
        edit_menu.addAction(select_all_action)

        # 查找
        find_action = QAction(self.lang_mgr.t('edit_menu', 'find', default='查找'), self)
        find_action.setShortcut('Ctrl+F')
        find_action.triggered.connect(self.findText)
        edit_menu.addAction(find_action)

        # 替换
        replace_action = QAction(self.lang_mgr.t('edit_menu', 'replace', default='替换'), self)
        replace_action.setShortcut('Ctrl+H')
        replace_action.triggered.connect(self.replaceText)
        edit_menu.addAction(replace_action)

        # 格式菜单
        format_menu = menubar.addMenu(self.lang_mgr.t('menus', 'format'))

        # 字体设置
        font_action = QAction(self.lang_mgr.t('format_menu', 'font'), self)
        font_action.triggered.connect(self.setFont)
        format_menu.addAction(font_action)

        # 语法检查
        syntax_check_action = QAction(self.lang_mgr.t('format_menu', 'syntax_check'), self)
        syntax_check_action.setShortcut('F5')
        #MIMI牛逼！MIKU牛逼！KAFU牛逼！TETO牛逼！GUMI牛逼！KANO牛逼！
        syntax_check_action.triggered.connect(self.performSyntaxCheck)
        format_menu.addAction(syntax_check_action)
        #意义何在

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
        #真的有人关心这坨屎山吗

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

        # 查找 / 替换
        find_btn = QAction(self.lang_mgr.t('toolbar', 'find', default='查找'), self)
        find_btn.triggered.connect(self.findText)
        toolbar.addAction(find_btn)

        replace_btn = QAction(self.lang_mgr.t('toolbar', 'replace', default='替换'), self)
        replace_btn.triggered.connect(self.replaceText)
        toolbar.addAction(replace_btn)

        # 语法检查按钮
        syntax_check_btn = QAction(self.lang_mgr.t('toolbar', 'syntax_check'), self)
        syntax_check_btn.triggered.connect(self.performSyntaxCheck)
        toolbar.addAction(syntax_check_btn)

    def createStatusBar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        # 添加状态标签
        self.status_label = QLabel(self.lang_mgr.t('status_bar', 'ready'))
        self.status_bar.addWidget(self.status_label)

        # 添加文件格式信息
        self.format_label = QLabel(f"{self.lang_mgr.t('status_bar', 'format')}: {self.lang_mgr.t('formats','text', default='文本')}")
        self.status_bar.addWidget(self.format_label)
        #你是Gay吗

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
        version_file_path = os.path.join("data","version.txt")    #为什么要在这里单独做一个函数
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
        memory = psutil.virtual_memory()        #阿里云服务器好贵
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
        logging.info("启动系统监控定时器")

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



    def openSpecificFile(self, file_path):
        """打开指定的文件"""
        if self.text_edit.load_file_with_highlighting(file_path):
            self.current_file_path = file_path
            file_ext = os.path.splitext(file_path)[1].lstrip('.').lower()
            self.setWindowTitle(f"{self.lang_mgr.t('app','app_name', default='云墨笔记')} - {file_path}")
            self.status_label.setText(self.lang_mgr.t('status_bar','opened', path=file_path, default=f'已打开: {file_path}'))
            self.format_label.setText(f"{self.lang_mgr.t('status_bar','format')}: {file_ext}")
            logging.info(f"文件已加载: {file_path}")
            # 更新最近打开的文件列表
            config_manager.update_recent_files(file_path)

    def newFile(self):
        """新建文件"""
        self.text_edit.clear()
        self.current_file_path = ''
        self.setWindowTitle(f"{self.lang_mgr.t('app','app_name', default='云墨笔记')} - {self.lang_mgr.t('titles','new_file', default='新建文件')}")
        self.status_label.setText(self.lang_mgr.t('status_bar','new', default='新建文件'))
        self.format_label.setText(f"{self.lang_mgr.t('status_bar','format')}: {self.lang_mgr.t('formats','text', default='文本')}")
        logging.info("用户选择新建文件")

    def openFile(self):
        """打开文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, self.lang_mgr.t('dialogs', 'open_file'), '',
            self._getFileFilters()
        )
        logging.info(f"用户选择打开文件路径: {file_path}")
        if file_path:
            # 使用高级文本编辑器加载文件
            if self.text_edit.load_file_with_highlighting(file_path):
                self.current_file_path = file_path
                file_ext = os.path.splitext(file_path)[1].lstrip('.').lower()
                self.setWindowTitle(f'{self.lang_mgr.t("app_name")} - {file_path}')
                self.status_label.setText(self.lang_mgr.t('status_bar', 'opened', path=file_path))
                self.format_label.setText(f"{self.lang_mgr.t('status_bar', 'format')}: {file_ext}")
                logging.info(f"文件已加载: {file_path}")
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
        logging.info(f"用户选择另存为路径: {file_path}")
        if file_path:
            if self.text_edit.save_file(file_path):
                self.current_file_path = file_path
                file_ext = os.path.splitext(file_path)[1].lstrip('.').lower()
                self.setWindowTitle(f'{self.lang_mgr.t("app_name")} - {file_path}')
                self.status_label.setText(self.lang_mgr.t('status_bar', 'saved', path=file_path))
                self.format_label.setText(f"{self.lang_mgr.t('status_bar', 'format')}: {file_ext}")

                # 更新最近打开的文件列表
                config_manager.update_recent_files(file_path)
        logging.info(f"文件已保存: {file_path}")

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
                self.setWindowTitle(f"{self.lang_mgr.t('app','app_name', default='云墨笔记')} - {file_path}")
                self.status_label.setText(self.lang_mgr.t('status_bar','opened', path=file_path, default=f'已打开: {file_path}'))
                logging.info(f"文件已加载: {file_path}")
                self.format_label.setText(f"{self.lang_mgr.t('status_bar','format')}: {file_ext}")
        else:
            QMessageBox.warning(self, self.lang_mgr.t('messages','error', default='错误'), self.lang_mgr.t('messages','file_not_exist', path=file_path, default=f'文件不存在: {file_path}'))
            logging.warning(f"尝试加载不存在的文件: {file_path}")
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
        font, ok = QFontDialog.getFont(self.text_edit.font(), self, self.lang_mgr.t('dialogs','select_font', default='选择字体'))
        if ok:
            self.text_edit.setFont(font)
            # 保存字体设置到配置
            config_manager.set("font_family", font.family())
            config_manager.set("font_size", font.pointSize())
            logging.info(f"用户设置字体: {font.family()} {font.pointSize()}pt")

    def performSyntaxCheck(self):
        """执行语法检查"""
        is_valid, messages = self.text_edit.check_syntax()
        logging.info(f"语法检查结果: is_valid={is_valid}, messages={messages}")

        if is_valid and not messages:  # 没有任何问题
            msg = f"{self.text_edit.get_current_file_format().upper()} {self.lang_mgr.t('messages','syntax_check_passed', default='语法检查通过！')}"
            QMessageBox.information(self, self.lang_mgr.t('messages','syntax_check', default='语法检查'), msg)
        elif is_valid and messages:  # 有警告但没有错误
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Icon.Information)
            msg_box.setWindowTitle(self.lang_mgr.t('messages','syntax_check', default='语法检查'))
            msg_box.setText(f"{self.text_edit.get_current_file_format().upper()} {self.lang_mgr.t('messages','syntax_check_completed_warnings', default='语法检查完成，发现一些警告：')}")
            msg_box.setDetailedText('\n'.join(messages))
            msg_box.exec()
        else:  # 存在错误
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Icon.Warning)
            msg_box.setWindowTitle(self.lang_mgr.t('messages','syntax_check', default='语法检查'))
            msg_box.setText(f"{self.text_edit.get_current_file_format().upper()} {self.lang_mgr.t('messages','syntax_check_found_issues', default='语法检查发现问题：')}")
            msg_box.setDetailedText('\n'.join(messages))
            msg_box.exec()
            logging.info("语法检查发现问题: " + '\n'.join(messages))

    def on_syntax_check_result(self, is_valid, messages):
        """语法检查结果回调"""
        # 可以在这里处理语法检查结果，比如在状态栏显示提示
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
        """加载插件"""
        plugin_path, _ = QFileDialog.getOpenFileName(
            self, self.lang_mgr.t('dialogs', 'select_plugin', default='选择插件'), 'plugins/',
            self._getPluginFilters()
        )
        logging.info(f"用户选择加载插件: {plugin_path}")

        if plugin_path:
            # 将插件复制到插件目录
            import shutil
            plugin_filename = os.path.basename(plugin_path)
            dest_path = os.path.join("plugins", plugin_filename)

            try:
                os.makedirs("plugins", exist_ok=True)
                shutil.copy2(plugin_path, dest_path)
                # 记录为已加载插件并尝试应用
                try:
                    from lib_1 import plugin_manager
                    success, msg = plugin_manager.execute_plugin(dest_path)
                    if success:
                        QMessageBox.information(self, self.lang_mgr.t('messages','success', default='成功'), self.lang_mgr.t('messages','plugin_loaded_applied', plugin=plugin_filename, default=f'插件 {plugin_filename} 已加载并应用'))
                    else:
                        QMessageBox.warning(self, self.lang_mgr.t('messages','warning', default='提示'), self.lang_mgr.t('messages','plugin_copied_but_apply_failed', msg=msg, default=f'插件复制成功但应用失败: {msg}'))
                except Exception as e:
                    logging.error(f"执行插件 {plugin_filename} 时发生错误: {str(e)}")
                    QMessageBox.information(self, self.lang_mgr.t('messages','success', default='成功'), self.lang_mgr.t('messages','plugin_loaded', plugin=plugin_filename, default=f'插件 {plugin_filename} 已加载到插件目录'))
            except Exception as e:
                logging.error(f"加载插件 {plugin_path} 时发生错误: {str(e)}")
                QMessageBox.critical(self, self.lang_mgr.t('messages','error', default='错误'), self.lang_mgr.t('messages','plugin_load_failed', error=str(e), default=f'加载插件失败: {str(e)}'))

    def executePlugin(self):
        """执行插件"""
        available_plugins = plugin_manager.get_available_plugins()      #我不是男娘qaq

        if not available_plugins:
            QMessageBox.information(self, self.lang_mgr.t('messages','info', default='提示'), self.lang_mgr.t('messages','no_plugins', default='没有找到可用的插件'))
            return

        # 显示插件选择对话框
        plugin_name, ok = QInputDialog.getItem(
            self, self.lang_mgr.t('dialogs','execute_plugin', default='执行插件'), self.lang_mgr.t('dialogs','select_plugin_to_run', default='选择要执行的插件:'), available_plugins, 0, False
        )
        logging.info(f"用户选择执行插件: {plugin_name}, 确认: {ok}")

        if ok and plugin_name:
            plugin_path = os.path.join("plugins", plugin_name)
            success, output = plugin_manager.execute_plugin(plugin_path)

            if success:
                QMessageBox.information(self, self.lang_mgr.t('messages','plugin_exec_success', default='插件执行成功'), self.lang_mgr.t('messages','plugin_exec_success_msg', plugin=plugin_name, output=output, default=f'插件 {plugin_name} 执行成功:\n{output}'))
            else:
                QMessageBox.critical(self, self.lang_mgr.t('messages','plugin_exec_failed', default='插件执行失败'), self.lang_mgr.t('messages','plugin_exec_failed_msg', plugin=plugin_name, output=output, default=f'插件 {plugin_name} 执行失败:\n{output}'))

    def managePlugins(self):
        """管理插件"""
        logging.info("打开插件管理对话框")
        dialog = PluginManagementDialog(self)
        dialog.exec()

    def showPluginHelp(self):
        """显示插件帮助"""
        help_text = self.lang_mgr.t('dialogs','plugin_help', default="""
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
- 需要帮助请前往README.MD
""")
        QMessageBox.information(self, self.lang_mgr.t('dialogs','plugin_help_title', default='插件帮助'), help_text)
        logging.info("显示插件帮助信息")

    def closeEvent(self, event):
        """关闭事件处理"""
        # 停止系统监控
        self.stop_system_monitoring()
        logging.info("系统监控已停止")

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
        self.search_result_ready.connect(self._on_search_result_ready)
        self.replace_result_ready.connect(self._on_replace_result_ready)
        self.initUI()

    def initUI(self):
        self.setWindowTitle(self.lang_mgr.t('dialogs', 'find_replace', default='查找和替换'))
        self.resize(420, 200)
        self.setModal(False)
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)

        layout = QVBoxLayout(self)
        form = QGridLayout()

        self.search_label = QLabel(self.lang_mgr.t('dialogs', 'find', default='查找:'))
        self.search_edit = QLineEdit()
        self.search_edit.returnPressed.connect(self.findNext)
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
        self.find_btn = QPushButton(self.lang_mgr.t('dialogs', 'find_next', default='查找下一个'))
        self.find_btn.clicked.connect(self.findNext)
        button_layout.addWidget(self.find_btn)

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
        self.search_edit.setFocus()

    def _get_search_flags(self):
        flags = QTextDocument.FindFlag(0)
        if self.case_checkbox.isChecked():
            flags |= QTextDocument.FindFlag.FindCaseSensitively
        return flags

    def _build_pattern(self, query):
        if not query:
            return None
        if self.regex_checkbox.isChecked():
            flags = 0 if self.case_checkbox.isChecked() else re.IGNORECASE
            try:
                return re.compile(query, flags)
            except re.error:
                return None
        return query

    def _collect_matches(self, text, query):
        pattern = self._build_pattern(query)
        if pattern is None:
            return []

        if self.regex_checkbox.isChecked():
            matches = []
            for match in pattern.finditer(text):
                start, end = match.span()
                if self.whole_word_checkbox.isChecked():
                    if (start > 0 and text[start - 1].isalnum()) or (end < len(text) and text[end].isalnum()):
                        continue
                matches.append((start, end))
            return matches

        if self.whole_word_checkbox.isChecked():
            matches = []
            needle = query
            if not self.case_checkbox.isChecked():
                text_normal = text.lower()
                needle = query.lower()
            else:
                text_normal = text
            index = 0
            while True:
                idx = text_normal.find(needle, index)
                if idx < 0:
                    break
                before_ok = idx == 0 or not text_normal[idx - 1].isalnum()
                after_ok = idx + len(needle) >= len(text_normal) or not text_normal[idx + len(needle)].isalnum()
                if before_ok and after_ok:
                    matches.append((idx, idx + len(needle)))
                index = idx + len(needle)
            return matches

        if self.case_checkbox.isChecked():
            return [(idx, idx + len(query)) for idx in range(len(text)) if text.startswith(query, idx)]

        return [(idx, idx + len(query)) for idx in range(len(text)) if text.lower().startswith(query.lower(), idx)]

    def findNext(self):
        query = self.search_edit.text().strip()
        if not query:
            self.status_label.setText(self.lang_mgr.t('messages', 'empty_search', default='请输入要查找的内容'))
            return

        if self.editor is None:
            self.status_label.setText(self.lang_mgr.t('messages', 'error', default='错误') + ': ' + self.lang_mgr.t('messages', 'editor_missing', default='编辑器不可用'))
            return

        self.status_label.setText(self.lang_mgr.t('status_bar', 'searching', default='正在查找...'))
        worker = threading.Thread(target=self._search_worker, args=(query,), daemon=True)
        worker.start()

    def _search_worker(self, query):
        text = self.editor.toPlainText()
        matches = self._collect_matches(text, query)
        if matches:
            first_match = matches[0]
        else:
            first_match = None
        self.search_result_ready.emit({'count': len(matches), 'first': first_match, 'query': query})

    def _on_search_result_ready(self, payload):
        count = payload.get('count', 0)
        if count == 0:
            self.status_label.setText(self.lang_mgr.t('messages', 'no_matches_found', default='未找到匹配项'))
            return

        first = payload.get('first')
        if first is None:
            self.status_label.setText(self.lang_mgr.t('messages', 'no_matches_found', default='未找到匹配项'))
            return

        start, end = first
        cursor = self.editor.textCursor()
        cursor.setPosition(start)
        cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
        self.editor.setTextCursor(cursor)
        self.editor.centerCursor()
        self.status_label.setText(self.lang_mgr.t('messages', 'matches_found', default='已找到匹配项', count=count) if hasattr(self.lang_mgr, 't') else f'已找到 {count} 处匹配')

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
            selected_text = cursor.selectedText()
            if selected_text and (selected_text == query or (not self.case_checkbox.isChecked() and selected_text.lower() == query.lower())):
                cursor.insertText(replace_text)
                self.status_label.setText(self.lang_mgr.t('messages', 'replace_success', default='已替换当前匹配项'))
                return

        self.findNext()
        cursor = self.editor.textCursor()
        if cursor.hasSelection():
            selected_text = cursor.selectedText()
            if selected_text and (selected_text == query or (not self.case_checkbox.isChecked() and selected_text.lower() == query.lower())):
                cursor.insertText(replace_text)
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
        worker = threading.Thread(target=self._replace_all_worker, args=(query, replace_text), daemon=True)
        worker.start()

    def _replace_all_worker(self, query, replace_text):
        original = self.editor.toPlainText()
        pattern = self._build_pattern(query)
        replaced_text = original
        count = 0

        if pattern is None:
            self.replace_result_ready.emit({'count': 0, 'text': original})
            return

        if self.regex_checkbox.isChecked():
            def repl(match):
                nonlocal count
                count += 1
                return match.expand(replace_text)
            replaced_text = pattern.sub(repl, original)
        else:
            if self.whole_word_checkbox.isChecked():
                result_parts = []
                cursor = 0
                if self.case_checkbox.isChecked():
                    text_source = original
                    query_source = query
                else:
                    text_source = original.lower()
                    query_source = query.lower()
                while True:
                    idx = text_source.find(query_source, cursor)
                    if idx < 0:
                        break
                    before_ok = idx == 0 or not text_source[idx - 1].isalnum()
                    after_ok = idx + len(query_source) >= len(text_source) or not text_source[idx + len(query_source)].isalnum()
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
                if self.case_checkbox.isChecked():
                    count = original.count(query)
                    replaced_text = original.replace(query, replace_text)
                else:
                    import re as _re
                    pattern_text = re.escape(query)
                    count = len(_re.findall(_re.compile(pattern_text, re.IGNORECASE), original))
                    replaced_text = _re.sub(pattern_text, lambda _: replace_text, original, flags=re.IGNORECASE)

        self.replace_result_ready.emit({'count': count, 'text': replaced_text})

    def _on_replace_result_ready(self, payload):
        count = payload.get('count', 0)
        text = payload.get('text', '')
        if count == 0:
            self.status_label.setText(self.lang_mgr.t('messages', 'no_matches_found', default='未找到匹配项'))
            return
        self.editor.setPlainText(text)
        self.status_label.setText(self.lang_mgr.t('messages', 'replace_all_success', default='已替换全部匹配项', count=count) if hasattr(self.lang_mgr, 't') else f'已替换 {count} 处匹配')


class PluginManagementDialog(QDialog):
    """插件管理对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.lang_mgr = get_language_manager()
        logging.info("正在初始化插件管理对话框")
        self.initUI()

    def initUI(self):
        self.setWindowTitle(self.lang_mgr.t('dialogs','plugin_management', default='插件管理'))
        self.resize(500, 400)

        layout = QVBoxLayout()

        # 插件列表
        self.plugin_list = QListWidget()
        self.refreshPluginList()
        layout.addWidget(self.plugin_list)

        # 按钮布局
        button_layout = QHBoxLayout()

        self.refresh_btn = QPushButton(self.lang_mgr.t('dialogs','refresh', default='刷新'))
        self.refresh_btn.clicked.connect(self.refreshPluginList)
        button_layout.addWidget(self.refresh_btn)

        self.delete_btn = QPushButton(self.lang_mgr.t('dialogs','delete', default='删除'))
        self.delete_btn.clicked.connect(self.deleteSelectedPlugin)
        button_layout.addWidget(self.delete_btn)

        self.close_btn = QPushButton(self.lang_mgr.t('dialogs','close', default='关闭'))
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
            QMessageBox.warning(self, self.lang_mgr.t('messages','warning', default='警告'), self.lang_mgr.t('dialogs','select_plugin_first', default='请先选择要删除的插件'))
            logging.warn("用户尝试删除插件但未选择任何插件")
            return

        for item in selected_items:
            plugin_name = item.text()
            reply = QMessageBox.question(
                self, self.lang_mgr.t('messages','confirm', default='确认删除'), self.lang_mgr.t('dialogs','confirm_delete_plugin', plugin=plugin_name, default=f'确定要删除插件 {plugin_name} 吗？'),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            logging.info(f"用户尝试删除插件 {plugin_name}, 用户选择: {'Yes' if reply == QMessageBox.StandardButton.Yes else 'No'}")

            if reply == QMessageBox.StandardButton.Yes:
                plugin_path = os.path.join("plugins", plugin_name)
                try:
                    os.remove(plugin_path)      #我The Lost Aria终于98%精准度了哈哈哈！
                    self.plugin_list.takeItem(self.plugin_list.row(item))
                    QMessageBox.information(self, self.lang_mgr.t('messages','success', default='成功'), self.lang_mgr.t('messages','plugin_deleted', plugin=plugin_name, default=f'插件 {plugin_name} 已删除'))
                    logging.info(f"插件 {plugin_name} 已删除")
                except Exception as e:
                    QMessageBox.critical(self, self.lang_mgr.t('messages','error', default='错误'), self.lang_mgr.t('messages','plugin_delete_failed', error=str(e), default=f'删除插件失败: {str(e)}'))
                    logging.error(f"删除插件 {plugin_name} 失败: {str(e)}")


def main():
    logging.info("老大我们这样真的能拿到STAR吗")
    app = QApplication(sys.argv)
    app.setApplicationName('云墨笔记')
    app.setOrganizationName('Yunmo')
    logging.info("正在启动")
    logging.info("加载配置文件")
    
    # 初始化语言管理器
    from language_manager import init_language_manager
    current_lang = config_manager.get("language", "zh-CN")
    logging.info(f"当前语言设置: {current_lang}, 正在初始化语言管理器")
    #算我求你了去爱发电给点赞助吧
    init_language_manager(current_lang)

    # 检查是否有命令行参数传入文件名
    file_to_open = None
    logging.info("检查命令行参数")
    if len(sys.argv) > 1:
        logging.info(f"命令行参数传入文件: {sys.argv[1]}")
        file_to_open = sys.argv[1]  # 获取第一个参数作为文件路径
    #这官方魔怔了，是个魔方
    # Load QSS plugins from config (if any) and apply to QApplication
    try:
        from lib_1 import plugin_manager
        plugin_manager.load_plugins(QApplication.instance())
        logging.info("已加载插件")
        #关注塔菲喵~关注塔菲谢谢喵~
    except Exception:
        pass
    window = MainWindow(file_to_open)
    window.show()
    logging.info("主窗口显示")

    sys.exit(app.exec())


if __name__ == '__main__':
    main()
    #原神！启动！
