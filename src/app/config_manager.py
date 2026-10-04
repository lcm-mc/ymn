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

import json
import os
import sys
import copy
import logging
import tempfile
import threading
from typing import Dict, Any


class ConfigManager:
    """
    配置管理器类
    """
    def __init__(self, config_file_path: str = "config.json"):
        self.config_file_path = config_file_path
        self._lock = threading.RLock()
        self.default_config = {
            "language": "zh-CN",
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
            # LanguageTool(LT) 自然语言检查（可选，第三方）
            "lt_enabled_format_langs": [],     # 启用的自然语言格式名列表（如 ["zh-cn","en-us"]）
            "lt_auto_check": True,             # 输入停顿时是否自动对非代码文本做 LT 检查
            "lt_pack_dir": "",                 # LanguageTool 解包目录；默认推断 源码树/pack
            "loaded_plugins": [],
            "supported_formats": [
                "json", "yaml", "yml", "xml", "html", "css", "qss",
                "md", "markdown", "ini", "log", "dat", "txt", "py",
                "js", "javascript", "mjs", "vbs", "vbscript", "bat", "cmd",
                "zh-cn", "zh", "cn", "en-us", "en", "en-uk", "en-gb",
                "de-de", "de", "es-es", "es", "pl-pl", "pl", "fi-fi", "fi"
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
                # 深拷贝：浅拷贝会让 loaded_config 与 default_config 共享
                # recent_files / supported_formats 等可变列表，后续修改会污染默认值。
                return copy.deepcopy(self.default_config)
        else:
            # 创建默认配置文件
            self.save_config(self.default_config)
            logging.debug("配置文件不存在，已创建默认配置: %s", self.config_file_path)
            return copy.deepcopy(self.default_config)
    
    def save_config(self, config: Dict[str, Any] = None) -> bool:
        """
        保存配置到文件。加锁并采用“写临时文件再替换”的原子写入，
        避免多线程（例如后台插件加载线程与主线程）并发写同一 JSON 导致文件损坏。
        """
        with self._lock:
            config_to_save = config if config is not None else self.config
            try:
                directory = os.path.dirname(os.path.abspath(self.config_file_path)) or '.'
                fd, tmp_path = tempfile.mkstemp(dir=directory, suffix='.tmp')
                try:
                    with os.fdopen(fd, 'w', encoding='utf-8') as f:
                        json.dump(config_to_save, f, indent=4, ensure_ascii=False)
                    os.replace(tmp_path, self.config_file_path)
                except BaseException:
                    try:
                        os.remove(tmp_path)
                    except OSError:
                        pass
                    raise
                logging.debug("配置已保存: %s", self.config_file_path)
                return True
            # 捕获 OSError（含 IOError）与 TypeError（不可序列化值），避免后台线程崩溃
            except (OSError, TypeError) as e:
                logging.error("保存配置失败: %s", e)
                return False

    def get(self, key: str, default=None):
        """
        获取配置值
        """
        with self._lock:
            value = self.config.get(key, default)
            # 可变对象返回深拷贝，避免调用方就地修改污染内部状态
            if isinstance(value, (dict, list, set)):
                return copy.deepcopy(value)
            return value
    
    def set(self, key: str, value: Any) -> bool:
        """
        设置配置值
        """
        with self._lock:
            self.config[key] = value
            logging.debug("配置更新: %s = %r", key, value)
            return self.save_config()
    
    def update_recent_files(self, file_path: str):
        """
        更新最近打开的文件列表
        """
        with self._lock:
            # 复制一份再改：get("recent_files") 返回的是 config 内部的同一个 list，
            # 原实现直接 remove/insert 会就地改动它（即便后续 save_config 失败，
            # 内存中的配置也已被改动，且调用方拿到的列表会被意外修改）。
            recent_files = list(self.config.get("recent_files", []) or [])
            # 移除已存在的路径（避免重复）
            if file_path in recent_files:
                recent_files.remove(file_path)
            # 添加到列表开头
            recent_files.insert(0, file_path)
            # 限制列表长度为10
            recent_files = recent_files[:10]
            self.config["recent_files"] = recent_files
            self.save_config()
            logging.debug("最近打开的文件列表已更新（共 %d 项）", len(recent_files))
    
    def get_recent_files(self):
        """
        获取最近打开的文件列表
        """
        with self._lock:
            # 返回副本，避免调用方就地修改（如 remove 不存在的文件）影响内部状态
            return list(self.config.get("recent_files", []) or [])          #嘻嘻
                                                                            #不嘻嘻


def _default_config_path() -> str:
    """返回默认配置文件的绝对路径，不依赖进程 CWD。"""
    override = os.environ.get("YUNMO_CONFIG_PATH")
    if override:
        return os.path.abspath(override)
    try:
        # 源码树布局：src/config.json（本文件位于 src/app/）。
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        # 打包后 __file__ 位于应用内部目录，回退到可执行文件所在目录，
        # 避免把配置写进打包临时目录。
        if getattr(sys, 'frozen', False):
            base = os.path.dirname(sys.executable)
    except Exception:
        base = os.getcwd()
    return os.path.join(base, 'config.json')


# 创建全局配置实例（默认路径基于源码位置，避免不同 CWD 下配置散落多处）
config_manager = ConfigManager(_default_config_path())