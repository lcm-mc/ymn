"""
测试多语言 UI 功能
"""
import sys
import os

# 添加 src 目录到路径
src_dir = os.path.join(os.path.dirname(__file__), 'src')
sys.path.insert(0, src_dir)

from language_manager import init_language_manager, get_language_manager

def test_ui_translations():
    """测试 UI 翻译"""
    print("=" * 60)
    print("测试 UI 翻译")
    print("=" * 60)
    
    # 测试简体中文
    print("\n--- 简体中文 (zh-CN) ---")
    init_language_manager('zh-CN')
    lang_mgr = get_language_manager()
    print(f"文件菜单：{lang_mgr.t('menus', 'file')}")
    print(f"新建：{lang_mgr.t('file_menu', 'new')}")
    print(f"工具栏 - 新建：{lang_mgr.t('toolbar', 'new')}")
    print(f"状态栏就绪：{lang_mgr.t('status_bar', 'ready')}")
    
    # 测试英文
    print("\n--- English (US) ---")
    lang_mgr.change_language('en-US')
    print(f"File Menu: {lang_mgr.t('menus', 'file')}")
    print(f"New: {lang_mgr.t('file_menu', 'new')}")
    print(f"Toolbar - New: {lang_mgr.t('toolbar', 'new')}")
    print(f"Status Bar Ready: {lang_mgr.t('status_bar', 'ready')}")
    
    # 测试繁体中文（台湾）
    print("\n--- 繁體中文 (台灣) ---")
    lang_mgr.change_language('zh-TW')
    print(f"檔案菜單：{lang_mgr.t('menus', 'file')}")
    print(f"新增：{lang_mgr.t('file_menu', 'new')}")
    print(f"工具列 - 新增：{lang_mgr.t('toolbar', 'new')}")
    print(f"狀態列就緒：{lang_mgr.t('status_bar', 'ready')}")
    
    # 测试粤语（香港）
    print("\n--- 粵語 (香港) ---")
    lang_mgr.change_language('zh-HK')
    print(f"檔案菜單：{lang_mgr.t('menus', 'file')}")
    print(f"新增：{lang_mgr.t('file_menu', 'new')}")
    print(f"工具列 - 新增：{lang_mgr.t('toolbar', 'new')}")
    print(f"狀態列就緒：{lang_mgr.t('status_bar', 'ready')}")
    
    # 测试英式英语
    print("\n--- English (UK) ---")
    lang_mgr.change_language('en-UK')
    print(f"File Menu: {lang_mgr.t('menus', 'file')}")
    print(f"New: {lang_mgr.t('file_menu', 'new')}")
    print(f"Toolbar - New: {lang_mgr.t('toolbar', 'new')}")
    print(f"Status Bar Ready: {lang_mgr.t('status_bar', 'ready')}")
    
    print("\n" + "=" * 60)
    print("所有 UI 翻译测试完成！")
    print("=" * 60)

if __name__ == '__main__':
    test_ui_translations()
