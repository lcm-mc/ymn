"""
Copyright (C) LCM_MC(https://github.com/lcm-mc/ https://gitee.com/liu-chimo/) 2022-2026
Copyright (C) Konard Müller 2025-2026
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
import yaml
import xml.etree.ElementTree as ET
from xml.dom import minidom
import re
import cssutils
import logging
from language_manager import get_language_manager

# 禁用cssutils的日志输出
cssutils.log.setLevel(logging.CRITICAL)


def _ui_t(*keys, default=None, **kwargs):
    """便捷获取当前语言的检查提示文案翻译（找不到时回退到 default）"""
    try:
        return get_language_manager().t(*keys, default=default, **kwargs)
    except Exception:
        return default or '.'.join(keys)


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
            error_msg = _ui_t('syntax_messages', 'json_parse_error', lineno=e.lineno, colno=e.colno, msg=e.msg,
                              default=f"JSON解析错误: 第{e.lineno}行，第{e.colno}列 - {e.msg}")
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
            error_msg = _ui_t('syntax_messages', 'yaml_parse_error', msg=str(e), default=f"YAML解析错误: {str(e)}")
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
            error_msg = _ui_t('syntax_messages', 'xml_parse_error', msg=str(e), default=f"XML解析错误: {str(e)}")
            return False, [error_msg]
    
    @staticmethod
    def check_html_syntax(content):
        """
        使用 html.parser 进行 HTML 基本语法检查，检测未闭合标签、错误嵌套和多余的结束标签。
        :param content: HTML内容字符串
        :return: (is_valid, errors_list)
        """
        from html.parser import HTMLParser

        # 错误收集器
        class HTMLValidator(HTMLParser):
            """HTML 验证器，基于 html.parser

            主要策略：维护一个标签栈，当遇到开始标签时入栈，遇到结束标签时与栈顶匹配。
            对于 void/自闭合标签（如 br, img）不入栈。
            收集以下问题：
              - 未预期的结束标签
              - 结束标签与最近未闭合标签不匹配（错误嵌套）
              - 文档结束后仍有未闭合标签

            注：html.parser 会对某些错误做自动容错，但本验证器仍尽力报告明显的不一致性。
            """
            def __init__(self):
                super().__init__()
                # 存放 (tag, (lineno, offset)) 的栈，用于定位未闭合标签
                self.stack = []
                self.errors = []
                # HTML 的 void 元素，不需要闭合
                self.void_tags = {
                    'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
                    'link', 'meta', 'param', 'source', 'track', 'wbr'
                }

            def handle_starttag(self, tag, attrs):
                # 忽略 void 元素
                if tag.lower() in self.void_tags:
                    return
                # 记录开始标签及其位置
                self.stack.append((tag, self.getpos()))

            def handle_startendtag(self, tag, attrs):
                # 自闭合标签，例如 <tag />，不需要入栈
                return

            def handle_endtag(self, tag):
                # 处理结束标签：应与栈顶匹配，否则报告问题
                if not self.stack:
                    lineno, col = self.getpos()
                    self.errors.append(_ui_t('syntax_messages', 'html_unexpected_close', tag=tag, lineno=lineno, col=col,
                                             default=f"HTML语法警告: 未预期的结束标签 </{tag}> 行{lineno}, 列{col}"))
                    return

                last_tag, (last_line, last_col) = self.stack[-1]
                if last_tag.lower() == tag.lower():
                    # 正确匹配，弹出栈顶
                    self.stack.pop()
                else:
                    # 嵌套不匹配：尝试在栈中查找对应的开始标签
                    found_index = None
                    for i in range(len(self.stack) - 1, -1, -1):
                        if self.stack[i][0].lower() == tag.lower():
                            found_index = i
                            break
                    lineno, col = self.getpos()
                    if found_index is not None:
                        # 在栈中找到了匹配的开始标签，但中间有未闭合标签
                        unclosed = [t for t, _ in self.stack[found_index + 1:]]
                        self.errors.append(
                            _ui_t('syntax_messages', 'html_mismatch_close', tag=tag, last_tag=last_tag, lineno=lineno,
                                  unclosed=', '.join(unclosed),
                                  default=f"HTML语法错误: 结束标签 </{tag}> 与最近未闭合标签 <{last_tag}> 不匹配 (行{lineno})，未闭合标签: {', '.join(unclosed)}")
                        )
                        # 弹出直到匹配的开始标签（视为自动补闭），保守处理以继续后续检查
                        self.stack = self.stack[:found_index]
                    else:
                        # 完全没有找到对应的开始标签
                        self.errors.append(_ui_t('syntax_messages', 'html_unmatched_close', tag=tag, lineno=lineno,
                                                 default=f"HTML语法警告: 未匹配的结束标签 </{tag}> 行{lineno}"))

            def error(self, message):
                # html.parser 要求实现此方法；记录解析器错误
                self.errors.append(_ui_t('syntax_messages', 'html_parse_error', msg=message,
                                         default=f"HTML解析错误: {message}"))

        parser = HTMLValidator()
        try:
            parser.feed(content)
            parser.close()
        except Exception as e:
            # 如果解析过程中抛出异常，也记录为错误
            return False, [_ui_t('syntax_messages', 'html_parse_exception', msg=str(e),
                                 default=f"HTML解析异常: {str(e)}")]

        # 文档结束后仍有未闭合的标签
        if parser.stack:
            unclosed = [t for t, _ in parser.stack]
            parser.errors.append(_ui_t('syntax_messages', 'html_unclosed_tags', unclosed=', '.join(unclosed),
                                       default=f"HTML语法错误: 以下标签未闭合: {', '.join(unclosed)}"))

        return len(parser.errors) == 0, parser.errors
    
    @staticmethod
    def check_css_syntax(content):
        """
        检查CSS语法
        :param content: CSS内容字符串
        :return: (is_valid, errors_list)
        """ #快来玩MC，我的Minecraft账号叫LCM_MC，服务器mcp7.rhymc.com:1054
        try:
            # 使用cssutils进行CSS语法检查
            parser = cssutils.CSSParser()
            sheet = parser.parseString(content)
            
            # 获取错误信息
            errors = []
            for rule in sheet:
                if hasattr(rule, 'valid') and not rule.valid:
                    errors.append(_ui_t('syntax_messages', 'css_invalid_rule', rule=rule,
                                        default=f"CSS语法错误: 无效的规则 {rule}"))
            
            return len(errors) == 0, errors
        except Exception as e:
            return False, [_ui_t('syntax_messages', 'css_parse_error', msg=str(e),
                                 default=f"CSS解析错误: {str(e)}")]
    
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
            error_msg = _ui_t('syntax_messages', 'ini_parse_error', msg=str(e), default=f"INI语法错误: {str(e)}")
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
                    warnings.append(_ui_t('syntax_messages', 'md_heading_suggestion', line=i,
                                          default=f"Markdown建议: 第{i}行标题格式应为 '# 标题' 或 '## 标题' 等"))
        
        # 检查列表格式
        for i, line in enumerate(lines, 1):
            if re.match(r'^\s*[*+-]\s*$', line) or re.match(r'^\d+\.\s*$', line):
                warnings.append(_ui_t('syntax_messages', 'md_list_suggestion', line=i,
                                      default=f"Markdown建议: 第{i}行列表项后应有内容"))
        
        # 检查链接和图片格式
        # 检查不匹配的标记
        if content.count('[') != content.count(']'):
            warnings.append(_ui_t('syntax_messages', 'md_bracket_mismatch', default="Markdown警告: 方括号数量不匹配"))
        if content.count('(') != content.count(')'):
            warnings.append(_ui_t('syntax_messages', 'md_parenthesis_mismatch', default="Markdown警告: 圆括号数量不匹配"))
        if content.count('`') % 2 != 0:
            #Gay
            warnings.append(_ui_t('syntax_messages', 'md_backtick_mismatch', default="Markdown警告: 反引号数量不匹配（可能缺少结束反引号）"))
        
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
            return True, [_ui_t('syntax_messages', 'unsupported_format', file_format=file_format,
                                default=f"语法检查: 未支持的文件格式 '{file_format}', 跳过语法检查")]