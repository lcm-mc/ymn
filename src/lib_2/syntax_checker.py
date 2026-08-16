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
import yaml
import xml.etree.ElementTree as ET
from xml.dom import minidom
import re
import logging
from language_manager import get_language_manager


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
        # 懒加载：cssutils 较重，仅在真正检查 CSS 时导入，以加快应用启动
        import cssutils
        cssutils.log.setLevel(logging.CRITICAL)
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
    def check_python_syntax(content):
        """
        检查Python语法（使用 ast.parse，能精确报告行号/错误信息）。
        :param content: Python代码字符串
        :return: (is_valid, errors_list)
        """
        import ast
        try:
            ast.parse(content)
            return True, []
        except SyntaxError as e:
            msg = _ui_t('syntax_messages', 'python_syntax_error', line=e.lineno or '?', col=e.offset or '', msg=e.msg,
                        default=f"Python语法错误: 第{e.lineno}行，列{e.offset} - {e.msg}")
            return False, [msg]
        except Exception as e:
            msg = _ui_t('syntax_messages', 'python_check_error', msg=str(e), default=f"Python语法检查异常: {str(e)}")
            return False, [msg]

    @staticmethod
    def check_javascript_syntax(content):
        """
        检查JavaScript语法：优先使用 node --check 做真实语法校验；
        若 Node 不可用则回退到括号配对等基础启发式，并返回提示信息。
        :param content: JS代码字符串
        :return: (is_valid, errors_list)
        """
        import subprocess
        import tempfile
        # 尝试 node
        try:
            proc = subprocess.run(
                ['node', '--check'],
                input=content, capture_output=True, text=True, timeout=15,
            )
        except FileNotFoundError:
            return SyntaxChecker._check_js_heuristic(content)
        except Exception:
            return SyntaxChecker._check_js_heuristic(content)

        if proc.returncode == 0:
            return True, []
        err = proc.stderr.strip()
        if not err:
            err = proc.stdout.strip()

        # node --check 的 stderr 形如：
        #   [stdin]:3
        #   code line...
        #   [stdin]:4 ...
        #   SyntaxError: Unexpected ...
        #   at ...
        line_no = None
        detail = err
        # 1) 提取行号：[stdin]:N 或 :(N):(M)
        m = re.search(r'\[stdin\]:(\d+)', err)
        if m:
            line_no = m.group(1)
        else:
            m = re.search(r':(\d+):(\d+)', err)
            if m:
                line_no, col = m.group(1), m.group(2)
        # 2) 取最简洁的错误描述行（SyntaxError:/ReferenceError: 等）
        m = re.search(r'^\s*([A-Za-z]+Error\s*:.*)$', err, re.M)
        if m:
            detail = m.group(1).strip()

        if line_no is not None and detail and 'Error:' in detail:
            msg = _ui_t('syntax_messages', 'js_syntax_error', line=line_no, col='', msg=detail,
                        default='JavaScript语法错误: 第{line}行 - {msg}')
        else:
            # 极端情况：保留首行摘要
            first = err.split('\n')[0].strip()
            msg = _ui_t('syntax_messages', 'js_check_error', msg=first or detail,
                        default='JavaScript语法错误: {msg}')
        return False, [msg]

    @staticmethod
    def _check_js_heuristic(content):
        """
        Node 不可用时的 JS 基础检查：括号/引号/注释配对。
        返回 (is_valid, messages)，并附加一条提示"未安装 Node，仅做基础检查"。
        """
        import re as _re
        problems = []
        # 移除字符串与注释后再做括号配对，避免误报
        stripped = _re.sub(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|`(?:[^`\\]|\\.)*`', '""', content)
        stripped = _re.sub(r'//.*?$|/\*.*?\*/', '', stripped, flags=_re.M)
        pairs = {'(': ')', '[': ']', '{': '}'}
        stack = []
        for lineno, line in enumerate(stripped.split('\n'), 1):
            for ch in line:
                if ch in pairs:
                    stack.append((ch, lineno))
                elif ch in pairs.values():
                    if stack and pairs[stack[-1][0]] == ch:
                        stack.pop()
                    else:
                        problems.append("未闭合的符号'%s'出现在第%d行" % (ch, lineno))
        while stack:
            ch, lineno = stack.pop()
            problems.append("符号'%s'未闭合，起始于第%d行" % (pairs[ch], lineno))
        if problems:
            note = _ui_t('syntax_messages', 'js_check_no_node', default="（Node.js 不可用，仅作基础括号检查）")
            return False, problems[:20] + [note]
        # 无基础问题
        note = _ui_t('syntax_messages', 'js_may_pass', default='JavaScript 基础括号检查通过（未安装 Node.js，未做完整校验）')
        return True, [note]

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
        # 检查围栏代码块是否闭合（避免把 ``` 内的反引号误判）
        SyntaxChecker._check_markdown_fences(content, warnings)
        # 检查未被闭合的围栏（常规 fence 由行级状态判断，这里补充横线分隔线）
        SyntaxChecker._check_markdown_quotes(content, warnings)

        return True, warnings  # Markdown语法检查通常是警告而非错误

    @staticmethod
    def _check_markdown_fences(content, warnings):
        """检测 Markdown 的围栏代码块（``` 或 ~~~）是否成对闭合。"""
        lines = content.split('\n')
        in_fence = None  # None / '```' / '~~~'
        fence_line = 0
        for idx, line in enumerate(lines, 1):
            stripped = line.strip()
            if in_fence:
                # 在围栏内，寻找闭合标记（与开启围栏一致的标记）
                if stripped.startswith('```') or stripped.startswith('~~~'):
                    # 只要是以围栏字符开头的行就视为闭合（简单近似）
                    in_fence = None
            else:
                m = re.match(r'^\s*(```+|~~~+)', line)
                if m:
                    in_fence = m.group(1)[0] + m.group(1)[0] + m.group(1)[0]
                    fence_line = idx
        if in_fence:
            warnings.append(_ui_t('syntax_messages', 'md_unclosed_fence', line=fence_line,
                                  default=f"Markdown警告: 第{fence_line}行开始的代码围栏未闭合"))

    @staticmethod
    def _check_markdown_quotes(content, warnings):
        """检测 Markdown 引用块的闭合（粗略启发式：引用中的文字未配对则提示）。"""
        # 目前只做很轻的补充，避免误报
        return
    
    @staticmethod
    def check_syntax_by_format(file_format, content):
        """
        根据文件格式执行相应语法检查
        :param file_format: 文件格式 ('json', 'yaml', 'xml', 'html', 'css', 'ini', 'md', etc.)
        :param content: 文件内容
        :return: (is_valid, messages_list)
        """
        checker = SyntaxChecker()
        fmt = file_format.lower()

        if fmt == 'json':
            return checker.check_json_syntax(content)
        elif fmt in ['yaml', 'yml']:
            return checker.check_yaml_syntax(content)
        elif fmt == 'xml':
            return checker.check_xml_syntax(content)
        elif fmt in ('html', 'htm'):
            return checker.check_html_syntax(content)
        elif fmt == 'css':
            return checker.check_css_syntax(content)
        elif fmt == 'qss':
            # QSS 本质是 CSS，复用 CSS 检查
            return checker.check_css_syntax(content)
        elif fmt in ['ini', 'cfg', 'conf']:
            return checker.check_ini_syntax(content)
        elif fmt in ['md', 'markdown']:
            return checker.check_markdown_syntax(content)
        elif fmt in ['py', 'python']:
            return checker.check_python_syntax(content)
        elif fmt in ['js', 'javascript', 'mjs']:
            return checker.check_javascript_syntax(content)
        else:
            # 对于不支持的格式，返回成功（无语法检查）
            return True, [_ui_t('syntax_messages', 'unsupported_format', file_format=file_format,
                                default=f"语法检查: 未支持的文件格式 '{file_format}', 跳过语法检查")]