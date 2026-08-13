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

import sys
import os

# 添加 src 目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_advanced_text_edit():
    """测试高级文本编辑器的实时更新功能"""
    from PyQt6.QtWidgets import QApplication
    from lib_1.advanced_text_edit import AdvancedTextEdit
    
    app = QApplication(sys.argv)
    
    # 创建文本编辑器
    editor = AdvancedTextEdit()
    editor.setWindowTitle("实时语法高亮测试")
    editor.resize(800, 600)
    
    # 设置 JSON 语法高亮
    editor.set_syntax_highlighting_for_format('json')
    
    # 显示编辑器
    editor.show()
    
    print("=" * 60)
    print("实时语法高亮测试")
    print("=" * 60)
    print("✓ 已启用定时器延迟更新 (300ms)")
    print("✓ 语法高亮会自动应用")
    print("\n请在编辑器中输入以下 JSON 内容测试:")
    print('''{
    "name": "test",
    "value": 123,
    "active": true,
    "description": "这是一个测试"
}''')
    print("\n观察：")
    print("  - 关键字 (true/false/null) 应该高亮为棕色")
    print("  - 字符串应该高亮为绿色")
    print("  - 数字应该高亮为蓝色")
    print("  - 键名应该高亮为紫色")
    print("\n按 Ctrl+C 退出测试\n")
    
    try:
        sys.exit(app.exec())
    except KeyboardInterrupt:
        print("\n测试结束")

def test_preview_window():
    """测试预览窗口的分屏实时预览功能"""
    from PyQt6.QtWidgets import QApplication
    from lib_1.preview_window import PreviewWindow
    
    app = QApplication(sys.argv)
    
    # 创建预览窗口（自动更新模式）
    preview = PreviewWindow(
        content="# 测试 Markdown\n\n这是一个**实时预览**测试。\n\n- 项目 1\n- 项目 2\n- 项目 3",
        file_type='markdown',
        auto_update=True
    )
    
    preview.show()
    
    print("=" * 60)
    print("分屏实时预览测试")
    print("=" * 60)
    print("✓ 左侧可以编辑 Markdown 内容")
    print("✓ 右侧实时显示渲染结果")
    print("✓ 自动更新延迟：300ms")
    print("\n请在左侧编辑 Markdown 内容，观察右侧实时更新\n")
    print("支持的 Markdown 语法:")
    print("  - 标题 (# H1, ## H2, ...)")
    print("  - 粗体 (**text**)")
    print("  - 列表 (- item)")
    print("  - 代码块 (```code```)")
    print("  - 链接 ([text](url))")
    print("\n按 Ctrl+C 退出测试\n")
    
    try:
        sys.exit(app.exec())
    except KeyboardInterrupt:
        print("\n测试结束")

if __name__ == '__main__':
    print("选择测试模式:")
    print("1. 测试实时语法高亮")
    print("2. 测试分屏实时预览")
    print("3. 两者都测试")
    
    choice = input("\n请输入选项 (1/2/3): ").strip()
    
    if choice == '1':
        test_advanced_text_edit()
    elif choice == '2':
        test_preview_window()
    elif choice == '3':
        print("\n先启动语法高亮测试...")
        test_advanced_text_edit()
        # test_preview_window()  # 如果需要，可以取消注释
    else:
        print("无效的选择")
