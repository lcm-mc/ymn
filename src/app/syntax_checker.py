"""
Copyright (C) LCM_MC (https://github.com/lcm-mc/ https://gitee.com/liu-chimo/) 2022-2026

Copyright (C) LCMLCMLCM_ (https://github.com/LCMLCMLCMLCMM/) 2022-2023

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
"""

import json
import yaml
import xml.etree.ElementTree as ET
import re
import bisect
import logging
import threading
from language_manager import get_language_manager


def _newline_offsets(s):
    """返回文本中所有 '\\n' 的位置列表，供 O(log n) 行号查询。

    拼写检查会对每个命中词求行号；若每次都用 content.count('\\n', 0, pos)
    从头扫描，多命中文本会退化为 O(n²)。预计算一次换行偏移即可。
    """
    return [i for i, ch in enumerate(s) if ch == '\n']


def _line_of(newlines, pos):
    """根据预计算的换行偏移，求 pos 所在行号（1 起）。

    用 bisect_right(newlines, pos-1) 与旧实现 content.count('\\n', 0, pos)
    语义完全等价：pos 恰好落在换行符上时不计入该行。
    """
    return bisect.bisect_right(newlines, pos - 1) + 1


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
            # 防御实体展开（十亿笑）DoS：限制大小并移除 DOCTYPE/ENTITY 声明
            if len(content) > 10_000_000:
                return False, [_ui_t('syntax_messages', 'xml_too_large',
                                     default='XML 文件过大（>10MB），已跳过语法检查以避免解析 DoS')]
            safe = re.sub(r'<!DOCTYPE[^>]*>', '', content, flags=re.IGNORECASE | re.DOTALL)
            ET.fromstring(safe)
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
                self.errors = []            #awa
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
            # 复用单个 CSSParser 实例：cssutils.CSSParser() 初始化开销较大
            # （每次都会重建 property 表），检查大文件时重复构造会明显拖慢。
            parser = SyntaxChecker._get_css_parser(cssutils)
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

    _css_parser_local = threading.local()

    @staticmethod
    def _get_css_parser(cssutils_module):
        """取得当前线程私有的 cssutils.CSSParser 实例（线程安全且避免重复构造）。"""
        parser = getattr(SyntaxChecker._css_parser_local, 'parser', None)
        if parser is None:
            parser = cssutils_module.CSSParser()
            SyntaxChecker._css_parser_local.parser = parser
        return parser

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
        try:
            # 用 compile 而不是 ast.parse：ast.parse 以 PyCF_ONLY_AST 运行，会跳过
            # “return/yield 出现在函数外”“重复参数”等编译期语义检查，导致漏报。
            # compile 只编译不执行，能完整复现解释器会拒绝的语法错误。
            compile(content, '<syntax-check>', 'exec', dont_inherit=True)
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
        # 尝试 node
        try:
            proc = subprocess.run(
                ['node', '--check'],
                input=content, capture_output=True, timeout=15,
                encoding='utf-8', errors='replace',
            )
        except FileNotFoundError:
            return SyntaxChecker._check_js_heuristic(content)
        except subprocess.TimeoutExpired:
            # node 卡死：给出明确超时错误，而非静默降级为启发式并误报“未安装 Node”
            return False, [_ui_t('syntax_messages', 'js_check_timeout',
                                 default='JavaScript 语法检查超时（node 未在 15s 内响应）')]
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
                line_no = m.group(1)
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
    def check_vbs_syntax(content):
        """
        VBScript 语法检查（启发式）：
          - 剔除字符串（"" 转义）与 ' 注释后做括号配对；
          - 结构关键字（If/For/Do/While/Select/Function/Sub/Class/With/Property）
            与对应结束关键字做数量平衡检查（单行 If...Then 不计入 If）。
        :param content: VBS 代码字符串
        :return: (is_valid, errors_list)
        """
        problems = []

        # 1) 剥掉注释与字符串，得到仅含代码骨架的行
        stripped_lines = []
        for line in content.split('\n'):
            out = []
            i, n = 0, len(line)
            in_str = False
            while i < n:
                ch = line[i]
                if ch == "'" and not in_str:
                    break
                if ch == '"':
                    if in_str and i + 1 < n and line[i + 1] == '"':
                        out.append('  ')
                        i += 2
                        continue
                    in_str = not in_str
                    out.append(ch)
                else:
                    out.append(ch)
                i += 1
            stripped_lines.append(''.join(out))
        skeleton = '\n'.join(stripped_lines)

        # 2) 括号配对
        pairs = {'(': ')', '[': ']', '{': '}'}
        stack = []
        for lineno, line in enumerate(stripped_lines, 1):
            for ch in line:
                if ch in pairs:
                    stack.append((ch, lineno))
                elif ch in pairs.values():
                    if stack and pairs[stack[-1][0]] == ch:
                        stack.pop()
                    else:
                        problems.append(_ui_t('syntax_messages', 'vbs_bracket', ch=ch, line=lineno,
                                              default=f"VBS语法错误: 多余的 '{ch}' 出现在第{lineno}行"))
        for ch, lineno in stack:
            problems.append(_ui_t('syntax_messages', 'vbs_unclosed_bracket', ch=pairs[ch], line=lineno,
                                  default=f"VBS语法错误: '{pairs[ch]}' 未闭合，起始于第{lineno}行"))

        # 3) 结构关键字数量平衡
        struct_pairs = [
            ('If', r'\bIf\b', r'\bEnd\s+If\b'),
            ('For', r'\bFor\b', r'\bNext\b'),
            ('Do', r'\bDo\b', r'\bLoop\b'),
            ('While', r'\bWhile\b', r'\bWend\b'),
            ('Select', r'\bSelect\s+Case\b', r'\bEnd\s+Select\b'),
            ('Function', r'\bFunction\b', r'\bEnd\s+Function\b'),
            ('Sub', r'\bSub\b', r'\bEnd\s+Sub\b'),
            ('Class', r'\bClass\b', r'\bEnd\s+Class\b'),
            ('With', r'\bWith\b', r'\bEnd\s+With\b'),
            ('Property', r'\bProperty\b', r'\bEnd\s+Property\b'),
        ]
        for name, open_pat, close_pat in struct_pairs:
            if name == 'If':
                # "End If" 里的 If 不计为开启；单行 "If ... Then <语句>" 不需要 End If，
                # 逐行统计时排除这两类，避免误报未闭合。
                opens = 0
                for line in skeleton.split('\n'):
                    if not re.search(r'\bIf\b', line, re.IGNORECASE):
                        continue
                    m = re.search(r'\bIf\b.*\bThen\b(.*)$', line, re.IGNORECASE)
                    if m and m.group(1).strip():
                        continue  # 单行 If...Then，无需 End If
                    opens += 1
                closes = len(re.findall(close_pat, skeleton, re.IGNORECASE))
            else:
                opens = len(re.findall(open_pat, skeleton, re.IGNORECASE))
                closes = len(re.findall(close_pat, skeleton, re.IGNORECASE))
            if opens > closes:
                problems.append(_ui_t('syntax_messages', 'vbs_unclosed_struct', struct=name,
                                      count=opens - closes,
                                      default=f"VBS语法警告: 检测到 {opens - closes} 个未闭合的 {name} 结构"))
            elif closes > opens:
                problems.append(_ui_t('syntax_messages', 'vbs_extra_struct', struct=name,
                                      count=closes - opens,
                                      default=f"VBS语法警告: 检测到 {closes - opens} 个多余的 {name} 结束关键字"))

        return len(problems) == 0, problems

    @staticmethod
    def check_bat_syntax(content):
        """
        批处理 (bat/cmd) 语法检查（启发式）：
          - 剔除 rem/:: 注释、"" 字符串、%var% 后做括号配对（if(...)/for(...)）；
          - 检查 % 符号是否成对（%% 与 %var% 视为合法）。
        :param content: BAT 代码字符串
        :return: (is_valid, errors_list)
        """
        problems = []
        # 1) 剥掉注释/字符串/变量，保留代码骨架
        stripped_lines = []
        for line in content.split('\n'):
            s = line.strip()
            if not s:
                stripped_lines.append('')
                continue
            low = s.lower()
            if low.startswith('rem') or low.startswith('::'):
                stripped_lines.append('')
                continue
            # 去掉字符串与 %var% / %% 变量
            s = re.sub(r'"[^"]*"', '""', s)
            s = re.sub(r'%%', '', s)
            s = re.sub(r'%[^%]*%', '', s)
            stripped_lines.append(s)

        # 2) 括号配对（% 变量与字符串已剔除）
        pairs = {'(': ')', '[': ']', '{': '}'}
        stack = []
        for lineno, line in enumerate(stripped_lines, 1):
            for ch in line:
                if ch in pairs:
                    stack.append((ch, lineno))
                elif ch in pairs.values():
                    if stack and pairs[stack[-1][0]] == ch:
                        stack.pop()
                    else:
                        problems.append(_ui_t('syntax_messages', 'bat_bracket', ch=ch, line=lineno,
                                              default=f"BAT语法错误: 多余的 '{ch}' 出现在第{lineno}行"))
        for ch, lineno in stack:
            problems.append(_ui_t('syntax_messages', 'bat_unclosed_bracket', ch=pairs[ch], line=lineno,
                                  default=f"BAT语法错误: '{pairs[ch]}' 未闭合，起始于第{lineno}行"))

        # 3) % 符号成对检查（剔除变量后的剩余 % 应为偶数）
        for lineno, line in enumerate(stripped_lines, 1):
            if line.count('%') % 2 != 0:
                problems.append(_ui_t('syntax_messages', 'bat_percent', line=lineno,
                                      default=f"BAT语法警告: 第{lineno}行存在未配对的 % 符号"))

        return len(problems) == 0, problems

    @staticmethod
    def check_chinese_syntax(content):
        """
        简体中文拼写检查（错别字检测）。
        基于常见错别字规则表做词级匹配，返回 (True, warnings) —— 提示性质，不阻断。
        :param content: 中文文本
        :return: (is_valid, warnings_list)
        """
        try:
            from app.spell_rules import COMPILED
            rules = COMPILED.get('zh-cn', [])
        except Exception:
            rules = []
        if not rules:
            return True, []
        warnings = []
        newlines = _newline_offsets(content)
        for pat, correct in rules:
            for m in pat.finditer(content):
                lineno = _line_of(newlines, m.start())
                word = m.group(0)
                warnings.append(_ui_t('syntax_messages', 'zh_misspell', word=word, correct=correct, line=lineno,
                                      default=f"中文拼写建议: 第{lineno}行的“{word}”疑为错别字，应为“{correct}”"))
        return True, warnings
    @staticmethod
    def check_spell_rules(content, lang_key):
        """
        通用拼写/语法检查引擎：按语言规则表（app.spell_rules）匹配，
        返回 (True, warnings) —— 提示性质，不阻断。
        :param content: 文本内容
        :param lang_key: 规则表键（en-us / en-uk / de-de / es-es / pl-pl / fi-fi）
        :return: (is_valid, warnings_list)
        """
        try:
            from app.spell_rules import COMPILED
            rules = COMPILED.get(lang_key, [])
        except Exception:
            rules = []
        if not rules:
            return True, []
        warnings = []
        newlines = _newline_offsets(content)
        for pat, correct in rules:
            for m in pat.finditer(content):
                lineno = _line_of(newlines, m.start())
                word = m.group(0)
                warnings.append(_ui_t('syntax_messages', 'spell_hint', lang=lang_key.upper(),
                                      word=word, correct=correct, line=lineno,
                                      default=f"拼写建议: 第{lineno}行的“{word}”疑有误，应为“{correct}”"))
        return True, warnings

    @staticmethod
    def check_english_us_syntax(content):
        """英语（美式）拼写/语法检查。"""
        return SyntaxChecker.check_spell_rules(content, 'en-us')

    @staticmethod
    def check_english_uk_syntax(content):
        """英语（英式）拼写/语法检查（含美式拼写提示）。"""
        return SyntaxChecker.check_spell_rules(content, 'en-uk')

    @staticmethod
    def check_german_syntax(content):
        """德语拼写/语法检查。"""
        return SyntaxChecker.check_spell_rules(content, 'de-de')

    @staticmethod
    def check_spanish_syntax(content):
        """西班牙语拼写/语法检查。"""
        return SyntaxChecker.check_spell_rules(content, 'es-es')

    @staticmethod
    def check_polish_syntax(content):
        """波兰语拼写/语法检查。"""
        return SyntaxChecker.check_spell_rules(content, 'pl-pl')

    @staticmethod
    def check_finnish_syntax(content):
        """芬兰语拼写/语法检查。"""
        return SyntaxChecker.check_spell_rules(content, 'fi-fi')

    @staticmethod
    def check_markdown_syntax(content):
        """
        检查Markdown语法（基础检查）
        :param content: Markdown内容字符串
        :return: (is_valid, warnings_list)
        """
        warnings = []

        # 单次遍历同时完成「标题格式」与「列表项」两类逐行检查：
        # 原实现 split 后两次完整遍历并各自跑正则，长文档下是双倍开销。
        # 预编译两条列表正则，避免在循环里调用 re.match（每次都要查缓存）。
        lines = content.split('\n')
        re_heading_ok = re.compile(r'^#+ .+')
        re_bullet = re.compile(r'^\s*[*+-]\s*$')
        re_ordered = re.compile(r'^\d+\.\s*$')
        for i, line in enumerate(lines, 1):
            # 检查标题是否有空格
            if line.startswith('#'):
                if not re_heading_ok.match(line):
                    warnings.append(_ui_t('syntax_messages', 'md_heading_suggestion', line=i,
                                          default=f"Markdown建议: 第{i}行标题格式应为 '# 标题' 或 '## 标题' 等"))
            # 检查列表格式
            if re_bullet.match(line) or re_ordered.match(line):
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
        SyntaxChecker._check_markdown_fences(content, warnings, lines)
        # 检查未被闭合的围栏（常规 fence 由行级状态判断，这里补充横线分隔线）
        SyntaxChecker._check_markdown_quotes(content, warnings)

        return True, warnings  # Markdown语法检查通常是警告而非错误

    @staticmethod
    def _check_markdown_fences(content, warnings, lines=None):
        """检测 Markdown 的围栏代码块（``` 或 ~~~）是否成对闭合。

        lines 可由调用方传入以复用已 split 的结果，避免大文档下重复切分。
        """
        if lines is None:
            lines = content.split('\n')
        in_fence = None  # None / '`' / '~'（围栏字符类型）
        fence_line = 0
        for idx, line in enumerate(lines, 1):
            stripped = line.strip()
            if in_fence:
                # 在围栏内，寻找与开启围栏字符类型一致的闭合标记（``` 只被 ``` 闭合）
                if stripped.startswith(in_fence * 3):
                    in_fence = None
            else:
                m = re.match(r'^\s*(```+|~~~+)', line)
                if m:
                    in_fence = m.group(1)[0]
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

        # 优先使用 tree-sitter 语法树检查（json/yaml/javascript/css/qss/html/xml/bat；
        # 缺失依赖或语法包时返回 None，自动回退下方传统检查器）。Python 例外：
        # 交给下方 compile()，它比 tree-sitter 更严格，能发现“return/yield 出现
        # 在函数外”“重复参数”等编译期错误，不能被宽松的语法树解析覆盖。
        # markdown 例外：语法树几乎从不报错，仅在它报错时采用，否则仍走传统检查器
        # 以保留“代码围栏未闭合”等提示。
        if fmt not in ('py', 'python'):
            try:
                try:
                    from app.tree_sitter_checker import check_syntax as _ts_check_syntax
                except ImportError:
                    from tree_sitter_checker import check_syntax as _ts_check_syntax
                ts_result = _ts_check_syntax(fmt, content)
            except Exception:
                logging.debug("tree-sitter 检查不可用，回退传统检查器", exc_info=True)
                ts_result = None
            if ts_result is not None:
                # tree-sitter 判定为错误时直接返回；markdown 判定通过时仍走下方
                # 传统检查器（其“代码围栏/标题”等规则比语法树更严格）。
                if ts_result[0] or fmt not in ('md', 'markdown'):
                    return ts_result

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
            # qss 本质是 CSS，复用 CSS 检查
            return checker.check_css_syntax(content)
        elif fmt in ['ini', 'cfg', 'conf']:
            return checker.check_ini_syntax(content)
        elif fmt in ['md', 'markdown']:
            return checker.check_markdown_syntax(content)
        elif fmt in ['py', 'python']:
            return checker.check_python_syntax(content)
        elif fmt in ['js', 'javascript', 'mjs']:
            return checker.check_javascript_syntax(content)
        elif fmt in ['vbs', 'vbscript']:
            return checker.check_vbs_syntax(content)
        elif fmt in ['bat', 'cmd']:
            return checker.check_bat_syntax(content)
        elif fmt in ['zh-cn', 'zh', 'cn', 'chinese']:
            return checker.check_chinese_syntax(content)
        elif fmt in ['en-us', 'en']:
            return checker.check_english_us_syntax(content)
        elif fmt in ['en-uk', 'en-gb', 'english-uk']:
            return checker.check_english_uk_syntax(content)
        elif fmt in ['de-de', 'de', 'german']:
            return checker.check_german_syntax(content)
        elif fmt in ['es-es', 'es', 'spanish']:
            return checker.check_spanish_syntax(content)
        elif fmt in ['pl-pl', 'pl', 'polish']:
            return checker.check_polish_syntax(content)
        elif fmt in ['fi-fi', 'fi', 'finnish']:
            return checker.check_finnish_syntax(content)
        elif fmt in ['docx', 'doc']:
            # Word 文档没有结构语法可校验：错别字/拼写交给 LanguageTool 红线。
            # 这里只做“空文档”这类整篇层面的提醒，保持与其它格式一致的返回类型。
            if not content.strip():
                return False, [_ui_t('syntax_messages', 'empty_document', default='文档内容为空')]
            return True, []
        else:
            # 对于不支持的格式，返回成功（无语法检查）
            return True, [_ui_t('syntax_messages', 'unsupported_format', file_format=file_format,
                                default=f"语法检查: 未支持的文件格式 '{file_format}', 跳过语法检查")]
