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
import yaml
import xml.etree.ElementTree as ET
from xml.dom import minidom
import re
import cssutils
import logging

# 禁用cssutils的日志输出
cssutils.log.setLevel(logging.CRITICAL)


class SyntaxChecker:
    """
    通用语法检查器类，支持多种文件格式
    """
    
    @staticmethod
    def check_json_syntax(content):
        """
        检查JSON语法
        :param content: JSON内容字符串
        :return: (is_valid, errors_list)
        """
        try:
            json.loads(content)
            return True, []
        except json.JSONDecodeError as e:
            error_msg = f"JSON解析错误: 第{e.lineno}行，第{e.colno}列 - {e.msg}"
            return False, [error_msg]
    
    @staticmethod
    def check_yaml_syntax(content):
        """
        检查YAML语法
        :param content: YAML内容字符串
        :return: (is_valid, errors_list)
        """
        try:
            yaml.safe_load(content)
            return True, []
        except yaml.YAMLError as e:
            error_msg = f"YAML解析错误: {str(e)}"
            return False, [error_msg]
    
    @staticmethod
    def check_xml_syntax(content):
        """
        检查XML语法
        :param content: XML内容字符串
        :return: (is_valid, errors_list)
        """
        try:
            ET.fromstring(content)
            return True, []
        except ET.ParseError as e:
            error_msg = f"XML解析错误: {str(e)}"
            return False, [error_msg]
    
    @staticmethod
    def check_html_syntax(content):
        """
        检查HTML语法（基本检查）
        :param content: HTML内容字符串
        :return: (is_valid, errors_list)
        """
        errors = []
        
        # 检查标签是否成对出现
        # 简单的正则表达式检查，更复杂的检查需要使用HTML解析库
        opening_tags = re.findall(r'<([a-zA-Z][a-zA-Z0-9]*)\b[^>]*>', content)
        closing_tags = re.findall(r'</([a-zA-Z][a-zA-Z0-9]*)\b[^>]*>', content)
        
        # 这里只是简单示例，实际HTML验证需要更复杂的逻辑
        # 在实际应用中，可以使用BeautifulSoup或lxml进行完整的HTML验证
        
        # 检查是否有不匹配的标签
        # 注意：这里简化了检查逻辑，实际应该考虑嵌套结构
        # 更完整的检查可以使用html.parser或外部库
        
        # 检查是否有未闭合的标签（简单检查）
        tag_stack = []
        for match in re.finditer(r'</?([a-zA-Z][a-zA-Z0-9]*)', content):
            full_match = match.group(0)
            tag_name = match.group(1)
            
            if full_match.startswith('</'):  # 结束标签
                if not tag_stack or tag_stack[-1] != tag_name:
                    errors.append(f"HTML语法警告: 可能存在不匹配的结束标签 '{tag_name}'")
                else:
                    tag_stack.pop()
            else:  # 开始标签
                # 某些标签是自闭合的，不需要结束标签
                self_closing_tags = {'br', 'hr', 'img', 'input', 'meta', 'link', 'area', 'base', 'col', 'embed', 'source', 'track', 'wbr'}
                if tag_name.lower() not in self_closing_tags:
                    tag_stack.append(tag_name)
        
        if tag_stack:
            errors.append(f"HTML语法错误: 以下标签未闭合: {', '.join(tag_stack)}")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def check_css_syntax(content):
        """
        检查CSS语法
        :param content: CSS内容字符串
        :return: (is_valid, errors_list)
        """
        try:
            # 使用cssutils进行CSS语法检查
            parser = cssutils.CSSParser()
            sheet = parser.parseString(content)
            
            # 获取错误信息
            errors = []
            for rule in sheet:
                if hasattr(rule, 'valid') and not rule.valid:
                    errors.append(f"CSS语法错误: 无效的规则 {rule}")
            
            return len(errors) == 0, errors
        except Exception as e:
            return False, [f"CSS解析错误: {str(e)}"]
    
    @staticmethod
    def check_ini_syntax(content):
        """
        检查INI文件语法
        :param content: INI内容字符串
        :return: (is_valid, errors_list)
        """
        import configparser
        
        config = configparser.ConfigParser()
        try:
            # 将内容作为字符串读取
            config.read_string(content)
            return True, []
        except configparser.Error as e:
            error_msg = f"INI语法错误: {str(e)}"
            return False, [error_msg]
    
    @staticmethod
    def check_markdown_syntax(content):
        """
        检查Markdown语法（基础检查）
        :param content: Markdown内容字符串
        :return: (is_valid, warnings_list)
        """
        warnings = []
        
        # 检查标题格式
        lines = content.split('\n')
        for i, line in enumerate(lines, 1):
            # 检查标题是否有空格
            if line.startswith('#'):
                if not re.match(r'^#+ .+', line):
                    warnings.append(f"Markdown建议: 第{i}行标题格式应为 '# 标题' 或 '## 标题' 等")
        
        # 检查列表格式
        for i, line in enumerate(lines, 1):
            if re.match(r'^\s*[*+-]\s*$', line) or re.match(r'^\d+\.\s*$', line):
                warnings.append(f"Markdown建议: 第{i}行列表项后应有内容")
        
        # 检查链接和图片格式
        # 检查不匹配的标记
        if content.count('[') != content.count(']'):
            warnings.append("Markdown警告: 方括号数量不匹配")
        if content.count('(') != content.count(')'):
            warnings.append("Markdown警告: 圆括号数量不匹配")
        if content.count('`') % 2 != 0:
            warnings.append("Markdown警告: 反引号数量不匹配（可能缺少结束反引号）")
        
        return True, warnings  # Markdown语法检查通常是警告而非错误
    
    @staticmethod
    def check_syntax_by_format(file_format, content):
        """
        根据文件格式执行相应语法检查
        :param file_format: 文件格式 ('json', 'yaml', 'xml', 'html', 'css', 'ini', 'md', etc.)
        :param content: 文件内容
        :return: (is_valid, messages_list)
        """
        checker = SyntaxChecker()
        
        if file_format.lower() == 'json':
            return checker.check_json_syntax(content)
        elif file_format.lower() in ['yaml', 'yml']:
            return checker.check_yaml_syntax(content)
        elif file_format.lower() == 'xml':
            return checker.check_xml_syntax(content)
        elif file_format.lower() == 'html':
            return checker.check_html_syntax(content)
        elif file_format.lower() == 'css':
            return checker.check_css_syntax(content)
        elif file_format.lower() in ['ini', 'cfg', 'conf']:
            return checker.check_ini_syntax(content)
        elif file_format.lower() in ['md', 'markdown']:
            return checker.check_markdown_syntax(content)
        else:
            # 对于不支持的格式，返回成功（无语法检查）
            return True, [f"语法检查: 未支持的文件格式 '{file_format}', 跳过语法检查"]