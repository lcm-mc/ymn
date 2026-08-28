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
import shutil
import platform
from logging.handlers import RotatingFileHandler
from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *
# 以下为自定义库
from lib_1.advanced_text_edit import *
from lib_2.syntax_checker import *
from lib_2.syntax_checker import SyntaxChecker
from lib_1.config_manager import *
from lib_1.plugin_manager import *
from lib_1 import plugin_manager
from lib_1.preview_window import *
from lib_1.system_integration import *
from language_manager import *
from language_manager import init_language_manager


# 帮助在后台运行阻塞任务并将结果传回主线程
def run_in_background(func, on_done=None, on_error=None):
    """
    可读性？不存在的
    """
    result = {'res': None, 'err': None}

    def _worker():
        try:
            result['res'] = func()
        except Exception as e:
            logging.exception("后台任务发生异常")
            result['err'] = e

    t = threading.Thread(target=_worker, daemon=True)
    t.start()

    def _poll():
        if t.is_alive():
            QTimer.singleShot(50, _poll)
            return
        if result.get('err') and on_error:
            try:
                on_error(result['err'])
            except Exception:
                logging.exception("on_error 回调执行时发生异常")
        else:
            if on_done:
                try:
                    on_done(result.get('res'))              # 脑子靠耶
                except Exception:
                    logging.exception("on_done 回调执行时发生异常")

    QTimer.singleShot(50, _poll)
    return t


