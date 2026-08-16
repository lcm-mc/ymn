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

import os
import subprocess
import sys
from typing import Dict, Any, Callable
from PyQt6.QtWidgets import QMessageBox
import importlib.util
from language_manager import get_language_manager
# 听说女装写代码Bug少，是真的吗
# 动态导入模块以解决导入问题
def import_module_from_path(module_name, file_path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def _ui_t(*keys, default=None, **kwargs):
    """便捷获取当前语言的 UI 文案翻译（找不到时回退到 default）"""
    try:
        return get_language_manager().t(*keys, default=default, **kwargs)
    except Exception:
        return default or '.'.join(keys)

class PluginManager:
    """
    插件管理器类
    支持用户使用JavaScript编写插件，但默认只提供OS、MySQL、PyQt6、Numpy、OpenCV、Pillow、Math、Numpy的库支持
    其他库需要用户自行编写适配脚本
    """
    
    def __init__(self, plugin_directory: str = "plugins"):
        self.plugin_directory = plugin_directory
        self.plugins: Dict[str, Any] = {}
        self.plugin_functions: Dict[str, Callable] = {}
        
        # 确保插件目录存在
        os.makedirs(plugin_directory, exist_ok=True)
        
    def register_plugin(self, name: str, func: Callable):
        """
        注册插件函数
        """
        self.plugin_functions[name] = func
        
    def execute_js_plugin(self, js_script_path: str):
        """
        执行JavaScript插件
        """
        try:
            # 检查Node.js是否安装
            result = subprocess.run(['node', '--version'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode != 0:
                raise Exception(_ui_t('messages', 'plugin_node_missing', default='Node.js未安装或不可用'))
            
            # 执行JavaScript脚本
            result = subprocess.run(['node', js_script_path], 
                                  capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                return True, result.stdout
            else:
                return False, result.stderr
        except FileNotFoundError:
            return False, _ui_t('messages', 'plugin_node_not_found', default='Node.js未找到，请确保已安装Node.js并添加到PATH环境变量')
        except subprocess.TimeoutExpired:
            return False, _ui_t('messages', 'plugin_js_timeout', default='JavaScript插件执行超时')
        except Exception as e:
            return False, str(e)
    
    def execute_bat_plugin(self, bat_script_path: str):
        """
        执行批处理插件
        """
        try:
            result = subprocess.run([bat_script_path], 
                                  capture_output=True, text=True, shell=True, timeout=30)
            
            if result.returncode == 0:
                return True, result.stdout
            #谁来陪我玩钢四，Steam好友码1845362680
            else:
                return False, result.stderr
        except Exception as e:
            return False, str(e)
    
    def execute_vbs_plugin(self, vbs_script_path: str):
        """
        执行VBScript插件
        """
        try:
            result = subprocess.run(['cscript', '/nologo', vbs_script_path], 
                                  capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                return True, result.stdout
            else:
                return False, result.stderr
        except FileNotFoundError:
            return False, _ui_t('messages', 'plugin_cscript_not_found', default='cscript未找到')
        except Exception as e:
            return False, str(e)
    
    def execute_plugin(self, plugin_path: str):
        """
        根据文件扩展名执行相应类型的插件
        """
        _, ext = os.path.splitext(plugin_path)
        ext = ext.lower()
        
        if ext == '.js':
            return self.execute_js_plugin(plugin_path)
        elif ext == '.bat':
            return self.execute_bat_plugin(plugin_path)
        elif ext == '.vbs':
            return self.execute_vbs_plugin(plugin_path)
        else:
            return False, _ui_t('messages', 'plugin_unsupported_type', ext=ext, default=f"不支持的插件类型: {ext}")
    
    def get_available_plugins(self):
        """
        获取可用的插件列表
        """
        plugins = []
        for filename in os.listdir(self.plugin_directory):
            if filename.endswith(('.js', '.bat', '.vbs')):
                plugins.append(filename)
        return plugins
    
    def load_and_register_plugins(self):
        """
        加载并注册所有插件
        """
        for filename in os.listdir(self.plugin_directory):
            if filename.endswith(('.js', '.bat', '.vbs')):
                plugin_path = os.path.join(self.plugin_directory, filename)
                self.register_plugin(filename, lambda p=plugin_path: self.execute_plugin(p))


# 创建全局插件管理器实例
plugin_manager = PluginManager()