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


class LanguageManager:
    """语言管理器类，负责加载和切换语言"""
    
    # 支持的语言列表
    SUPPORTED_LANGUAGES = {
        # 0.5
        'zh-CN': '简体中文', #简体中文
        # 15.0.0.2
        'zh-TW': '繁體中文 (台灣)', #繁体中文（台湾）
        'zh-HK': '粵語 (香港)', #粤语（香港）
        'zh-Classical': '文言 (華夏)', #文言（华夏）
        'en-Classical': 'Shakespearean English', #莎士比亚英语
        'en-US': 'English (US)', #英语（美国）
        'de-DE': 'Deutsch (Deutschland)', #德语（德国）
        'ru-RU': 'Русский', #俄语（俄罗斯）
        'de-AT': 'Deutsch (Österreich)', #德语（奥地利）
        'fr-FR': 'Français', #法语（法国）
        'es-ES': 'Español', #西班牙语（西班牙）
        'ja-JP': '日本語', #日语（日本）
        'ko-KR': '한국어', #韩语（韩国）
        'fi-FI': 'Suomi', #芬兰语（芬兰）
        'pl-PL': 'Polski', #波兰语（波兰）
        # 17.1
        'en-UK': 'English (UK)',  # 英语（英国）
        'la':'Lingua Latina', #拉丁语
        'bo':'བོད་སྐད།', #藏语
        'ar-SA':"العربية (السعودية)", #阿拉伯语（沙特阿拉伯）
        'eo':"Esperanto", #世界语
        'mnc': 'Manju gisun', #满语
        'mww': 'Hmoob Dawb', #苗语
        'za': 'Vahcuengh', #壮语
        'zu': 'isiZulu', #祖鲁语
        # ------
        'cs-CZ': 'čeština', #捷克语（捷克）
        'sv-SE': 'Svenska', #瑞典语（瑞典）
        'it-IT': 'Italiano', #意大利语（意大利）
        'pt-BR': 'Português (Brasil)', #葡萄牙语（巴西）
        'pt-PT': 'Português (Portugal)', #葡萄牙语（葡萄牙）
        # ------
        'nl-NL': 'Nederlands', #荷兰语（荷兰）
        'tr-TR': 'Türkçe',  # 土耳其语（土耳其）
        'vi-VN': 'Tiếng Việt',  # 越南语（越南）
        'hi-IN': 'हिन्दी',  # 印地语（印度）
        'bn-BD': 'বাংলা (বাংলাদেশ)',  # 孟加拉语（孟加拉国）
        'th-TH': 'ไทย',  # 泰语（泰国）
        'id-ID': 'Bahasa Indonesia',  # 印尼语（印度尼西亚）
        'ms-MY': 'Bahasa Melayu',  # 马来语（马来西亚）
        'he-IL': 'עברית',  # 希伯来语（以色列）
        'fa-IR': 'فارسی',  # 波斯语（伊朗）
        'ur-PK': 'اردو',  # 乌尔都语（巴基斯坦）
        'ta-IN': 'தமிழ்',  # 泰米尔语（印度）
        'te-IN': 'తెలుగు',  # 泰卢固语（印度）
        #------
        'lo-LA': 'ລາວ',  # 老挝语（老挝）
        'km-KH': 'ភាសាខ្មែរ',  # 高棉语（柬埔寨）
        'my-MM': 'မြန်မာဘာသာ',  # 缅甸语（缅甸）
        'si-LK': 'සිංහල',  # 僧伽罗语（斯里兰卡）
        'ne-NP': 'नेपाली',  # 尼泊尔语（尼泊尔）
        'pa-IN': 'ਪੰਜਾਬੀ',  # 旁遮普语（印度）
        #------
        'gu-IN': 'ગુજરાતી',  # 古吉拉特语（印度）
        'kn-IN': 'ಕನ್ನಡ',  # 卡纳达语（印度）
        'ml-IN': 'മലയാളം',  # 马拉雅拉姆语（印度）
        'or-IN': 'ଓଡ଼ିଆ',  # 奥里亚语（印度）
        'as-IN': 'অসমীয়া',  # 阿萨姆语（印度）
        'bh-IN': 'भोजपुरी',  # 博杰普尔语（印度）
        'sd-IN': 'سنڌي',  # 信德语（印度）
        # ------
        'uk-UA': 'Українська',  # 乌克兰语（乌克兰）
        'ro-RO': 'Română',  # 罗马尼亚语（罗马尼亚）
        'hu-HU': 'Magyar',  # 匈牙利语（匈牙利）
        'el-GR': 'Ελληνικά',  # 希腊语（希腊）
        'bg-BG': 'Български',  # 保加利亚语（保加利亚）
        'sr-RS': 'Српски',  # 塞尔维亚语（塞尔维亚）
        'hr-HR': 'Hrvatski',  # 克罗地亚语（克罗地亚）
        'sk-SK': 'Slovenčina',  # 斯洛伐克语（斯洛伐克）
        #-----
        'sl-SI': 'Slovenščina',  # 斯洛文尼亚语（斯洛文尼亚）
        'lt-LT': 'Lietuvių',  # 立陶宛语（立陶宛）
        'lv-LV': 'Latviešu',  # 拉脱维亚语（拉脱维亚）
        'et-EE': 'Eesti',  # 爱沙尼亚语（爱沙尼亚）
        'is-IS': 'Íslenska',  # 冰岛语（冰岛）
        'mt-MT': 'Malti',  # 马耳他语（马耳他）

        # TODO: 补齐这些预留语言:
        'ga-IE': 'Gaeilge',  # 爱尔兰语（爱尔兰）
        'cy-GB': 'Cymraeg',  # 威尔士语（英国）
        'gd-GB': 'Gàidhlig',  # 苏格兰盖尔语（英国）
        'kw-GB': 'Kernewek',  # 康沃尔语（英国）
        # snapshot8
        'br-FR': 'Brezhoneg',  # 布列塔尼语（法国）
        'oc-FR': 'Occitan',  # 奥克西坦语（法国）
        'co-FR': 'Corsican',  # 科西嘉语（法国）
        'gsw-CH': 'Schwyzerdütsch',  # 瑞士德语（瑞士）
        'als-CH': 'Alemannisch',  # 阿勒曼尼语（瑞士）
        'rm-CH': 'Rumantsch',  # 罗曼什语（瑞士）
        'fy-NL': 'Fries',  # 弗里斯兰语（荷兰）
        'lb-LU': 'Lëtzebuergesch',  # 卢森堡语（卢森堡）
        'fo-FO': 'Føroyskt',  # 法罗语（法罗群岛）
        # snapshot9
        'kl-GL': 'Kalaallisut',  # 格陵兰语（格陵兰）
        'se-SE': 'Sámegiella',  # 萨米语（瑞典）
        'sm-WS': 'Gagana Sāmoa',  # 萨摩亚语（萨摩亚）
        'to-TO': 'Faka Tonga',  # 汤加语（汤加）
        # snapshot10
        'mi-NZ': 'Te Reo Māori',  # 毛利语（新西兰）
        'tvl-TV': 'Faka-Tuvalu',  # 图瓦卢语（图瓦卢）
        'smn-FI': 'Anarâškielle',  # 伊纳里萨米语（芬兰）
        'sma-NO': 'Åarjelsaemien gïele',  # 南萨米语（挪威）
        'sme-NO': 'Davvisámegiella',  # 北萨米语（挪威）
        # snapshot11
        'sma-SE': 'Åarjelsaemien gïele',  # 南萨米语（瑞典）
        'sme-SE': 'Davvisámegiella',  # 北萨米语（瑞典）
        'smj-SE': 'Åarjelsaemien gïele',  # 南萨米语（瑞典）
        'haw-US': 'Ōlelo Hawaiʻi',  # 夏威夷语（美国）
        # snapshot12
        'chr-US': 'ᏣᎳᎩ',  # 切罗基语（美国）
        'iu-CA': 'ᐃᓄᒃᑎᑐᑦ',  # 伊努克提图特语（加拿大）
        'cr-CA': 'ᓀᐦᐃᔭᐍᐏᐣ',  # 克里语（加拿大）
        'oj-CA': 'ᐊᓂᔑᓈᐯᒧᐎᓐ',  # 奥吉布瓦语（加拿大）
        'gv-GB': 'Gaelg',  # 马恩语（英国）
        # snapshot13
        'sco-GB': 'Scots',  # 苏格兰语（英国）
        'pov-PT': 'Mirandês',  # 米兰达语（葡萄牙）
        'ast-ES': 'Asturianu',  # 阿斯图里亚斯语（西班牙）
        'gl-ES': 'Galego',  # 加利西亚语（西班牙）
        'ca-ES': 'Català',  # 加泰罗尼亚语（西班牙）
        'eu-ES': 'Euskara',  # 巴斯克语（西班牙）
    }
    
    def __init__(self, default_language:str='zh-CN'):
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
        
        参数：
            language_code: 语言代码 (如 zh-CN, en-US)
            
        返回：
            bool: 加载成功返回 True，否则返回 False
        """
        lang_file = os.path.join(self.lang_dir, f'{language_code}.json')
        
        if not os.path.exists(lang_file):
            print(f"警告：语言文件不存在 - {lang_file}")
            logging.warning("语言文件不存在: %s", lang_file)
            return False
        
        try:
            with open(lang_file, 'r', encoding='utf-8') as f:
                self.translations = json.load(f)
            self.current_language = language_code
            logging.info("已加载语言: %s", language_code)
            return True
        except json.JSONDecodeError as e:
            print(f"错误：解析语言文件失败 - {e}")
            logging.error("解析语言文件失败 %s: %s", lang_file, e)
            return False
        except Exception as e:
            print(f"错误：加载语言文件失败 - {e}")
            logging.error("加载语言文件失败 %s: %s", lang_file, e)
            return False
    
    def get_text(self, *keys, default=None) -> str:
        """
        获取翻译文本
        
        参数：
            *keys: 键的路径，例如 ('menus', 'file')
            default: 默认值（如果找不到翻译）
            
        返回：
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
        
        参数：
            text: 要格式化的文本
            **kwargs: 占位符参数
            
        返回：
            str: 格式化后的文本
        """
        try:
            return text.format(**kwargs)
        except (KeyError, ValueError):
            return text
    
    def t(self, *keys, default=None, **kwargs) -> str:
        """
        便捷方法：获取并格式化翻译文本
        
        参数：
            *keys: 键的路径
            default: 默认值
            **kwargs: 格式化参数
            
        返回：
            str: 翻译并格式化后的文本
        """
        text = self.get_text(*keys, default=default)
        if kwargs:
            return self.format_text(text, **kwargs)
        return text
    
    def change_language(self, language_code: str) -> bool:
        """
        切换语言
        
        参数：
            language_code: 目标语言代码
            
        返回：
            bool: 切换成功返回 True
        """
        if language_code not in self.SUPPORTED_LANGUAGES:
            print(f"错误：不支持的语言 - {language_code}")
            logging.warning("不支持的语言: %s", language_code)
            return False
        #你知道吗。乱提交Issues的是Gay
        
        logging.debug("语言切换: %s", language_code)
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
    logging.debug("初始化语言管理器: %s", default_language)
    #娘希匹
    return _language_manager


def t(*keys, default=None, **kwargs) -> str:
    """便捷函数：获取翻译文本"""
    return get_language_manager().t(*keys, default=default, **kwargs)
