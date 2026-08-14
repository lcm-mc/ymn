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


import re
from PyQt6.QtCore import QRegularExpression
from PyQt6.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor, QFont


class SyntaxHighlighter(QSyntaxHighlighter):
    """
    通用语法高亮器类，支持多种文件格式
    """
    def __init__(self, parent=None, file_format='text'):
        super().__init__(parent)
        self.file_format = file_format.lower()
        
        # 初始化格式化样式
        self.highlighting_rules = []
        self.multi_line_comment_format = QTextCharFormat()
        
        # 根据文件格式初始化对应的高亮规则
        if self.file_format == 'json':
            self.setup_json_highlighting()
        elif self.file_format == 'yaml':
            self.setup_yaml_highlighting()
        elif self.file_format == 'xml':
            self.setup_xml_highlighting()
        elif self.file_format == 'html':
            self.setup_html_highlighting()
        elif self.file_format == 'css':
            self.setup_css_highlighting()
        elif self.file_format == 'qss':
            self.setup_qss_highlighting()
        elif self.file_format == 'md' or self.file_format == 'markdown':
            self.setup_markdown_highlighting()
        elif self.file_format == 'ini':
            self.setup_ini_highlighting()
        elif self.file_format == 'log':
            self.setup_log_highlighting()
        elif self.file_format == 'dat':  # DAT文件可能包含各种数据格式，这里按文本处理
            self.setup_dat_highlighting()
        else:
            # 默认为普通文本
            pass
    
    def setup_json_highlighting(self):
        """设置JSON语法高亮规则"""
        # 关键字格式（对于JSON，主要是null, true, false）
        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor("#CC7832"))
        keyword_format.setFontWeight(QFont.Weight.Bold)
        keyword_patterns = [r'\b(true|false|null)\b']
        for pattern in keyword_patterns:
            self.highlighting_rules.append((QRegularExpression(pattern), keyword_format))
        
        # 字符串格式
        string_format = QTextCharFormat()
        string_format.setForeground(QColor("#6A8759"))
        string_pattern = r'"(?:[^"\\]|\\.)*"'
        self.highlighting_rules.append((QRegularExpression(string_pattern), string_format))
        
        # 数字格式
        number_format = QTextCharFormat()
        number_format.setForeground(QColor("#6897BB"))
        number_pattern = r'\b\d+\.?\d*\b'
        self.highlighting_rules.append((QRegularExpression(number_pattern), number_format))
        
        # 键名格式
        key_format = QTextCharFormat()
        key_format.setForeground(QColor("#9876AA"))
        key_pattern = r'"[^"]*"(?=\s*:)'  # 匹配冒号前的字符串键名
        self.highlighting_rules.append((QRegularExpression(key_pattern), key_format))
    
    def setup_yaml_highlighting(self):
        """设置YAML语法高亮规则"""
        # 注释格式
        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#808080"))
        comment_format.setFontItalic(True)
        comment_pattern = r'#.*$'
        self.highlighting_rules.append((QRegularExpression(comment_pattern), comment_format))
        
        # 键名格式
        key_format = QTextCharFormat()
        key_format.setForeground(QColor("#CC7832"))
        key_format.setFontWeight(QFont.Weight.Bold)
        key_pattern = r'^[ \t]*[a-zA-Z_][a-zA-Z0-9_-]*(?=:)'
        self.highlighting_rules.append((QRegularExpression(key_pattern), key_format))
        
        # 字符串格式
        string_format = QTextCharFormat()
        string_format.setForeground(QColor("#6A8759"))
        string_patterns = [r'"(?:[^"\\]|\\.)*"', r"'(?:[^'\\]|\\.)*'"]
        for pattern in string_patterns:
            self.highlighting_rules.append((QRegularExpression(pattern), string_format))
        
        # 数字格式
        number_format = QTextCharFormat()
        number_format.setForeground(QColor("#6897BB"))
        number_pattern = r'\b\d+\.?\d*\b'
        self.highlighting_rules.append((QRegularExpression(number_pattern), number_format))
        
        # 布尔值格式
        bool_format = QTextCharFormat()
        bool_format.setForeground(QColor("#CC7832"))
        bool_format.setFontWeight(QFont.Weight.Bold)
        bool_patterns = [r'\b(true|false|True|False|TRUE|FALSE)\b']
        for pattern in bool_patterns:
            self.highlighting_rules.append((QRegularExpression(pattern), bool_format))
    
    def setup_xml_highlighting(self):
        """设置XML语法高亮规则"""
        # 标签名称格式
        tag_format = QTextCharFormat()
        tag_format.setForeground(QColor("#E8BF6A"))
        tag_format.setFontWeight(QFont.Weight.Bold)
        tag_patterns = [
            r'<(/?)([a-zA-Z_][a-zA-Z0-9_-]*)',  # 开始/结束标签
            r'([a-zA-Z_][a-zA-Z0-9_-]*)='       # 属性名
        ]
        for pattern in tag_patterns:
            self.highlighting_rules.append((QRegularExpression(pattern), tag_format))
        
        # 属性值格式
        attr_value_format = QTextCharFormat()
        attr_value_format.setForeground(QColor("#6A8759"))
        attr_value_patterns = [r'"[^"]*"', r"'[^']*'"]
        for pattern in attr_value_patterns:
            self.highlighting_rules.append((QRegularExpression(pattern), attr_value_format))
            #你知道吗，作者在写这个代码的时候，已经连续熬夜了三天三夜，眼睛都快瞎了，手都快抽筋了，但是他还是坚持写完了这个语法高亮器，因为他相信，这个项目会有一天被很多人使用，他的努力不会白费。
            #上面是Github Copilot自动生成的,我只输入了“你知道吗，作者”然后按了下Tab
        
        # 注释格式
        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#808080"))
        comment_format.setFontItalic(True)
        comment_pattern = r'<!--.*?-->'
        self.highlighting_rules.append((QRegularExpression(comment_pattern), comment_format))
        
        # XML声明格式
        xml_decl_format = QTextCharFormat()
        xml_decl_format.setForeground(QColor("#CC7832"))
        xml_decl_pattern = r'<\?xml.*?\?>'
        self.highlighting_rules.append((QRegularExpression(xml_decl_pattern), xml_decl_format))
    
    def setup_html_highlighting(self):
        """设置HTML语法高亮规则"""
        # 标签格式
        tag_format = QTextCharFormat()
        tag_format.setForeground(QColor("#E8BF6A"))
        tag_format.setFontWeight(QFont.Weight.Bold)
        tag_patterns = [
            r'<(/?)([a-zA-Z][a-zA-Z0-9_-]*)',
            r'([a-zA-Z_][a-zA-Z0-9_-]*)='
        ]
        for pattern in tag_patterns:
            self.highlighting_rules.append((QRegularExpression(pattern), tag_format))
        
        # 属性值格式
        attr_value_format = QTextCharFormat()
        attr_value_format.setForeground(QColor("#6A8759"))
        attr_value_patterns = [r'"[^"]*"', r"'[^']*'"]
        for pattern in attr_value_patterns:
            self.highlighting_rules.append((QRegularExpression(pattern), attr_value_format))
        
        # 注释格式
        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#808080"))
        comment_format.setFontItalic(True)
        comment_pattern = r'<!--.*?-->'
        self.highlighting_rules.append((QRegularExpression(comment_pattern), comment_format))
        
        # JavaScript和CSS嵌入内容
        script_style_format = QTextCharFormat()
        script_style_format.setForeground(QColor("#A5C261"))
        # 高亮script和style标签内的内容
        self.multi_line_comment_format = script_style_format  # 临时借用变量
    
    def setup_css_highlighting(self):
        """设置CSS语法高亮规则"""
        # 选择器格式
        selector_format = QTextCharFormat()
        #我不想做重点中学与你有约
        #宁波考试院，你个**，娘希匹!
        selector_format.setForeground(QColor("#CC7832"))
        selector_pattern = r'[a-zA-Z_-][a-zA-Z0-9_-]*\s*(?={)'
        self.highlighting_rules.append((QRegularExpression(selector_pattern), selector_format))
        
        # 属性名格式
        property_format = QTextCharFormat()
        property_format.setForeground(QColor("#6A8759"))
        property_pattern = r'[a-zA-Z_-][a-zA-Z0-9_-]*(?=\s*:)'
        self.highlighting_rules.append((QRegularExpression(property_pattern), property_format))
        
        # 属性值格式
        value_format = QTextCharFormat()
        value_format.setForeground(QColor("#9876AA"))
        value_pattern = r':[ \t]*([^;}]*)[ \t]*(?=;|})'
        self.highlighting_rules.append((QRegularExpression(value_pattern), value_format))
        
        # 值单位格式
        unit_format = QTextCharFormat()
        unit_format.setForeground(QColor("#6897BB"))
        unit_pattern = r'\b\d+[a-z%]+\b'
        self.highlighting_rules.append((QRegularExpression(unit_pattern), unit_format))
        
        # 颜色值格式
        color_format = QTextCharFormat()
        color_format.setForeground(QColor("#6A8759"))
        color_pattern = r'#([A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})\b'
        self.highlighting_rules.append((QRegularExpression(color_pattern), color_format))
        
        # 注释格式
        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#808080"))
        comment_format.setFontItalic(True)
        comment_pattern = r'/\*.*?\*/'
        self.highlighting_rules.append((QRegularExpression(comment_pattern), comment_format))
    
    def setup_qss_highlighting(self):
        """设置QSS (Qt Style Sheets) 语法高亮规则"""
        # 与CSS类似，但有Qt特定属性
        self.setup_css_highlighting()
        
        # Qt特定的选择器格式
        qt_selector_format = QTextCharFormat()
        qt_selector_format.setForeground(QColor("#FFB366"))
        qt_selector_format.setFontWeight(QFont.Weight.Bold)
        qt_selector_patterns = [
            r'Q[A-Z][a-zA-Z0-9]*',  # Qt控件名，如QPushButton, QLabel
        ]
        for pattern in qt_selector_patterns:
            self.highlighting_rules.append((QRegularExpression(pattern), qt_selector_format))
    
    def setup_markdown_highlighting(self):
        """设置Markdown语法高亮规则"""
        # 标题格式
        header_format = QTextCharFormat()
        header_format.setForeground(QColor("#CC7832"))
        header_format.setFontWeight(QFont.Weight.Bold)
        header_pattern = r'^(#{1,6})\s+(.*)$'
        self.highlighting_rules.append((QRegularExpression(header_pattern), header_format))
        
        # 粗体格式
        bold_format = QTextCharFormat()
        bold_format.setFontWeight(QFont.Weight.Bold)
        bold_format.setForeground(QColor("#6A8759"))
        bold_pattern = r'\*\*(.*?)\*\*|__(.*?)__'
        self.highlighting_rules.append((QRegularExpression(bold_pattern), bold_format))
        
        # 斜体格式
        italic_format = QTextCharFormat()
        italic_format.setFontItalic(True)
        italic_format.setForeground(QColor("#9876AA"))
        italic_pattern = r'\*(.*?)\*|_(.*?)_'
        self.highlighting_rules.append((QRegularExpression(italic_pattern), italic_format))
        
        # 代码块格式
        code_format = QTextCharFormat()
        code_format.setForeground(QColor("#6897BB"))
        code_block_pattern = r'```.*?```'
        self.highlighting_rules.append((QRegularExpression(code_block_pattern), code_format))
        
        # 行内代码格式
        inline_code_format = QTextCharFormat()
        inline_code_format.setForeground(QColor("#6897BB"))
        inline_code_pattern = r'`(.*?)`'
        self.highlighting_rules.append((QRegularExpression(inline_code_pattern), inline_code_format))
        
        # 链接格式
        link_format = QTextCharFormat()
        link_format.setForeground(QColor("#2874A6"))
        link_format.setFontUnderline(True)
        link_pattern = r'\[(.*?)\]\((.*?)\)'
        self.highlighting_rules.append((QRegularExpression(link_pattern), link_format))
        
        # 引用格式
        quote_format = QTextCharFormat()
        quote_format.setForeground(QColor("#808080"))
        quote_pattern = r'^>\s+.*$'
        self.highlighting_rules.append((QRegularExpression(quote_pattern), quote_format))
    
    def setup_ini_highlighting(self):
        """设置INI文件语法高亮规则"""
        # 节标题格式
        section_format = QTextCharFormat()
        section_format.setForeground(QColor("#CC7832"))
        section_format.setFontWeight(QFont.Weight.Bold)
        section_pattern = r'^\[[^\]]+\]'
        self.highlighting_rules.append((QRegularExpression(section_pattern), section_format))
        
        # 键名格式
        key_format = QTextCharFormat()
        key_format.setForeground(QColor("#6A8759"))
        key_pattern = r'^[a-zA-Z_][a-zA-Z0-9_]*\s*(?==)'
        self.highlighting_rules.append((QRegularExpression(key_pattern), key_format))
        
        # 注释格式
        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#808080"))
        comment_format.setFontItalic(True)
        comment_patterns = [r'^\s*[;#].*$', r'[;#].*$']
        for pattern in comment_patterns:
            self.highlighting_rules.append((QRegularExpression(pattern), comment_format))
    
    def setup_log_highlighting(self):
        """设置日志文件语法高亮规则（增强：IP、路径、异常、线程、UUID、十六进制、时长等）"""
        # 时间戳格式
        timestamp_format = QTextCharFormat()
        timestamp_format.setForeground(QColor("#6A8759"))
        timestamp_pattern = r'\b\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}(?:,\d+)?\b'
        self.highlighting_rules.append((QRegularExpression(timestamp_pattern), timestamp_format))

        # 日志级别格式
        level_format = QTextCharFormat()
        level_format.setForeground(QColor("#CC7832"))
        level_format.setFontWeight(QFont.Weight.Bold)
        level_patterns = [r'\b(ERROR|WARN|WARNING|INFO|DEBUG|TRACE)\b', r'\b(FATAL|SEVERE)\b']
        for pattern in level_patterns:
            self.highlighting_rules.append((QRegularExpression(pattern), level_format))

        # IP 地址
        ip_format = QTextCharFormat()
        ip_format.setForeground(QColor("#2874A6"))
        ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
        self.highlighting_rules.append((QRegularExpression(ip_pattern), ip_format))

        # 文件路径
        path_format = QTextCharFormat()
        path_format.setForeground(QColor("#9876AA"))
        path_pattern = r'([A-Za-z]:\\[\\\w\-\.\\/]+|/[^\s]+)'
        self.highlighting_rules.append((QRegularExpression(path_pattern), path_format))
        #宋诏桥中学我草你妈
        #为啥我妹不用上这个狗比学校！
        #凭什么QaQ
        #凭什么她能在乡下的小学上学！
        #凭什么她能在云龙中学上学！
        #凭什么她们学校不卷！
        #凭什么她们学校作业那么少！

        # 异常/Traceback
        exc_format = QTextCharFormat()
        exc_format.setForeground(QColor("#A52323"))
        exc_format.setFontWeight(QFont.Weight.Bold)
        exc_patterns = [r'\bTraceback\b', r'\bException\b', r'\bError\b']
        for pattern in exc_patterns:
            self.highlighting_rules.append((QRegularExpression(pattern), exc_format))

        # 线程/线程ID/进程ID
        thread_format = QTextCharFormat()
        thread_format.setForeground(QColor("#6A8759"))
        thread_pattern = r'\b(thread|tid|pid|process)[:=]?\s*\w+\b'
        self.highlighting_rules.append((QRegularExpression(thread_pattern), thread_format))

        # UUID
        uuid_format = QTextCharFormat()
        uuid_format.setForeground(QColor("#6897BB"))
        uuid_pattern = r'\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b'
        self.highlighting_rules.append((QRegularExpression(uuid_pattern), uuid_format))

        # 十六进制/内存地址
        hex_format = QTextCharFormat()
        hex_format.setForeground(QColor("#CC7832"))
        hex_pattern = r'\b0x[0-9A-Fa-f]+\b'
        self.highlighting_rules.append((QRegularExpression(hex_pattern), hex_format))

        # 时长/耗时，如 123ms, 1.23s
        time_format = QTextCharFormat()
        time_format.setForeground(QColor("#FF8C00"))
        time_pattern = r'\b\d+(?:\.\d+)?\s*(?:ms|s|sec|secs|ms)\b'
        self.highlighting_rules.append((QRegularExpression(time_pattern), time_format))

        # 原始等级关键字（再次补充，以便更醒目）
        level_format2 = QTextCharFormat()
        level_format2.setForeground(QColor("#CC7832"))
        level_format2.setFontWeight(QFont.Weight.Bold)
        level_patterns2 = [r'\b(FATAL|ERROR|WARN|WARNING|INFO|DEBUG|TRACE)\b']
        #让我妹也去宋中受罪去！
        for pattern in level_patterns2:
            self.highlighting_rules.append((QRegularExpression(pattern), level_format2))
    
    def setup_dat_highlighting(self):
        """设置DAT文件语法高亮规则（通常为二进制或特定格式，这里按文本处理）"""
        # 对于DAT文件，我们按纯文本处理，但可以识别常见的数据模式
        pass
    
    def highlightBlock(self, text):
        """高亮单个文本块"""
        # 应用单行规则
        for pattern, format_style in self.highlighting_rules:
            iterator = pattern.globalMatch(text)
            while iterator.hasNext():
                match = iterator.next()
                start = match.capturedStart()
                length = match.capturedLength()
                self.setFormat(start, length, format_style)
        
        # 处理多行注释（如果适用）
        if self.file_format in ['css', 'c', 'cpp', 'java', 'javascript']:
            self.highlight_multiline_comments(text)

    def highlight_blocks_range(self, start_block, end_block):
        """尝试增量高亮指定块范围（非阻塞调用者应分批调用以避免长时间阻塞）。
        该方法直接调用 highlightBlock 对每个块进行处理，从而只高亮需要的区域。
        """
        doc = self.document()
        # 限定范围
        max_block = doc.blockCount() - 1
        start = max(0, start_block)
        end = min(max_block, end_block)
        for i in range(start, end + 1):
            block = doc.findBlockByNumber(i)
            if not block.isValid():
                continue
            # 将当前块的文本传给 highlightBlock 以应用规则
            try:
                # reset block state
                self.setCurrentBlockState(0)
                self.highlightBlock(block.text())
            except Exception:
                # 保护性捕获，确保不会因为单块错误阻塞整个流程
                continue
    
    def highlight_multiline_comments(self, text):
        """高亮多行注释"""
        start_index = 0
        if self.previousBlockState() != 1:
            # 寻找多行注释的开始
            comment_start_regex = QRegularExpression(r'/\*')
            match_iterator = comment_start_regex.globalMatch(text)
            if match_iterator.hasNext():
                match = match_iterator.next()
                start_index = match.capturedStart()
            else:
                start_index = -1
        
        while start_index >= 0:
            # 寻找多行注释的结束
            comment_end_regex = QRegularExpression(r'\*/')
            match_iterator = comment_end_regex.globalMatch(text, start_index)
            if match_iterator.hasNext():
                match = match_iterator.next()
                end_index = match.capturedEnd()
                length = end_index - start_index
                self.setFormat(start_index, length, self.multi_line_comment_format)
                start_index = comment_start_regex.indexIn(text, end_index)
            else:
                # 没有找到结束标记，继续到下一行
                self.setFormat(start_index, len(text) - start_index, self.multi_line_comment_format)
                self.setCurrentBlockState(1)
                break


def get_file_extension_from_path(file_path):
    """从文件路径获取扩展名"""
    import os
    _, ext = os.path.splitext(file_path)
    return ext.lstrip('.').lower()


def get_syntax_highlighter_for_file(parent, file_path):
    """根据文件路径返回相应的语法高亮器"""
    ext = get_file_extension_from_path(file_path)
    return SyntaxHighlighter(parent, ext)