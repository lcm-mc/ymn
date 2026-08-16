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

import json
import os
import logging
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
                    logging.debug("配置文件已加载: %s (%d 项)", self.config_file_path, len(loaded_config))
                    return loaded_config
            except (json.JSONDecodeError, IOError) as e:
                # 如果配置文件损坏，返回默认配置
                logging.warning("配置文件损坏，使用默认配置: %s", e)
                return self.default_config.copy()
        else:
            # 创建默认配置文件
            self.save_config(self.default_config)
            logging.debug("配置文件不存在，已创建默认配置: %s", self.config_file_path)
            return self.default_config.copy()
    
    def save_config(self, config: Dict[str, Any] = None) -> bool:
        """
        保存配置到文件
        """
        config_to_save = config if config is not None else self.config
        try:
            with open(self.config_file_path, 'w', encoding='utf-8') as f:
                json.dump(config_to_save, f, indent=4, ensure_ascii=False)
            logging.debug("配置已保存: %s", self.config_file_path)
            return True
        except IOError as e:
            print(f"无法保存配置文件: {e}")
            logging.error("保存配置失败: %s", e)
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
        logging.debug("配置更新: %s = %r", key, value)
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
        # 但是为什么要限制(ο´･д･)??
        # 算了，反正别人是这么写的awa
        recent_files = recent_files[:10]
        self.config["recent_files"] = recent_files
        self.save_config()
        logging.debug("最近打开的文件列表已更新（共 %d 项）", len(recent_files))
    
    def get_recent_files(self):
        """
        获取最近打开的文件列表
        """
        return self.config.get("recent_files", [])


# 创建全局配置实例
config_manager = ConfigManager()