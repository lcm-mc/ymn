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

from PyQt6.QtWidgets import QTextEdit, QMessageBox, QFileDialog
from PyQt6.QtCore import pyqtSignal, QTimer
from PyQt6.QtGui import QTextCursor
import os
import sys
import importlib.util

# 动态导入模块以解决导入问题
def import_module_from_path(module_name, file_path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

# 获取当前文件所在目录
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sibling_dir = os.path.join(parent_dir, 'Lib_2')

# 构建模块路径
syntax_highlighter_path = os.path.join(current_dir, 'syntax_highlighter.py')
syntax_checker_path = os.path.join(sibling_dir, 'syntax_checker.py')

# 导入所需模块
syntax_highlighter_module = import_module_from_path('syntax_highlighter', syntax_highlighter_path)
SyntaxHighlighter = syntax_highlighter_module.SyntaxHighlighter
get_syntax_highlighter_for_file = syntax_highlighter_module.get_syntax_highlighter_for_file

syntax_checker_module = import_module_from_path('syntax_checker', syntax_checker_path)
SyntaxChecker = syntax_checker_module.SyntaxChecker


class AdvancedTextEdit(QTextEdit):
    """
    增强型文本编辑器，支持语法高亮和语法检查
    """
    # 定义信号，用于通知语法检查结果
    syntax_check_result = pyqtSignal(bool, list)  # (is_valid, messages)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_file_path = ''
        self.current_file_format = 'text'
        self.highlighter = None
        
        # 启用语法检查定时器
        self.syntax_check_timer = QTimer(self)
        self.syntax_check_timer.setSingleShot(True)  # 单次触发
        self.syntax_check_timer.timeout.connect(self._delayed_syntax_check)
        
        # 监听文本变化，实现实时更新
        self.textChanged.connect(self._on_text_changed)
        
        # 配置定时器延迟（毫秒）
        self.update_delay = 300  # 300ms 延迟后更新
    
    def _on_text_changed(self):
        """
        当文本发生变化时，触发定时器以更新语法高亮和检查
        """
        # 每次文本变化时重启定时器
        if self.syntax_check_timer.isActive():
            self.syntax_check_timer.stop()
        self.syntax_check_timer.start(self.update_delay)
    
    def _delayed_syntax_check(self):
        """
        延迟执行的语法检查（在文本停止变化后执行）
        """
        # 更新语法高亮（QSyntaxHighlighter 会自动处理）
        # 如果需要手动刷新，可以调用:
        if self.highlighter:
            self.highlighter.rehighlight()
    
    def load_file_with_highlighting(self, file_path):
        """
        加载文件并根据扩展名设置语法高亮
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
                self.setPlainText(content)
                
            self.current_file_path = file_path
            self.set_syntax_highlighting_for_file(file_path)
            
            return True
        except Exception as e:
            QMessageBox.critical(None, '错误', f'无法打开文件: {str(e)}')
            return False
    
    def save_file(self, file_path=None):
        """
        保存文件，如果提供了路径则使用该路径，否则使用当前文件路径
        """
        save_path = file_path or self.current_file_path
        
        if not save_path:
            return False
            
        try:
            with open(save_path, 'w', encoding='utf-8') as file:
                file.write(self.toPlainText())
            return True
        except Exception as e:
            QMessageBox.critical(None, '错误', f'无法保存文件: {str(e)}')
            return False
    
    def set_syntax_highlighting_for_file(self, file_path):
        """
        根据文件路径设置相应的语法高亮
        """
        # 如果已有高亮器，先断开连接
        if self.highlighter:
            self.highlighter = None
        
        # 获取文件扩展名
        _, ext = os.path.splitext(file_path)
        file_ext = ext.lstrip('.').lower()
        
        # 更新当前文件格式
        self.current_file_format = file_ext
        
        # 创建新的语法高亮器
        self.highlighter = get_syntax_highlighter_for_file(self.document(), file_path)
        
        # 立即重新高亮
        if self.highlighter:
            self.highlighter.rehighlight()
    
    def set_syntax_highlighting_for_format(self, file_format):
        """
        直接根据文件格式设置语法高亮
        """
        # 如果已有高亮器，先断开连接
        if self.highlighter:
            self.highlighter = None
        
        # 更新当前文件格式
        self.current_file_format = file_format.lower()
        
        # 创建新的语法高亮器
        self.highlighter = SyntaxHighlighter(self.document(), self.current_file_format)
        
        # 立即重新高亮
        if self.highlighter:
            self.highlighter.rehighlight()
    
    def check_syntax(self):
        """
        检查当前文档的语法
        """
        content = self.toPlainText()
        checker = SyntaxChecker()
        is_valid, messages = checker.check_syntax_by_format(self.current_file_format, content)
        
        # 发射信号通知检查结果
        self.syntax_check_result.emit(is_valid, messages)
        
        return is_valid, messages
    
    def get_current_file_format(self):
        """
        获取当前文件格式
        """
        return self.current_file_format
    
    def get_file_path(self):
        """
        获取当前文件路径
        """
        return self.current_file_path