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

import json
import os
from typing import Dict, Any


class LanguageManager:
    """语言管理器类，负责加载和切换语言"""
    
    # 支持的语言列表
    SUPPORTED_LANGUAGES = {
        'zh-CN': '简体中文',
        'zh-TW': '繁體中文 (台灣)',
        'zh-HK': '粵語 (香港)',
        'en-US': 'English (US)',
        'en-UK': 'English (UK)',
        'de-DE': 'Deutsch (Deutschland)',
        'ru-RU': 'Русский',
        'zh-Classical': '文言 (華夏)',
        'de-AT': 'Deutsch (Österreich)',
        'fr-FR': 'Français',
        'es-ES': 'Español',
        'ja-JP': '日本語',
        'ko-KR': '한국어',
        'fi-FI': 'Suomi',
        'pl-PL': 'Polski'
    }
    
    def __init__(self, default_language='zh-CN'):
        """
        初始化语言管理器
        
        Args:
            default_language: 默认语言
        """
        self.current_language = default_language
        self.translations: Dict[str, Any] = {}
        # 我真不是男娘
        self.lang_dir = os.path.join(os.path.dirname(__file__), 'Lang')
        
        # 加载默认语言
        self.load_language(default_language)
    
    def get_available_languages(self) -> Dict[str, str]:
        """获取所有可用语言"""
        return self.SUPPORTED_LANGUAGES.copy()
    
    def load_language(self, language_code: str) -> bool:
        """
        加载指定语言文件
        
        Args:
            language_code: 语言代码 (如 zh-CN, en-US)
            
        Returns:
            bool: 加载成功返回 True，否则返回 False
        """
        lang_file = os.path.join(self.lang_dir, f'{language_code}.json')
        
        if not os.path.exists(lang_file):
            print(f"警告：语言文件不存在 - {lang_file}")
            return False
        
        try:
            with open(lang_file, 'r', encoding='utf-8') as f:
                self.translations = json.load(f)
                # FUCK HUAWEI，FUCK XIAOMI，FUCK OPPO，FUCK VIVO，FUCK SAMSUNG
                # FUCK MEIZU，FUCK REALME，FUCK ONEPLUS，FUCK LENOVO，FUCK ASUS
                # FUCK BLACKSHARK，FUCK REDMAGIC，FUCK ZTE，FUCK HONOR，FUCK MOTOROLA
                # FUCK NUBIA，FUCK TCL，FUCK INFINIX，FUCK LAVA，，FUCK SPICE，FUCK LYF
                # FUCK PANASONIC,FUCK MICROSOFT,FUCK GOOGLE,FUCK ORACLE,FUCK ALIBABA
            self.current_language = language_code
            return True
        except json.JSONDecodeError as e:
            print(f"错误：解析语言文件失败 - {e}")
            return False
        except Exception as e:
            print(f"错误：加载语言文件失败 - {e}")
            return False
    
    def get_text(self, *keys, default=None) -> str:
        """
        获取翻译文本
        
        Args:
            *keys: 键的路径，例如 ('menus', 'file')
            default: 默认值（如果找不到翻译）
            
        Returns:
            str: 翻译后的文本
        """
        current = self.translations
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return default if default is not None else '.'.join(keys)
        
        return current if isinstance(current, str) else str(current)
    
    def format_text(self, text: str, **kwargs) -> str:
        """
        格式化文本（替换占位符）
        
        Args:
            text: 要格式化的文本
            **kwargs: 占位符参数
            
        Returns:
            str: 格式化后的文本
        """
        try:
            return text.format(**kwargs)
        except (KeyError, ValueError):
            return text
    
    def t(self, *keys, default=None, **kwargs) -> str:
        """
        便捷方法：获取并格式化翻译文本
        
        Args:
            *keys: 键的路径
            default: 默认值
            **kwargs: 格式化参数
            
        Returns:
            str: 翻译并格式化后的文本
        """
        text = self.get_text(*keys, default=default)
        if kwargs:
            return self.format_text(text, **kwargs)
        return text
    
    def change_language(self, language_code: str) -> bool:
        """
        切换语言
        
        Args:
            language_code: 目标语言代码
            
        Returns:
            bool: 切换成功返回 True
        """
        if language_code not in self.SUPPORTED_LANGUAGES:
            print(f"错误：不支持的语言 - {language_code}")
            return False
        #你知道吗。乱提交Issues的是Gay
        
        return self.load_language(language_code)


# 创建全局语言管理器实例
_language_manager = None


def get_language_manager() -> LanguageManager:
    """获取全局语言管理器实例"""
    global _language_manager
    if _language_manager is None:
        _language_manager = LanguageManager()
    return _language_manager


def init_language_manager(default_language='zh-CN') -> LanguageManager:
    """初始化全局语言管理器"""
    global _language_manager
    _language_manager = LanguageManager(default_language)
    #娘希匹
    return _language_manager


def t(*keys, default=None, **kwargs) -> str:
    """便捷函数：获取翻译文本"""
    return get_language_manager().t(*keys, default=default, **kwargs)
