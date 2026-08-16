"""
Copyright (C) LCM_MC(https://github.com/lcm-mc/ https://gitee.com/liu-chimo/) 2022-2026
Copyright (C) Konrad Müller(https://gitee.com/konard_muller) 2025-2026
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


import os
import logging
from typing import List
from .config_manager import config_manager
from .logger import get_logger
from language_manager import get_language_manager

logger = get_logger()

# 插件系统现在只支持 Node.js (.js/.mjs) 与样式包 (.qss)。
# 已取消对批处理 (.bat) 与 VBScript (.vbs) 的支持。
SUPPORTED_PLUGIN_EXTS = ('.js', '.mjs', '.qss')
NODE_PLUGIN_EXTS = ('.js', '.mjs')

def _ui_t(*keys, default=None, **kwargs):
    """便捷获取当前语言的 UI 文案翻译（找不到时回退到 default）"""
    try:
        return get_language_manager().t(*keys, default=default, **kwargs)
    except Exception:
        return default or '.'.join(keys)

PLUGINS_DIR = os.path.join(os.path.dirname(__file__), '..', 'plugins')
if not os.path.exists(PLUGINS_DIR):
    try:
        os.makedirs(PLUGINS_DIR, exist_ok=True)
    except Exception:
        pass


def get_available_plugins() -> List[str]:
    """返回 plugins/ 目录下受支持的插件文件名列表（.js/.mjs/.qss）"""
    try:
        plugins = [
            f for f in os.listdir(PLUGINS_DIR)
            if os.path.isfile(os.path.join(PLUGINS_DIR, f))
            and f.lower().endswith(SUPPORTED_PLUGIN_EXTS)
        ]
        logger.debug('可用插件数量: %d', len(plugins))
        return plugins
    except Exception as e:
        logger.error('读取插件目录失败: %s', e)
        return []


def is_node_plugin(path: str) -> bool:
    """判断是否为 Node.js 插件（.js/.mjs）。"""
    return path.lower().endswith(NODE_PLUGIN_EXTS) if path else False


def is_supported_plugin(path: str) -> bool:
    """判断文件扩展名是否为受支持的插件类型。"""
    return path.lower().endswith(SUPPORTED_PLUGIN_EXTS) if path else False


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
    """加载配置中记录的 .qss 插件（由 'loaded_plugins' 指定）。如果提供了 QApplication，则应用样式。
    返回已成功加载的插件文件名列表。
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
    """兼容 UI：执行插件。

    - 对于 .qss 样式插件：加载并记录为已加载。
    - 对于 .js/.mjs Node.js 插件：此函数返回 (None, ...)，由调用方经由
      NodePluginHost（Qt 主线程、QProcess）真正启动。
    - 对于不支持的扩展名（含已取消的 .bat/.vbs）：返回失败提示。

    返回 (success, message)：执行结果和消息。success 为 None 表示需 GUI 宿主处理。
    """
    try:
        if not os.path.exists(plugin_path):
            return False, _ui_t('messages', 'plugin_file_not_exist', default='插件文件不存在')
        name = os.path.basename(plugin_path)
        if is_node_plugin(plugin_path):
            # Node.js 插件：复制到插件目录后标记成功后，由 GUI 宿主启动
            dest = os.path.join(PLUGINS_DIR, name)
            if os.path.abspath(plugin_path) != os.path.abspath(dest):
                try:
                    import shutil
                    shutil.copy2(plugin_path, dest)
                    logger.info('已将插件复制到插件目录: %s', dest)
                except Exception as e:
                    logger.error('复制插件失败: %s', e)
                    return False, _ui_t('messages', 'plugin_copy_failed', error=str(e), default=f'复制插件失败: {e}')
            add_loaded_plugin(name)
            return None, os.path.abspath(dest)
        if not is_supported_plugin(plugin_path):
            ext = os.path.splitext(name)[1]
            logger.warning('不支持的插件类型: %s', ext)
            return False, _ui_t('messages', 'plugin_unsupported_type', ext=ext, default=f'不支持的插件类型：{ext}')
        # .qss 样式插件（原有逻辑）
        if not fname_is_qss(name):
            return False, _ui_t('messages', 'plugin_unsupported_type', ext=os.path.splitext(name)[1], default=f'不支持的插件类型：{os.path.splitext(name)[1]}')
        dest = os.path.join(PLUGINS_DIR, name)
        if os.path.abspath(plugin_path) != os.path.abspath(dest):
            try:
                import shutil
                shutil.copy2(plugin_path, dest)
                logger.info('已将插件复制到插件目录: %s', dest)
            except Exception as e:
                logger.error('复制插件失败: %s', e)
                return False, _ui_t('messages', 'plugin_copy_failed', error=str(e), default=f'复制插件失败: {e}')
        add_loaded_plugin(name)
        from PyQt6.QtWidgets import QApplication
        app = QApplication.instance()
        if app:
            load_plugins(app)
        return True, _ui_t('messages', 'plugin_loaded_recorded', default='插件加载并记录成功')
    except Exception as e:
        logger.error('执行插件失败: %s', e)
        return False, str(e)


def fname_is_qss(name: str) -> bool:
    """是否为 .qss 样式文件。"""
    return name.lower().endswith('.qss') if name else False

#实验室制取学校：
#S+Cl+O2+H==SCHOOL