class MainWindow(QMainWindow):
    def __init__(self, file_to_open=None):
        super().__init__()
        self.system_monitor_timer = None
        self.version_label = None
        self.ram_cpu_label = None
        self.file_to_open = file_to_open
        # 获取全局语言管理器
        self.lang_mgr = get_language_manager()
        logging.info("正在初始化主窗口")            #侬个小风树噶子桑句四宁过话咯那阿姆宗撒来撇恩子徐头刮起噶宁。
        self.initUI()
        logging.info("主窗口初始化完成")

    def initUI(self):
        self.setWindowTitle(self.lang_mgr.t('app', 'title', default='云墨笔记 - Yunmo Note'))
        logging.debug("设置窗口标题: %s", self.windowTitle())

        # 从配置中恢复窗口大小
        width = config_manager.get("window_width", 800)
        height = config_manager.get("window_height", 600)
        self.resize(width, height)
        logging.debug("窗口大小设置为: %dx%d", width, height)

        # 创建中央高级文本编辑区域
        self.text_edit = AdvancedTextEdit()

        # 插件面板：供 Node.js 插件添加 GUI 控件
        self.plugin_panel_container = QScrollArea()
        self.plugin_panel_container.setWidgetResizable(True)
        self.plugin_panel_widget = QWidget()
        self.plugin_panel_layout = QVBoxLayout(self.plugin_panel_widget)
        self.plugin_panel_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.plugin_panel_layout.addStretch(1)
        self.plugin_panel_container.setWidget(self.plugin_panel_widget)
        self.plugin_panel_container.setMinimumWidth(240)
        self.plugin_panel_container.setVisible(False)

        # 主分栏：编辑器 + 插件面板
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.addWidget(self.text_edit)
        self.splitter.addWidget(self.plugin_panel_container)
        self.splitter.setStretchFactor(0, 1)
        self.splitter.setStretchFactor(1, 0)
        self.setCentralWidget(self.splitter)
        self.splitter.setSizes([700, 260])

        # 当前已启动的 Node 插件宿主（供停止管理）
        self._node_plugin_hosts = []
        logging.debug("已创建中央文本编辑区域与插件面板")

        # 从配置中恢复字体设置
        font_family = config_manager.get("font_family", "Microsoft YaHei")
        font_size = config_manager.get("font_size", 10)
        font = QFont(font_family, font_size)
        self.text_edit.setFont(font)
        logging.debug("字体设置: %s %dpt", font.family(), font.pointSize())

        # 连接语法检查结果信号
        self.text_edit.syntax_check_result.connect(self.on_syntax_check_result)

        # 创建菜单栏
        self.createMenus()

        # 创建工具栏
        self.createToolBars()

        # 创建状态栏
        self.createStatusBar()

        # 设置窗口图标
        self.setWindowIcon(QIcon('favicon.ico'))
        logging.debug("窗口图标已设置")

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
                    logging.debug("已应用全局 QSS 样式: %s", style_path)
                else:
                    self.setStyleSheet(qss)  #捷克人我*你M
                    logging.debug("已应用窗口 QSS 样式: %s", style_path)
            else:
                app = QApplication.instance()
                if app:
                    app.setStyleSheet("")
                else:
                    self.setStyleSheet("")
                logging.debug("未找到 QSS 样式文件，使用默认样式: %s", style_path)
        except Exception:
            # 任何异常时确保不抛出，保持默认样式
            try:
                app = QApplication.instance()
                if app:
                    app.setStyleSheet("")
                else:
                    self.setStyleSheet("")
            except Exception as err:
                logging.error(err)

        # 如果有指定文件需要打开，则打开它
        if self.file_to_open and os.path.exists(self.file_to_open):
            self.openSpecificFile(self.file_to_open)

    def createMenus(self):
        logging.debug("开始创建菜单栏")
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

        # 分割线
        system_integration_menu.addSeparator()

        # 清理日志
        clear_logs_action = QAction(self.lang_mgr.t('system_menu', 'clear_logs'), self)
        clear_logs_action.triggered.connect(self.clearLogs)
        system_integration_menu.addAction(clear_logs_action)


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
        logging.debug("菜单栏创建完成")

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
            self.lang_mgr.t('file_filters', 'javascript') + ';;' +
            self.lang_mgr.t('file_filters', 'vbs') + ';;' +
            self.lang_mgr.t('file_filters', 'bat') + ';;' +
            self.lang_mgr.t('file_filters', 'all_files')
        )
            #你为什么要来看我这猎奇代码
    def _getPluginFilters(self):
        """获取插件文件过滤器字符串"""
        return (
            self.lang_mgr.t('file_filters', 'plugin_files') + ';;' +
            self.lang_mgr.t('file_filters', 'javascript') + ';;' +
            self.lang_mgr.t('file_filters', 'qt_style') + ';;' +
            self.lang_mgr.t('file_filters', 'all_files')
        )
    
    def changeLanguage(self, language_code):
        """切换语言"""
        logging.info("用户切换语言: %s", language_code)
        if self.lang_mgr.change_language(language_code):
            # 保存语言设置
            config_manager.set("language", language_code)
            # 提示用户重启应用
            QMessageBox.information(
                self,
                self.lang_mgr.t('language_messages', 'language_changed_title', default='语言切换'),
                self.lang_mgr.t('language_messages', 'language_changed_message', default='语言已切换，需要重启应用程序才能完全生效。'),
            )
            # 优雅关闭：先停止 Node 插件子进程，再关闭窗口，避免 sys.exit 直接
            # 退出导致子进程残留或未清理状态。
            try:
                self.stopActivePlugins()
            except Exception:
                logging.exception("切换语言时停止插件失败")
            try:
                self.close()
            except Exception:
                pass
            app = QApplication.instance()
            if app:
                app.quit()
            return

        # 切换失败（如语言不受支持）：仅记录日志，不中断程序
        logging.warning("语言切换失败: %s", language_code)

    def createToolBars(self):
        logging.debug("开始创建工具栏")
        # 主工具栏
        toolbar = self.addToolBar('Main')

        # 新建
        new_btn = QAction(self.lang_mgr.t('toolbar', 'new'), self)
        new_btn.triggered.connect(self.newFile)
        toolbar.addAction(new_btn)

        # 打开
        open_btn = QAction(self.lang_mgr.t('toolbar', 'open'), self)
        open_btn.triggered.connect(self.openFile)    #你知道吗这行代码是作者穿女装写的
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
        logging.debug("工具栏创建完成")

    def createStatusBar(self):
        logging.debug("开始创建状态栏")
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
        logging.debug("状态栏创建完成")

    def update_version_info(self):
        """更新版本信息"""
        # 版本文件位于 src/data/version.txt，按 main.py 所在目录解析绝对路径，
        # 避免依赖启动时的当前工作目录（否则打包/换目录启动时找不到）。
        main_py_dir = os.path.dirname(os.path.abspath(__file__))  # src目录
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
        log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'log')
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



    def _open_file_path(self, file_path, warn_on_failure=False):
        """统一加载文件：后台加载（HTML 同步加载以保证内容可见），成功后更新标题/状态栏/最近文件。"""
        def _load():
            return self.text_edit.load_file_with_highlighting(file_path)

        def _on_done(result):
            if result:
                self.current_file_path = file_path
                file_ext = os.path.splitext(file_path)[1].lstrip('.').lower()
                self.setWindowTitle(f"{self.lang_mgr.t('app', 'app_name', default='云墨笔记')} - {file_path}")
                self.status_label.setText(self.lang_mgr.t('status_bar', 'opened', path=file_path, default=f'已打开: {file_path}'))
                self.format_label.setText(f"{self.lang_mgr.t('status_bar', 'format')}: {file_ext}")
                logging.info(f"文件已加载: {file_path}")
                config_manager.update_recent_files(file_path)
            else:
                logging.warning(f"加载文件失败或被取消: {file_path}")
                if warn_on_failure:
                    QMessageBox.warning(self, self.lang_mgr.t('messages', 'warning', default='警告'), self.lang_mgr.t('messages', 'file_load_failed', default='加载文件失败'))

        # HTML 文件优先同步加载，确保编辑器立即显示内容（其余文件后台加载）
        file_ext = os.path.splitext(file_path)[1].lstrip('.').lower()
        if file_ext in ('html', 'htm'):
            try:
                _on_done(_load())
            except Exception as e:
                logging.exception('同步加载 HTML 文件失败，退回到后台加载: %s', e)
                run_in_background(_load, on_done=_on_done, on_error=lambda e: QMessageBox.critical(self, self.lang_mgr.t('messages', 'error', default='错误'), str(e)))
        else:
            run_in_background(_load, on_done=_on_done, on_error=lambda e: QMessageBox.critical(self, self.lang_mgr.t('messages', 'error', default='错误'), str(e)))

    def openSpecificFile(self, file_path):
        """打开指定的文件。"""
        self._open_file_path(file_path)

    def newFile(self):
        """新建文件"""
        self.text_edit.clear()
        self.current_file_path = ''
        self.setWindowTitle(f"{self.lang_mgr.t('app','app_name', default='云墨笔记')} - {self.lang_mgr.t('titles','new_file', default='新建文件')}")
        self.status_label.setText(self.lang_mgr.t('status_bar','new', default='新建文件'))
        self.format_label.setText(f"{self.lang_mgr.t('status_bar','format')}: {self.lang_mgr.t('formats','text', default='文本')}")
        logging.info("用户选择新建文件")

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

    def saveFile(self):
        """保存文件（后台保存以避免阻塞）。"""
        if not self.current_file_path:
            logging.debug("当前无文件路径，转入另存为")
            self.saveAsFile()
            return

        def _save():
            return self.text_edit.save_file()

        def _on_done(result):
            if result:
                self.status_label.setText(self.lang_mgr.t('status_bar', 'saved', path=self.current_file_path))
                logging.info(f"文件已保存: {self.current_file_path}")
            else:
                QMessageBox.warning(self, self.lang_mgr.t('messages','warning', default='警告'), self.lang_mgr.t('messages','file_save_failed', default='保存文件失败'))

        run_in_background(_save, on_done=_on_done, on_error=lambda e: QMessageBox.critical(self, self.lang_mgr.t('messages','error', default='错误'), str(e)))

    def saveAsFile(self):
        """另存为文件（后台保存以避免阻塞）。"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, self.lang_mgr.t('dialogs', 'save_file'), '',
            self._getFileFilters()
        )
        logging.info(f"用户选择另存为路径: {file_path}")
        if not file_path:
            return

        def _save():
            return self.text_edit.save_file(file_path)

        def _on_done(result):
            if result:
                self.current_file_path = file_path
                file_ext = os.path.splitext(file_path)[1].lstrip('.').lower()
                self.setWindowTitle(f'{self.lang_mgr.t("app_name")} - {file_path}')
                self.status_label.setText(self.lang_mgr.t('status_bar', 'saved', path=file_path))
                self.format_label.setText(f"{self.lang_mgr.t('status_bar', 'format')}: {file_ext}")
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

    def loadRecentFile(self, file_path):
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

    def on_syntax_check_result(self, is_valid, messages):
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
            os.makedirs("plugins", exist_ok=True)
            dest = os.path.join("plugins", plugin_filename)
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

        plugin_path = os.path.join("plugins", plugin_name)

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

    def set_editor_text(self, text):
        if self.text_edit:
            self.text_edit.setPlainText(text)

    def get_selected_text(self):
        if self.text_edit:
            try:
                return self.text_edit.textCursor().selectedText()
            except Exception:
                return ''
        return ''

    def replace_selected_text(self, text):
        if self.text_edit:
            cursor = self.text_edit.textCursor()
            if cursor.hasSelection():
                cursor.insertText(text)
                self.text_edit.setTextCursor(cursor)

    def insert_text(self, text):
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

    def insert_text_at(self, position, text):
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

    def set_document_modified(self, modified):
        if not self.text_edit:
            return False
        self.text_edit.document().setModified(bool(modified))
        return True

    def get_current_file_format(self):
        try:
            return self.text_edit.get_current_file_format()
        except Exception:
            return ''

    def show_status_message(self, text, timeout=0):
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

    def closeEvent(self, event):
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
        # 优化：维护完整匹配列表与当前索引，支持高亮全部/循环导航/第N处状态
        self._matches = []          # [(start, end), ...]
        self._match_index = -1      # 当前匹配在 _matches 内的索引（-1 无）
        self._query = ''
        # 性能：搜索代计数器用于丢弃过期后台搜索结果；高亮数量上限避免卡顿
        self._search_generation = 0
        self._highlight_limit = 2000
        # 性能：匹配收集上限——避免超长文本/高频词产生数百万条匹配拖慢查找
        self._match_cap = 100000
        # 性能：文本快照缓存——文本未变化时避免重复 toPlainText()（长文本复制是主要开销）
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
        return self._cached_text

    def initUI(self):
        self.setWindowTitle(self.lang_mgr.t('dialogs', 'find_replace', default='查找和替换'))
        self.resize(440, 210)
        self.setModal(False)
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)

        layout = QVBoxLayout(self)
        form = QGridLayout()

        self.search_label = QLabel(self.lang_mgr.t('dialogs', 'find', default='查找:'))
        self.search_edit = QLineEdit()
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
        # 选项变化时自动重新搜索 + 更新高亮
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

        # 快捷键：F3 下一个 / Shift+F3 上一个 / Ctrl+Enter 下一个 / Shift+Enter 上一个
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

    # -- 选项 / 输入变化自动重搜 ----------------------------------------
    def _on_query_changed(self, _text):
        self._schedule_research()

    def _on_options_changed(self):
        self._schedule_research()

    def _schedule_research(self):
        query = self.search_edit.text().strip()
        if not query:
            self._clear_search_state()
            return
        # 输入防抖：延迟 250ms 自动搜索并高亮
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
        # 代 +1：使任何进行中的旧搜索结果作废
        self._search_generation += 1
        gen = self._search_generation
        # 主线程取文本和选项（避免后台线程访问 QWidget），线程只处理纯字符串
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

    def _get_search_flags(self):
        flags = QTextDocument.FindFlag(0)
        if self.case_checkbox.isChecked():
            flags |= QTextDocument.FindFlag.FindCaseSensitively
        return flags

    def _grab_options(self):
        """在主线程抓取搜索选项（供后台线程使用，避免跨线程访问控件）。"""
        return {
            'regex': self.regex_checkbox.isChecked(),
            'case': self.case_checkbox.isChecked(),
            'whole': self.whole_word_checkbox.isChecked(),
        }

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

    def _collect_matches(self, text, query, _opt=None):
        # 选项优先用传入 dict（后台线程用），否则从控件读取（主线程用）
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

        # 正则表达式搜索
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

        # 忽略大小写时避免重复调用 lower()：一次归一化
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
            # 整词：边界判断使用原生 isalnum（完整 Unicode 支持）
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

        # 普通匹配：find 循环已是最快的 C 实现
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

        # 若已有当前结果（query/size 匹配），直接按下一次（循环）
        if self._matches and self._query == query:
            matches = self._matches
            cur_start = self.editor.textCursor().selectionStart()
            # 指向严格大于当前匹配起点（光标）的下一个；若用当前索引则 +1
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
        # 高亮：开关开启则高亮全部，否则仅高亮当前匹配作导航反馈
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

    # -- 高亮 -------------------------------------------------------------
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

        # 决定要渲染的匹配：优先当前匹配，其余截取前 limit 条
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
        # 丢弃过期结果（用户又输入了新内容或触发新搜索）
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

        # 自动重搜（locate=False）只更新列表/计数/高亮，不移动光标
        if not payload.get('locate', True):
            self.status_label.setText(self._match_status_text(matches, -1))
            if self.highlight_btn.isChecked():
                self._refresh_highlight()
            return

        forward = payload.get('forward', True)
        # 定位：以当前光标为准找第一个（向后/向前）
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

        # 没有选中匹配：先定位下一个匹配再替换
        self.findNext()
        cursor = self.editor.textCursor()
        if cursor.hasSelection():
            sel = cursor.selectedText()
            if sel and (sel == query or (not self.case_checkbox.isChecked() and sel.lower() == query.lower())):
                self._do_replace_current(cursor, replace_text)

    def _do_replace_current(self, cursor, replace_text):
        """执行替换并把光标放到替换文本尾部，随后重新搜索并定位下一个匹配。"""
        cursor.insertText(replace_text)
        # 替换后匹配坐标失效，重新搜索并从当前光标位置向后定位下一个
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
        # 主线程预取文本与选项（避免后台线程访问 QWidget / 重复 toPlainText）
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
            # 正则：替换串含反向引用（$1 等）才用 lambda expand；否则 subn 一次扫描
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
                # 整词替换：isalnum（Unicode 感知）逐段拼接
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
                    # 忽略大小写：subn 一次扫描既替换又计数（比 findall+sub 快近一倍）
                    pattern_text = re.escape(query)
                    replaced_text, count = re.subn(pattern_text, replace_text, original, flags=re.IGNORECASE)

        t1 = time.time()
        logging.debug(f"替换完成: query={query!r} count={count} time={t1-t0:.3f}s")
        self.replace_result_ready.emit({'count': count, 'text': replaced_text})

    def _on_replace_result_ready(self, payload):
        count = payload.get('count', 0)
        text = payload.get('text', '')
        if count == 0:
            self.status_label.setText(self.lang_mgr.t('messages', 'no_matches_found', default='未找到匹配项')) #提示
            return
        # 记录替换前的光标位置与滚动，尽量保持视口稳定
        before_pos = self.editor.textCursor().position() if self.editor else 0
        self.editor.setPlainText(text)
        # setPlainText 会重置文档 modified 标志；若不重新置位，
        # 大文件（软分段加载、_raw_content 存在）保存时会原样写回原始内容，
        # 导致替换结果静默丢失。
        self.editor.document().setModified(True)
        # 替换后所有匹配坐标失效，清空匹配列表与高亮
        self._matches = []
        self._match_index = -1
        self._clear_highlight()
        msg = self.lang_mgr.t('messages', 'replace_all_success', default='已替换全部匹配项').format(count=count) \
            if hasattr(self.lang_mgr, 't') else f'已替换 {count} 处匹配'
        self.status_label.setText(f'{msg}（{count} 处）')

    def closeEvent(self, event):
        # 关闭对话框时移除高亮，避免残留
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
        """刷新插件列表（后台读取以避免阻塞）。"""
        self.plugin_list.clear()

        def _get():
            return plugin_manager.get_available_plugins()

        def _on_done(res):
            try:
                self.plugin_list.addItems(res)
            except Exception:
                logging.exception("更新插件列表失败")

        run_in_background(_get, on_done=_on_done, on_error=lambda e: logging.error(f"获取插件列表异常: {e}"))

    def deleteSelectedPlugin(self):
        """删除选中的插件"""
        selected_items = self.plugin_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, self.lang_mgr.t('messages','warning', default='警告'), self.lang_mgr.t('dialogs','select_plugin_first', default='请先选择要删除的插件'))
            logging.warning("用户尝试删除插件但未选择任何插件")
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


def clear_log_files(log_dir):
    """
    清理日志目录中的日志文件：
    1. 关闭并移除指向该目录的日志文件处理器；
    2. 删除目录中的日志文件（若文件被占用无法删除，则回退为清空内容）；
    3. 重建被关闭的文件处理器，确保后续日志继续写入。

    返回 (removed_files, errors)：
        removed_files: 已删除（或清空）的文件名列表
        errors: 清理过程中产生的错误信息列表
    """
    abs_log_dir = os.path.abspath(log_dir)
    targets = []      # (logger, baseFilename, is_rotating, formatter)
    errors = []
    removed_files = []

    # 1. 关闭并移除指向日志目录的文件处理器
    for logger in (logging.getLogger(), logging.getLogger('yunmo')):
        for handler in list(logger.handlers):
            if isinstance(handler, logging.FileHandler):
                try:
                    if os.path.abspath(handler.baseFilename).startswith(abs_log_dir + os.sep):
                        targets.append((logger, handler.baseFilename, isinstance(handler, RotatingFileHandler), handler.formatter))
                        handler.close()
                        logger.removeHandler(handler)
                        logging.debug("已关闭日志处理器: %s", handler.baseFilename)
                except Exception as e:
                    errors.append(f"关闭日志处理器失败: {e}")

    # 2. 删除日志文件（失败时回退为截断清空）
    if os.path.isdir(log_dir):
        for name in sorted(os.listdir(log_dir)):
            file_path = os.path.join(log_dir, name)
            if not os.path.isfile(file_path):
                continue
            try:
                os.remove(file_path)
                removed_files.append(name)
            except Exception as e:
                errors.append(f"删除 {name} 失败: {e}")
                try:
                    with open(file_path, 'w', encoding='utf-8'):
                        pass
                    removed_files.append(f"{name} (已清空内容)")
                except Exception as e2:
                    errors.append(f"清空 {name} 失败: {e2}")

    # 3. 重建被关闭的文件处理器，保证后续日志仍然写入
    for logger, base_filename, rotating, formatter in targets:
        try:
            if rotating:
                handler = RotatingFileHandler(base_filename, maxBytes=5 * 1024 * 1024, backupCount=3, encoding='utf-8')
            else:
                handler = logging.FileHandler(base_filename, encoding='utf-8')
            if formatter is not None:
                handler.setFormatter(formatter)
            logger.addHandler(handler)
            logging.debug("已重建日志处理器: %s", base_filename)
        except Exception as e:
            errors.append(f"重建日志处理器 {base_filename} 失败: {e}")           #FUUUUUUUUUUUUUUUUUUUUCK

    return removed_files, errors


def main():
    # Initialize logging early so subsequent modules get logs.
    log_dir = os.path.join(os.path.dirname(__file__), 'log')
    try:
        os.makedirs(log_dir, exist_ok=True)
    except Exception:
        pass
    log_file = os.path.join(log_dir, 'yunmo.log')
    handler = RotatingFileHandler(log_file, maxBytes=5 * 1024 * 1024, backupCount=3, encoding='utf-8')
    formatter = logging.Formatter('%(asctime)s %(levelname)s %(name)s %(message)s')
    handler.setFormatter(formatter)
    root_logger = logging.getLogger()
    # 避免在重复运行时添加重复的处理程序
    if not any(isinstance(h, RotatingFileHandler) and getattr(h, 'baseFilename', None) == os.path.abspath(log_file) for h in root_logger.handlers):
        root_logger.addHandler(handler)
    # 确保在开发期间至少有一个用于 stderr 的流处理器
    if not any(isinstance(h, logging.StreamHandler) for h in root_logger.handlers):
        stream = logging.StreamHandler()
        stream.setFormatter(formatter)
        root_logger.addHandler(stream)
    root_logger.setLevel(logging.DEBUG)
    logging.info("日志已初始化: %s", log_file)
    logging.debug("日志级别: DEBUG 已启用（包含 INFO/WARNING/ERROR）")
    logging.info("运行环境: Python %s, %s %s (%s)", platform.python_version(), platform.system(), platform.release(), platform.machine())

    # 启用 faulthandler，以便在出现 C 层面的访问冲突/段错误时将堆栈信息写入日志文件
    try:
        import faulthandler, signal
        fh_path = os.path.join(log_dir, 'faulthandler.log')
        fh_file = open(fh_path, 'a', buffering=1, encoding='utf-8')
        faulthandler.enable(file=fh_file)
        try:
            # 尝试注册 SIGSEGV/SIGFPE 等信号的处理
            faulthandler.register(signal.SIGSEGV, file=fh_file, all_threads=True)
            faulthandler.register(signal.SIGFPE, file=fh_file, all_threads=True)
        except Exception:
            # 可能在 Windows 上不完全支持 register，但 enable 已足够用于收集崩溃堆栈
            pass
        logging.info("faulthandler 已启用，路径: %s", fh_path)
    except Exception as e:
        logging.warning("无法启用 faulthandler: %s", e)

    app = QApplication(sys.argv)
    app.setApplicationName('云墨笔记')
    app.setOrganizationName('Yunmo')            #Noway
    logging.info("正在启动")
    logging.info("加载配置文件")
    
    # 初始化语言管理器

    current_lang = config_manager.get("language", "zh-CN")
    logging.info(f"当前语言设置: {current_lang}, 正在初始化语言管理器")
    logging.info("来看日志是遇到什么问题了吗？去提个Issues吧awa~")
    logging.debug(":)欢迎加入作者的小群: 246030172")
    init_language_manager(current_lang)

    # 检查是否有命令行参数传入文件名
    file_to_open = None
    logging.info("检查命令行参数")
    if len(sys.argv) > 1:
        logging.info(f"命令行参数传入文件: {sys.argv[1]}")
        file_to_open = sys.argv[1]  # 获取第一个参数作为文件路径
    #这官方魔怔了，是个魔方


    # 加载配置中记录的 QSS 插件。
    # 注意：setStyleSheet() 是 QApplication 的 GUI 调用，不能在后台线程里执行，
    # 否则在 Windows 上触发 RPC_E_WRONG_THREAD (0x8001010d) 崩溃
    # 因此这里只把「读取插件文件内容」放到后台线程，应用样式始终在主线程完成
    try:
        # 读取插件内容（纯文件 I/O，可后台执行）
        def _read_qss_plugins():
            loaded = []
            for fname in plugin_manager.get_available_plugins():
                if not plugin_manager.fname_is_qss(fname):
                    continue
                path = os.path.join(plugin_manager.PLUGINS_DIR, fname)
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        loaded.append(f.read())
                    logging.info('读取样式插件: %s', fname)
                except Exception as e:
                    logging.error('读取 qss 插件失败 %s: %s', fname, e)
            return loaded

        def _apply_qss(qss_parts):
            app = QApplication.instance()
            if not app or not qss_parts:
                if not qss_parts:
                    logging.info('无 QSS 插件需要应用')            #awa
                return
            combined = '\n'.join(qss_parts)
            try:
                app.setStyleSheet(combined)
                logging.info("已应用 %d 个 QSS 插件样式", len(qss_parts))
            except Exception as e:
                logging.error('应用 QSS 插件样式失败: %s', e)

        run_in_background(_read_qss_plugins, on_done=_apply_qss)
    except Exception:
        logging.exception("无法导入 plugin_manager")
    # 写不动了
    window = MainWindow(file_to_open)
    window.show()
    logging.info("主窗口显示")

    exit_code = app.exec()
    logging.info("应用程序退出，退出码: %d", exit_code)
    sys.exit(exit_code)


if __name__ == '__main__':
    main()
    #:(
