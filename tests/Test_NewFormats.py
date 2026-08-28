# -*- coding: utf-8 -*-
"""vbs / bat / 简体中文拼写检查 与 语法高亮 测试。

用法： python tests/Test_NewFormats.py
headless：QT_QPA_PLATFORM=offscreen（脚本内自动设置）
"""

import os
import sys

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.insert(0, SRC)

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QTextDocument, QTextCharFormat

app = QApplication(sys.argv)

from lib_2.syntax_checker import SyntaxChecker  # noqa: E402
from lib_1.syntax_highlighter import SyntaxHighlighter  # noqa: E402
from lib_1.advanced_text_edit import detect_file_type  # noqa: E402

_PASS = 0
_FAIL = 0


def check(name, cond, detail=''):
    global _PASS, _FAIL
    if cond:
        _PASS += 1
        print('  [PASS] %s %s' % (name, detail))
    else:
        _FAIL += 1
        print('  [FAIL] %s %s' % (name, detail))


print('== 1) VBS 语法检查 ==')
ok, msgs = SyntaxChecker.check_vbs_syntax(
    "Dim x\nIf x > 3 Then\n  MsgBox \"hi\"\nEnd If\nFor i = 1 To 10\n  x = x + i\nNext\n")
check('合法 VBS 通过', ok, str(msgs))

ok, msgs = SyntaxChecker.check_vbs_syntax(
    "Sub Foo()\n  If True Then\n    WScript.Echo \"a\"\nEnd Sub\n")
check('缺 End If 被检出', not ok and any('If' in m for m in msgs), str(msgs))

ok, msgs = SyntaxChecker.check_vbs_syntax(
    "Dim x = (1 + 2\n")
check('未闭合括号被检出', not ok and any(('未闭合' in m) or (')' in m) for m in msgs), str(msgs))

ok, msgs = SyntaxChecker.check_vbs_syntax(
    "Dim s = \"It''s ok\"  ' 注释含 ' 引号\n")
check('注释与转义引号不误报', ok, str(msgs))

print('== 2) BAT 语法检查 ==')
ok, msgs = SyntaxChecker.check_bat_syntax(
    "@echo off\nsetlocal\nset NAME=world\necho Hello %NAME%\nif \"%NAME%\"==\"world\" (\n  echo yes\n)\nendlocal\n")
check('合法 BAT 通过', ok, str(msgs))

ok, msgs = SyntaxChecker.check_bat_syntax(
    "echo %NAME\n")
check('未配对 %% 被检出', not ok and any('%' in m for m in msgs), str(msgs))

ok, msgs = SyntaxChecker.check_bat_syntax(
    "if \"a\"==\"a\" (\n  echo ok\n")
check('未闭合括号被检出', not ok and any(('未闭合' in m) or (')' in m) for m in msgs), str(msgs))

print('== 3) 简体中文拼写检查 ==')
ok, msgs = SyntaxChecker.check_chinese_syntax(
    '今天天气很好，因该去公园。\n他说他知到答案。\n')
check('含错别字返回警告', ok and len(msgs) >= 2, str(msgs))
check('警告含正确写法', any('应该' in m for m in msgs), str(msgs))

ok, msgs = SyntaxChecker.check_chinese_syntax('今天天气很好，我们去公园散步。')
check('干净中文无警告', ok and len(msgs) == 0, str(msgs))

print('== 4) 语法高亮（vbs/bat/zh-cn 不崩溃 + 正确着色） ==')

def first_formats(text, fmt):
    doc = QTextDocument(text)
    hl = SyntaxHighlighter(doc, fmt)
    doc.setPlainText(text)  # 触发重新高亮
    app.processEvents()
    out = []
    block = doc.findBlockByNumber(0)
    for fr in block.layout().formats():
        out.append((fr.start, fr.length, fr.format))
    return out

# VBS：关键字/注释/字符串
formats = first_formats("Dim x = 5 ' comment", 'vbs')
check('VBS 高亮产生格式', len(formats) > 0, str(formats[:4]))

# BAT：rem 注释整行灰色
doc = QTextDocument('rem this is a comment\n')
hl = SyntaxHighlighter(doc, 'bat')
doc.setPlainText('rem this is a comment')
app.processEvents()
block = doc.findBlockByNumber(0)
bat_fmts = block.layout().formats()
check('BAT rem 注释整行着色', len(bat_fmts) == 1 and bat_fmts[0].length >= len('rem this is a comment'), str(bat_fmts))

# 中文：错别字红色波浪线（构造时带文本以触发 rehighlight）
doc = QTextDocument('今天因该去')
hl = SyntaxHighlighter(doc, 'zh-cn')
app.processEvents()
block = doc.findBlockByNumber(0)
wave = False
for fr in block.layout().formats():
    if fr.format.underlineStyle() == QTextCharFormat.UnderlineStyle.WaveUnderline:
        wave = True
        break
check('中文错别字红色波浪线', wave, str([(f.start, f.length) for f in block.layout().formats()]))

print('== 5) detect_file_type 中文识别 ==')
check('中文 txt -> zh-cn', detect_file_type('你好世界\n这是中文内容。', 'a.txt') == 'zh-cn')
check('英文 txt -> txt', detect_file_type('hello world', 'a.txt') == 'txt')
check('.py 文件不受影响', detect_file_type('print(1)', 'a.py') == 'py')
check('.md 中文仍为 md', detect_file_type('# 标题\n正文内容。', 'a.md') == 'md')

print('\n结果: %d 通过, %d 失败' % (_PASS, _FAIL))
sys.exit(1 if _FAIL else 0)
