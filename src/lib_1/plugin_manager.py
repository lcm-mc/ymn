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


import os
from typing import List
from .config_manager import config_manager
from .logger import get_logger

logger = get_logger()

PLUGINS_DIR = os.path.join(os.path.dirname(__file__), '..', 'plugins')
if not os.path.exists(PLUGINS_DIR):
    try:
        os.makedirs(PLUGINS_DIR, exist_ok=True)
    except Exception:
        pass


def get_available_plugins() -> List[str]:
    """Return list of plugin filenames under plugins/"""
    try:
        return [f for f in os.listdir(PLUGINS_DIR) if os.path.isfile(os.path.join(PLUGINS_DIR, f))]
    except Exception as e:
        logger.error('读取插件目录失败: %s', e)
        return []


def add_loaded_plugin(filename: str) -> None:
    loaded = config_manager.get('loaded_plugins', []) or []
    if filename not in loaded:
        loaded.append(filename)
        config_manager.set('loaded_plugins', loaded)
        logger.info('已将插件添加到已加载列表: %s', filename)


def remove_loaded_plugin(filename: str) -> None:
    loaded = config_manager.get('loaded_plugins', []) or []
    if filename in loaded:
        loaded.remove(filename)
        config_manager.set('loaded_plugins', loaded)
        logger.info('已从已加载列表移除插件: %s', filename)


def load_plugins(app=None) -> List[str]:
    """Load .qss plugins recorded in config 'loaded_plugins'. Apply styles to QApplication if provided.
    Returns list of successfully loaded plugin filenames.
    """
    loaded = config_manager.get('loaded_plugins', []) or []
    applied = []
    combined_qss = ''
    for fname in loaded:
        path = os.path.join(PLUGINS_DIR, fname)
        if not os.path.exists(path):
            logger.warning('已配置但找不到插件文件，跳过: %s', path)
            continue
        if not fname.lower().endswith('.qss'):
            logger.warning('插件不是 .qss 文件，跳过: %s', fname)
            continue
        try:
            with open(path, 'r', encoding='utf-8') as f:
                qss = f.read()
            combined_qss += '\n' + qss
            applied.append(fname)
            logger.info('加载样式插件: %s', fname)
        except Exception as e:
            logger.error('读取 qss 插件失败 %s: %s', fname, e) #哈哈哈我要让猎奇注释遍布整个项目！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！
            continue
    if app and combined_qss:
        try:
            app.setStyleSheet(combined_qss)
            logger.info('已应用 %d 个 QSS 插件样式', len(applied))
        except Exception as e:
            logger.error('应用样式失败: %s', e)
    return applied


def execute_plugin(plugin_path: str) -> (bool, str):
    """For compatibility with UI: executing a plugin path. For .qss, load it and add to loaded list.
    Returns (success, message)
    """
    try:
        if not os.path.exists(plugin_path):
            return False, '插件文件不存在'
        name = os.path.basename(plugin_path)
        # If qss, ensure it's in plugins dir
        dest = os.path.join(PLUGINS_DIR, name)
        if os.path.abspath(plugin_path) != os.path.abspath(dest):
            try:
                import shutil
                shutil.copy2(plugin_path, dest)
                logger.info('已将插件复制到插件目录: %s', dest)
            except Exception as e:
                logger.error('复制插件失败: %s', e)
                return False, f'复制插件失败: {e}'
        # Record as loaded
        add_loaded_plugin(name)
        # Attempt to apply immediately if app exists
        from PyQt6.QtWidgets import QApplication
        app = QApplication.instance()
        if app:
            load_plugins(app)           #看到这行的人，救我!我不要开学！
                                        #I DON'T WANT TO GO BACK TO SCHOOL!!!
        return True, '插件加载并记录成功'
    except Exception as e:
        logger.error('执行插件失败: %s', e)
        return False, str(e)

#实验室制取学校：
#S+Cl+O2+H==SCHOOL