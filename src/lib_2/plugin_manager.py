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
import subprocess
import sys
from typing import Dict, Any, Callable
from PyQt6.QtWidgets import QMessageBox
import importlib.util
# 听说女装写代码Bug少，是真的吗
# 动态导入模块以解决导入问题
def import_module_from_path(module_name, file_path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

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
                raise Exception("Node.js未安装或不可用")
                
            # 执行JavaScript脚本
            result = subprocess.run(['node', js_script_path], 
                                  capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                return True, result.stdout
            else:
                return False, result.stderr
        except FileNotFoundError:
            return False, "Node.js未找到，请确保已安装Node.js并添加到PATH环境变量"
        except subprocess.TimeoutExpired:
            return False, "JavaScript插件执行超时"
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
            return False, "cscript未找到"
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
            return False, f"不支持的插件类型: {ext}"
    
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