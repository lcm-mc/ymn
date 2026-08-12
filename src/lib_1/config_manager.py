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

import json
import os
from typing import Dict, Any


class ConfigManager:
    """
    配置管理器类
    """
    def __init__(self, config_file_path: str = "config.json"):
        self.config_file_path = config_file_path
        self.default_config = {
            "theme": "default",
            "font_family": "Microsoft YaHei",
            "font_size": 10,
            "window_width": 800,
            "window_height": 600,
            "recent_files": [],
            "syntax_highlighting_enabled": True,
            "syntax_checking_enabled": True,
            "auto_save_enabled": False,
            "auto_save_interval": 300,  # 5分钟
            "backup_enabled": True,
            "loaded_plugins": [],
            "supported_formats": [
                "json", "yaml", "yml", "xml", "html", "css", "qss", 
                "md", "markdown", "ini", "log", "dat", "txt", "py"
            ]
        }
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """
        加载配置文件，如果不存在则创建默认配置
        """
        if os.path.exists(self.config_file_path):
            try:
                with open(self.config_file_path, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    # 合并默认配置，确保新添加的配置项存在
                    for key, value in self.default_config.items():
                        if key not in loaded_config:
                            loaded_config[key] = value
                    return loaded_config
            except (json.JSONDecodeError, IOError):
                # 如果配置文件损坏，返回默认配置
                return self.default_config.copy()
        else:
            # 创建默认配置文件
            self.save_config(self.default_config)
            return self.default_config.copy()
    
    def save_config(self, config: Dict[str, Any] = None) -> bool:
        """
        保存配置到文件
        """
        config_to_save = config if config is not None else self.config
        try:
            with open(self.config_file_path, 'w', encoding='utf-8') as f:
                json.dump(config_to_save, f, indent=4, ensure_ascii=False)
            return True
        except IOError as e:
            print(f"无法保存配置文件: {e}")
            return False
    
    def get(self, key: str, default=None):
        """
        获取配置值
        """
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any) -> bool:
        """
        设置配置值
        """
        self.config[key] = value
        return self.save_config()
    
    def update_recent_files(self, file_path: str):
        """
        更新最近打开的文件列表
        """
        recent_files = self.config.get("recent_files", [])
        # 移除已存在的路径（避免重复）
        if file_path in recent_files:
            recent_files.remove(file_path)
        # 添加到列表开头
        recent_files.insert(0, file_path)
        # 限制列表长度为10
        recent_files = recent_files[:10]
        self.config["recent_files"] = recent_files
        self.save_config()
    
    def get_recent_files(self):
        """
        获取最近打开的文件列表
        """
        return self.config.get("recent_files", [])


# 创建全局配置实例
config_manager = ConfigManager()