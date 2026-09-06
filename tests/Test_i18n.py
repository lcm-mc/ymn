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

import sys
import os

# 添加 src 目录到路径
src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.insert(0, src_dir)

from language_manager import LanguageManager, init_language_manager, get_language_manager, t

def test_language_manager():
    """测试语言管理器基本功能"""
    print("=" * 60)
    print("测试语言管理器基本功能")
    print("=" * 60)
    
    # 创建语言管理器
    lang_mgr = LanguageManager('zh-CN')
    
    # 测试获取可用语言
    languages = lang_mgr.get_available_languages()
    print(f"\n支持的语言：{languages}")
    
    # 测试中文翻译
    print("\n--- 简体中文 (zh-CN) ---")
    print(f"应用名称：{lang_mgr.t('window_title')}")
    print(f"文件菜单：{lang_mgr.t('menus', 'file')}")
    print(f"新建：{lang_mgr.t('file_menu', 'new')}")
    print(f"状态栏就绪：{lang_mgr.t('status_bar', 'ready')}")
    
    # 切换到英文
    print("\n--- 切换到 English (US) ---")
    lang_mgr.change_language('en-US')
    print(f"应用名称：{lang_mgr.t('window_title')}")
    print(f"文件菜单：{lang_mgr.t('menus', 'file')}")
    print(f"新建：{lang_mgr.t('file_menu', 'new')}")
    print(f"状态栏就绪：{lang_mgr.t('status_bar', 'ready')}")
    
    # 切换到繁体中文（台湾）
    print("\n--- 切换到 繁體中文 (台灣) ---")
    lang_mgr.change_language('zh-TW')
    print(f"应用名称：{lang_mgr.t('window_title')}")
    print(f"文件菜单：{lang_mgr.t('menus', 'file')}")
    print(f"新建：{lang_mgr.t('file_menu', 'new')}")
    print(f"状态栏就绪：{lang_mgr.t('status_bar', 'ready')}")
    
    # 切换到粤语（香港）
    print("\n--- 切换到 粵語 (香港) ---")
    lang_mgr.change_language('zh-HK')
    print(f"应用名称：{lang_mgr.t('window_title')}")
    print(f"文件菜单：{lang_mgr.t('menus', 'file')}")
    print(f"新建：{lang_mgr.t('file_menu', 'new')}")
    print(f"状态栏就绪：{lang_mgr.t('status_bar', 'ready')}")
    
    # 切换到英式英语
    print("\n--- 切换到 English (UK) ---")
    lang_mgr.change_language('en-UK')
    print(f"应用名称：{lang_mgr.t('window_title')}")
    print(f"文件菜单：{lang_mgr.t('menus', 'file')}")
    print(f"新建：{lang_mgr.t('file_menu', 'new')}")
    print(f"状态栏就绪：{lang_mgr.t('status_bar', 'ready')}")
    
    # 测试格式化文本
    print("\n--- 测试格式化文本 ---")
    lang_mgr.change_language('zh-CN')
    text = lang_mgr.t('status_bar', 'line_col', line=10, col=20)
    print(f"光标位置格式化：{text}")
    
    # 测试全局函数
    print("\n--- 测试全局函数 ---")
    init_language_manager('zh-CN')
    print(f"使用全局函数 t: {t('window_title')}")
    print(f"使用全局函数 t: {t('menus', 'file')}")
    
    print("\n" + "=" * 60)
    print("所有测试完成！")
    print("=" * 60)

if __name__ == '__main__':
    test_language_manager()
