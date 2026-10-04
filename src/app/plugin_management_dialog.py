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

import os
import logging
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from language_manager import get_language_manager
from app import plugin_manager
from app.app_utils import run_in_background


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

        #  插件列表
        self.plugin_list = QListWidget()
        self.refreshPluginList()
        layout.addWidget(self.plugin_list)# 你的胆子真是肥嘟嘟的


        #  按钮布局
        button_layout = QHBoxLayout()

        self.refresh_btn = QPushButton(self.lang_mgr.t('dialogs','refresh', default='刷新'))
        self.refresh_btn.clicked.connect(self.refreshPluginList)
        button_layout.addWidget(self.refresh_btn)

        self.delete_btn = QPushButton(self.lang_mgr.t('dialogs','delete', default='删除'))
        self.delete_btn.clicked.connect(self.deleteSelectedPlugin)
        button_layout.addWidget(self.delete_btn)

        self.close_btn = QPushButton(self.lang_mgr.t('dialogs','close', default='关闭'))
        self.close_btn.clicked.connect(self.close)              #  ：）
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
                #  使用绝对插件目录（与 plugin_manager.PLUGINS_DIR 一致，不依赖 CWD）
                plugin_path = os.path.join(plugin_manager.PLUGINS_DIR, plugin_name)
                try:
                    os.remove(plugin_path)
                    # 同步移除已加载列表，避免 loaded_plugins 残留引用
                    plugin_manager.remove_loaded_plugin(plugin_name)
                    # takeItem 的所有权转给调用方：显式接收并删除，避免对象泄漏
                    removed_item = self.plugin_list.takeItem(self.plugin_list.row(item))
                    if removed_item is not None:
                        del removed_item
                    QMessageBox.information(self, self.lang_mgr.t('messages','success', default='成功'), self.lang_mgr.t('messages','plugin_deleted', plugin=plugin_name, default=f'插件 {plugin_name} 已删除'))
                    logging.info(f"插件 {plugin_name} 已删除")
                except Exception as e:
                    QMessageBox.critical(self, self.lang_mgr.t('messages','error', default='错误'), self.lang_mgr.t('messages','plugin_delete_failed', error=str(e), default=f'删除插件失败: {str(e)}'))
                    logging.error(f"删除插件 {plugin_name} 失败: {str(e)}")

