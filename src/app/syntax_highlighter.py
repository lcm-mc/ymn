"""
Copyright (C) LCM_MC (https://github.com/lcm-mc/ https://gitee.com/liu-chimo/) 2022-2026
Copyright (C) Konrad Müller (https://gitee.com/konard_muller) 2025-2026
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

import re
import bisect
import threading
from PySide6.QtCore import QRegularExpression, QMetaObject, Qt
from PySide6.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor, QFont

# 各语言拼写/语法规则表（与 syntax_checker 共用，纯代码无第三方依赖）
try:
    from app.spell_rules import COMPILED as _SPELL_COMPILED
except Exception:
    _SPELL_COMPILED = {}

# ---------------------------------------------------------------------------
# 跨块状态常量
# ---------------------------------------------------------------------------
STATE_NORMAL = 0
STATE_BLOCK_COMMENT = 1     # /* ... */  （C 家族多行注释）
STATE_CODE_FENCE = 2         # Markdown ``` 围栏
STATE_HTML_COMMENT = 3       # <!-- ... -->
STATE_SCRIPT = 4             # <script> ... </script>
STATE_STYLE = 5              # <style> ... </style>
STATE_PY_TRIPLE = 6          # Python 三引号字符串（跨行续态）


def _fmt(fg, bold=False, italic=False, underline=False, bg=None):
    f = QTextCharFormat()
    if fg:
        f.setForeground(QColor(fg))
    if bg:
        f.setBackground(QColor(bg))
    f.setFontWeight(QFont.Weight.Bold if bold else QFont.Weight.Normal)
    f.setFontItalic(italic)
    f.setFontUnderline(underline)
    return f


C_STRING = "#6A8759"     # 引号/字符串 → 绿色
C_KEYWORD = "#CC7832"    # 关键字 → 橙色
C_FUNC = "#C586C0"       # 函数名 → 紫色
C_NUMBER = "#6897BB"
C_TYPE = "#4EC9B0"
C_TAG = "#E8BF6A"
C_ATTR = "#6A8759"
C_PROP = "#9876AA"
C_CONST = "#FFD700"
C_LINK = "#2874A6"
C_COMMENT = "#8E8E8E"    # 注释 → 灰色


class _Ctx:
    """一次 highlightBlock 的扫描上下文。"""
    __slots__ = ('text', 'n', 'i', 'fmt', 'next_state')

    def __init__(self, text, fmt):
        self.text = text
        self.n = len(text)
        self.i = 0
        # fmt: list 长度 n, 元素为 QTextCharFormat 或 None
        self.fmt = fmt
        self.next_state = STATE_NORMAL


def _set(ctx, start, end, fmt):
    start = max(0, start)
    end = min(ctx.n, end)
    for k in range(start, end):
        ctx.fmt[k] = fmt


# ---------------------------------------------------------------------------
# 各语言的符号表
# ---------------------------------------------------------------------------
JS_KEYWORDS = re.compile(
    r'\b(?:let|const|var|function|return|if|else|for|while|do|switch|case|'
    r'default|break|continue|new|delete|typeof|instanceof|in|of|class|extends|'
    r'super|this|try|catch|finally|throw|yield|async|await|static|import|export|'
    r'from|void|null)\b')
JS_TYPES = re.compile(
    r'\b(?:Array|Object|Function|String|Number|Boolean|RegExp|Date|Promise|'
    r'Symbol|Set|Map|WeakSet|WeakMap|Error|JSON|Math|console|window|document|'
    r'parseInt|parseFloat|isNaN|Infinity|NaN|undefined)\b')
JS_CONST = re.compile(r'\b(?:true|false|null)\b')

PY_KEYWORDS = re.compile(
    r'\b(?:def|class|return|if|elif|else|for|while|break|continue|pass|import|'
    r'from|as|with|try|except|except\*|finally|raise|lambda|global|nonlocal|'
    r'yield|assert|del|and|or|not|in|is|async|await|match|case|type)\b')
PY_TYPES = re.compile(
    r'\b(?:str|int|float|bool|bytes|bytearray|complex|list|dict|tuple|set|'
    r'frozenset|range|object|type|Exception|BaseException|ValueError|TypeError|'
    r'KeyError|IndexError|AttributeError|RuntimeError|StopIteration)\b')
PY_CONST = re.compile(r'\b(?:None|True|False)\b')

C_KEYWORDS = re.compile(
    r'\b(?:int|char|float|double|void|long|short|unsigned|signed|struct|union|'
    r'enum|typedef|const|static|extern|inline|register|volatile|return|if|else|'
    r'for|while|do|switch|case|default|break|continue|goto|sizeof|true|false|'
    r'NULL|nullptr|new|delete|class|public|private|protected|virtual|override|'
    r'final|namespace|using|template|typename|this|try|catch|throw|operator|'
    r'friend|explicit|mutable|async|await|std)\b')
C_TYPES = re.compile(
    r'\b(?:string|vector|map|pair|cout|cin|endl|printf|scanf|malloc|free|'
    r'fprintf|sprintf|strlen|memcpy|size_t|bool|auto|decltype)\b')

CSHARP_KEYWORDS = re.compile(
    r'\b(?:public|private|protected|internal|class|struct|interface|enum|'
    r'namespace|using|return|if|else|for|foreach|while|do|switch|case|default|'
    r'break|continue|var|void|int|string|bool|double|float|long|short|byte|'
    r'new|this|base|true|false|null|try|catch|finally|throw|async|await|static|'
    r'readonly|const|virtual|override|abstract|sealed|partial|where|is|as|'
    r'typeof|ref|out|params|delegate|event|lock|sizeof|get|set)\b')
CSHARP_TYPES = re.compile(
    r'\b(?:Console|System|String|Object|Math|Action|Func|IEnumerable|List|'
    r'Dictionary|Task|Exception|void)\b')

SQL_KEYWORDS = re.compile(
    r'\b(?:SELECT|FROM|WHERE|INSERT|INTO|VALUES|UPDATE|SET|DELETE|JOIN|LEFT|'
    r'RIGHT|INNER|OUTER|ON|AS|AND|OR|NOT|IN|LIKE|BETWEEN|NULL|IS|ORDER|BY|'
    r'GROUP|HAVING|LIMIT|OFFSET|UNION|ALL|CREATE|TABLE|DROP|ALTER|ADD|COLUMN|'
    r'INDEX|DISTINCT|COUNT|SUM|AVG|MIN|MAX|IF|ELSE|CASE|WHEN|THEN|END|PRIMARY|'
    r'KEY|FOREIGN|REFERENCES|DEFAULT|BEGIN|COMMIT|ROLLBACK|TRANSACTION)\b',
    re.IGNORECASE)

BASH_KEYWORDS = re.compile(
    r'\b(?:if|then|else|elif|fi|for|while|do|done|case|esac|function|'
    r'select|until|in|export|local|source|return|break|continue|alias|unset|'
    r'readonly|eval|exec|exit|shift|echo|printf|cd|pwd|ls|cp|mv|rm|mkdir|rmdir|'
    r'touch|cat|grep|sed|awk|find|chmod|chown|sudo|tar|gzip|kill|ps|top|df|du|'
    r'which|whereis|yum|apt|pip)\b')

VBS_KEYWORDS = re.compile(
    r'\b(?:Dim|Set|If|Then|Else|ElseIf|End|For|Each|Next|While|Wend|Do|Loop|'
    r'Until|Select|Case|Function|Sub|Call|Exit|On|Error|Resume|Const|ReDim|'
    r'Erase|Class|Property|Get|Let|With|Is|Not|And|Or|Xor|Mod|New|Option|'
    r'Explicit|Public|Private|Global|ByRef|ByVal|Default|To|Step|As|Type|'
    r'Rem|Randomize|Preserve|Nothing|Empty|Null|True|False)\b',
    re.IGNORECASE)
VBS_FUNCS = re.compile(
    r'\b(?:WScript|MsgBox|InputBox|CreateObject|TypeName|UBound|LBound|Array|'
    r'Join|Split|Replace|Left|Right|Mid|Len|Trim|LCase|UCase|Abs|Int|Fix|Rnd|'
    r'Sqr|Sin|Cos|Tan|Atn|Exp|Log|Now|Date|Time|FormatNumber|FormatDateTime|'
    r'IsNull|IsEmpty|IsArray|IsDate|IsNumeric|CStr|CInt|CLng|CSng|CDbl|CBool|'
    r'CCur|Chr|Asc|InStr|InStrRev|StrComp|String|Space|Round|Year|Month|Day|'
    r'Hour|Minute|Second|Weekday|DateAdd|DateDiff|DatePart|DateSerial|'
    r'TimeSerial|DateValue|TimeValue|Eval|Execute|ExecuteGlobal|GetRef|'
    r'ScriptEngine|CreateObject|GetObject|IsObject|VarType|Hex|Oct|Fix|'
    r'Filter|Join|Split|Replace)\b',
    re.IGNORECASE)
VBS_CONST = re.compile(r'\b(?:vbCrLf|vbTab|vbNewLine|vbNullString|vbOKOnly|'
                       r'vbOKCancel|vbYesNo|vbInformation|vbExclamation|'
                       r'vbCritical|vbQuestion|vbYes|vbNo|vbOK|vbCancel|'
                       r'vbAbort|vbRetry|vbIgnore)\b', re.IGNORECASE)

BAT_KEYWORDS = re.compile(
    r'\b(?:echo|off|on|if|else|for|in|do|goto|call|set|setlocal|endlocal|rem|'
    r'exit|pause|start|title|color|mode|choice|errorlevel|shift|pushd|popd|'
    r'md|mkdir|rd|rmdir|del|erase|copy|xcopy|move|ren|rename|type|find|'
    r'findstr|sort|more|attrib|dir|cls|ver|date|time|path|prompt|assoc|ftype|'
    r'where|tree|fc|comp|replace|vol|label|format|reg|sc|tasklist|taskkill|'
    r'mshta|powershell|cscript|wscript|defined|exist|not|equ|neq|lss|leq|'
    r'gtr|geq|goto|eof)\b', re.IGNORECASE)


# ---------------------------------------------------------------------------
# 预编译正则（模块级只编译一次，避免在每次 highlightBlock 中重复 re.compile）
# ---------------------------------------------------------------------------
_RE_TAG_NAME = re.compile(r'</?[a-zA-Z][\w.\-]*')
_RE_ATTR_NAME = re.compile(r'[a-zA-Z_:][\w.\-:]*(?=\s*=)')
_RE_QUOTED_VALUE = re.compile(r'"[^"]*"|\'[^\']*\'')

_RE_C_NUMBER = re.compile(r'\b[0-9][0-9_]*(\.[0-9_]+)?([eE][+-]?[0-9]+)?\b')

_RE_CSS_PROP = re.compile(r'[a-zA-Z_-][\w-]*(?=\s*:)')
_RE_HEX_COLOR = re.compile(r'#[0-9a-fA-F]{3,8}\b')
_RE_CSS_NUMBER = re.compile(r'\b[0-9]+(?:px|em|rem|%|pt|vh|vw|s)?\b')
_RE_CSS_SELECTOR = re.compile(r'[a-zA-Z_-][\w-]*(?=\s*\{)')

_RE_BOOL_NULL = re.compile(r'\b(?:true|false|null)\b')
_RE_JSON_KEY = re.compile(r'"[^"]*"\s*(?=:)')
_RE_DOUBLE_STR = re.compile(r'"(?:[^"\\]|\\.)*"')
_RE_JSON_NUMBER = re.compile(r'-?\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\b')

_RE_YAML_BOOL = re.compile(r'\b(?:true|false|True|False|TRUE|FALSE|null)\b')
_RE_YAML_KEY = re.compile(r'^\s*[a-zA-Z_][\w.\-]*(?=\s*:)')
_RE_YAML_LINE_STR = re.compile(r"^\s*'[^']*'|^\s*\"[^\"]*\"")
_RE_QUOTED_STR = re.compile(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'')
_RE_YAML_NUMBER = re.compile(r'-?\b\d+(?:\.\d+)?\b')

_RE_AT_RULE = re.compile(r'@[a-zA-Z_\-]+')
_RE_CSS_NUMBER2 = re.compile(r'\b\d+(?:\.\d+)?(?:px|em|rem|%|pt|vh|vw)?\b')
_RE_IMPORTANT = re.compile(r'\b(?:!important)\b')
_RE_CSS_SELECTOR2 = re.compile(r'[a-zA-Z_-][\w-]*(?=\s+{)')
_RE_qss_CLASS = re.compile(r'Q[A-Za-z][\w]*')

_RE_INI_KEY = re.compile(r'^[a-zA-Z0-9_.\-]+\s*(?==)')
_RE_INI_SECTION = re.compile(r'^\[[^\]]*\]')

_RE_LOG_LEVEL = re.compile(r'\b(?:TRACE|DEBUG|INFO|WARN|WARNING|ERROR|FATAL|SEVERE)\b')
_RE_LOG_TIMESTAMP = re.compile(r'\b\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}(?:,\d+)?\b')
_RE_HEX_NUMBER = re.compile(r'\b0x[0-9a-fA-F]+\b')

_RE_SQL_STR = re.compile(r"'[^']*'|\"[^\"]*\"")
_RE_INT = re.compile(r'-?\b\d+\b')

_RE_DECORATOR = re.compile(r'@[a-zA-Z_]\w*')
# Python 函数定义名：def/async def 后的标识符
_RE_PY_DEF = re.compile(r'(?i)\b(?:def|async\s+def)\s+([a-zA-Z_]\w*)\s*\(')
# Python 函数调用：标识符紧接左括号（关键字/内置会在其后再覆盖优先级）
_RE_PY_CALL = re.compile(r'(?<![\w.])[a-zA-Z_]\w*(?=\s*\()')
_RE_PY_NUMBER = re.compile(r'-?\b\d[\d_]*(\.[\d_]+)?\b')
_RE_JS_NUMBER = re.compile(r'-?\b\d[\d_]*(\.\d+)?\b')
_RE_C_INT_FLOAT = re.compile(r'-?\b\d+(?:\.\d+)?\b')

# Python 字符串前缀（r/b/u/f 及组合，如 rf / br / fr）
_RE_PY_STR_PREFIX = re.compile(r'(?i)([rubf]{1,2})?(?<!\w)(?=\s*")')
_RE_MD_HEADING = re.compile(r'^\s{0,3}#{1,6}\s?[^\n]*')
_RE_MD_LINK = re.compile(r'\[[^\]]*\]\([^)]*\)')
_RE_MD_BOLD = re.compile(r'\*\*[^*]+\*\*|__[^_]+__')
_RE_MD_ITALIC = re.compile(r'(?<![\*\w])\*[^*\n]+\*(?![\*\w])')
_RE_MD_QUOTE = re.compile(r'^\s*>[^\n]*')
_RE_MD_LIST = re.compile(r'^\s{0,3}([-+*]|\d+[.)])\s')

# 中文文本高亮
_RE_ZH_QUOTE = re.compile(r'“[^”]*”|‘[^’]*’|「[^」]*」|『[^』]*』|《[^》]*》')
_RE_ZH_URL = re.compile(r'https?://[^\s，。；、！？）】」』》]+|www\.[^\s，。；、！？）】」』》]+')
# 注意：中文没有 \b 词边界（汉字属于 \w），原 r'\b\d[\d,\.]*...\b' 会让
# 紧邻汉字的数字整体匹配失败（例如「共3个」中的 3 不被高亮）。
# 这里改用汉字/字母/数字的显式负向断言界定边界。
_RE_ZH_NUMBER = re.compile(
    r'(?<![0-9A-Za-z\u4e00-\u9fff])[0-9][\d,]*(?:\.[\d]+)?'
    r'(?:万|亿|％|%|元|年|月|日|时|分|秒)?'
    r'(?![0-9A-Za-z\u4e00-\u9fff])')
_RE_ZH_EMAIL = re.compile(r'[\w.\-]+@[\w\-]+(?:\.[\w\-]+)+')



# ---------------------------------------------------------------------------
# Python 字符串/前缀匹配辅助
# ---------------------------------------------------------------------------

def _match_python_string_at(text, i, n):
    """
    在 text[i] 处匹配一个 Python 字符串（可带 r/b/u/f 前缀，可含三引号）。
    返回 (start, end, delim, next_state) 或 None：
      - delim: 定界符，如 "'''" 或 '"'；
      - next_state: 若为未闭合三引号则返回 STATE_PY_TRIPLE，否则返回 None。
    """
    # 该位置前一个字符为标识符字符（字母/数字/下划线）时，多半是属性访问而非字符串开头。
    # 但 r/b/u/f 前缀字母紧跟引号是合法的字符串开头（见下方前缀回退逻辑）。
    # 定位真正的引号字符位置：i 处可能是引号，也可能是前缀字母（紧跟引号）
    iq = i
    if i < n and text[i] in ('"', "'"):
        iq = i
    elif i + 1 < n and text[i] in 'rRbBuUfF' and text[i + 1] in ('"', "'"):
        iq = i + 1
    else:
        return None
    q = text[iq]
    triple = (iq + 3 <= n) and (text[iq:iq + 3] == q * 3)
    delim = (q * 3) if triple else q
    start = i
    k = iq + (3 if triple else 1)
    while k < n:
        if text[k] == '\\':
            k += 2
            continue
        if triple:
            if text.startswith(delim, k):
                return (start, k + 3, delim, None)
            k += 1
        else:
            if text[k] == q:
                return (start, k + 1, delim, None)
            k += 1
    if triple:
        return (start, n, delim, STATE_PY_TRIPLE)
    return (start, n, delim, None)


class SyntaxHighlighter(QSyntaxHighlighter):
    """
    通用语法高亮器。

    采用逐字符状态机扫描，正确处理：
      - 字符串（含转义）与注释，注释内/字符串内不误判后续关键字；
      - 跨块状态：块注释、Markdown 围栏代码块、HTML <script>/<style> 与注释；
      - 高亮优先级：注释/字符串 > 关键字/类型/常量 > 标记（不会被后规则覆盖）。
    """

    def __init__(self, parent=None, file_format='text'):
        super().__init__(parent)
        self.file_format = (file_format or 'text').lower()

        self.comment = _fmt(C_COMMENT, italic=True)
        self.string = _fmt(C_STRING)
        self.keyword = _fmt(C_KEYWORD, bold=True)
        self.func = _fmt(C_FUNC)
        self.type = _fmt(C_TYPE, bold=True)
        self.number = _fmt(C_NUMBER)
        self.tag = _fmt(C_TAG, bold=True)
        self.attr = _fmt(C_ATTR)
        self.prop = _fmt(C_PROP)
        self.const = _fmt(C_CONST, bold=True)
        self.header = _fmt(C_KEYWORD, bold=True)
        self.link = _fmt(C_LINK, underline=True)
        self.quote = _fmt(C_COMMENT, italic=True)
        self.code = _fmt(C_NUMBER, bg="#101418")
        self.italic = _fmt(C_PROP, italic=True)
        self.bold = _fmt(C_NUMBER, bold=True)
        # 拼写错误/错别字：红色 + 波浪下划线
        self.misspell = QTextCharFormat()
        self.misspell.setForeground(QColor("#E53935"))
        self.misspell.setUnderlineStyle(QTextCharFormat.UnderlineStyle.WaveUnderline)
        self.misspell.setUnderlineColor(QColor("#E53935"))
        # 异步 LanguageTool(LT) 提供的外部绝对范围（整文档位置），供叠加红色波浪线
        self._lt_ranges: list = []
        # 与 _lt_ranges 对应的起点表与最长长度（供 _apply_lt_overlay 二分定位）
        self._lt_starts: list = []
        self._lt_max_len: int = 0
        # 保护 _lt_ranges/_lt_starts/_lt_max_len 的读写（set_lt_ranges 可能异步调用）
        self._lt_lock = threading.Lock()
        # 块号 → 码点偏移缓存（见 _codepoint_block_offset）
        self._block_cp_offsets = None

    def set_lt_ranges(self, ranges):
        """设置为文档绝对字符位置的 LT 问题范围列表 [(abs_start, abs_length), ...]。"""
        with self._lt_lock:
            if not ranges:
                self._lt_ranges = []
                self._lt_starts = []
                self._lt_max_len = 0
            else:
                # 过滤非法并按起点排序（供 _apply_lt_overlay 二分定位使用）
                cleaned = sorted(((int(s), max(1, int(l))) for s, l in ranges
                                  if int(s) >= 0 and int(l) > 0),
                                 key=lambda p: p[0])
                self._lt_ranges = cleaned
                self._lt_starts = [s for s, _ in cleaned]
                self._lt_max_len = max((l for _, l in cleaned), default=0)
            # 块号 → 码点偏移映射失效，下次高亮重建
            self._block_cp_offsets = None
        # 触发整份重高亮（QueuedConnection：跨线程也回到 GUI 线程执行，避免跨线程
        # 直接调用 rehighlight() 这种 QWidget 操作）
        try:
            QMetaObject.invokeMethod(self, 'rehighlight', Qt.ConnectionType.QueuedConnection)
        except Exception:
            pass

    def _codepoint_block_offset(self):
        """返回当前块的码点基准偏移（把 UTF-16 的 block.position() 换算为码点）。

        LT 范围按 Python 字符串码点计，而 QTextBlock.position() 按 UTF-16 码元计；
        文档含 emoji 等非 BMP 字符时两者不一致会导致红线错位。这里一次性构建
        「块号 → 码点偏移」映射（set_lt_ranges 时失效重建），实现 O(1) 查询。
        """
        if self._block_cp_offsets is None:
            doc = self.document()
            offsets = {}
            off = 0
            block = doc.firstBlock()
            while block.isValid():
                offsets[block.blockNumber()] = off
                off += len(block.text()) + 1  # 块文本码点数 + 换行分隔符
                block = block.next()
            self._block_cp_offsets = offsets
        return self._block_cp_offsets.get(self.currentBlock().blockNumber(),
                                          self.currentBlock().position())

    # ==================================================================
    # 公共虚函数：QSyntaxHighlighter 主入口
    # ==================================================================
    def highlightBlock(self, text):
        ctx = _Ctx(text, [None] * len(text))
        # LT 红线覆盖所需的码点基准在 _apply_lt_overlay 内换算（含非 BMP 字符时
        # UTF-16 与码点偏移不一致，见 _codepoint_block_offset）。
        base_abs = self.currentBlock().position()
        self._scan(ctx, self.previousBlockState())
        # 关键字/数字二遍扫描（仅作用于未着色的区间）
        self._apply_keywords(ctx)
        # 外部异步提供的 LanguageTool 文法/拼写范围 → 红色波浪线（叠加在任何配色上）
        self._apply_lt_overlay(ctx, base_abs)
        # 写回
        i = 0
        while i < ctx.n:
            f = ctx.fmt[i]
            if f is None:
                i += 1
                continue
            j = i + 1
            while j < ctx.n and ctx.fmt[j] == f:
                j += 1
            self.setFormat(i, j - i, f)
            i = j
        self.setCurrentBlockState(ctx.next_state)

    def _apply_lt_overlay(self, ctx, base_abs):
        """把 LT 结果里的绝对范围映射成本块局部区间，覆盖式标为红色波浪线。

        性能：LT 范围列表可能很长（最多 limit 条），而 highlightBlock 会逐块
        调用；若每块都线性遍历所有范围，整体退化为 O(块数 × 范围数)。范围按
        起点升序排列后用 bisect 定位第一个可能与本块相交的范围，只遍历真正
        相交的部分。
        """
        # 快照共享状态（持锁），避免与 set_lt_ranges 的异步写入竞争
        with self._lt_lock:
            ranges = list(getattr(self, '_lt_ranges', None) or ())
            starts = list(getattr(self, '_lt_starts', None) or ()) if getattr(self, '_lt_starts', None) else None
            max_len = getattr(self, '_lt_max_len', 0)
        if not ranges:
            return
        n = ctx.n
        if n <= 0:
            return
        # 码点基准：QTextBlock.position() 是 UTF-16 偏移，需换算成码点偏移
        base_abs = self._codepoint_block_offset()
        block_end = base_abs + n
        # 需要块局部写入的区间
        local = []
        # 起点升序：候选范围必须满足 start < block_end 且 start + len > base_abs
        # （后者由 start > base_abs - max_len 保证）。二分得到上界后只回溯
        # 一个由最长范围决定的窗口，避免对每块遍历全部范围。
        hi = len(ranges) if starts is None else bisect.bisect_left(starts, block_end)
        if starts is None:
            lo = 0
        else:
            lo = bisect.bisect_right(starts, base_abs - max_len) if max_len else hi
        for i in range(lo, hi):
            astart, alen = ranges[i]
            aend = astart + alen
            if aend <= base_abs or astart >= block_end:
                continue
            s = max(astart, base_abs) - base_abs
            e = min(aend, block_end) - base_abs
            if e > s:
                local.append((s, e))
        if not local:
            return
        # 合并相邻
        local.sort()
        merged = []
        for s, e in local:
            if merged and s <= merged[-1][1]:
                merged[-1] = (merged[-1][0], max(merged[-1][1], e))
            else:
                merged.append((s, e))
        mfmt = self.misspell
        for s, e in merged:
            for k in range(s, e):
                ctx.fmt[k] = mfmt

    # ==================================================================
    # 扫描入口
    # ==================================================================
    def _scan(self, ctx, prev):
        text = ctx.text
        fmt = self.file_format

        if prev == STATE_BLOCK_COMMENT:
            self._scan_continuation_block_comment(ctx)
            return
        if prev == STATE_CODE_FENCE:
            self._scan_continuation_fence(ctx)
            return
        if prev == STATE_HTML_COMMENT:
            self._scan_continuation_html_comment(ctx)
            return
        if prev == STATE_SCRIPT:
            self._scan_continuation_container(ctx, 'script', STATE_SCRIPT)
            return
        if prev == STATE_STYLE:
            self._scan_continuation_container(ctx, 'style', STATE_STYLE)
            return
        if prev == STATE_PY_TRIPLE:
            self._scan_continuation_py_triple(ctx)
            return

        # 普通行：从 0 开始扫描
        self._scan_normal(ctx)

    # ---- 跨块续态 ----
    def _scan_continuation_block_comment(self, ctx):
        """C 家族多行注释续态（Python 三引号改用 STATE_PY_TRIPLE）。"""
        text = ctx.text
        end = text.find('*/')
        if end >= 0:
            _set(ctx, 0, end + 2, self.comment)
            ctx.i = end + 2
            ctx.next_state = STATE_NORMAL
            self._scan_normal(ctx)   # 继续扫描该行剩余部分
        else:
            _set(ctx, 0, ctx.n, self.comment)
            ctx.next_state = STATE_BLOCK_COMMENT

    def _scan_continuation_py_triple(self, ctx):
        """Python 三引号字符串续态：找到同种定界符后恢复普通扫描。"""
        text = ctx.text
        delim = getattr(self, '_py_triple_delim', '"""')
        end = text.find(delim)
        if end >= 0:
            _set(ctx, 0, end + 3, self.string)
            ctx.i = end + 3
            ctx.next_state = STATE_NORMAL
            self._scan_normal(ctx)
        else:
            _set(ctx, 0, ctx.n, self.string)
            ctx.next_state = STATE_PY_TRIPLE

    def _scan_continuation_fence(self, ctx):
        text = ctx.text
        end = text.find('```')
        if end >= 0:
            _set(ctx, 0, end + 3, self.code)
            ctx.i = end + 3
            ctx.next_state = STATE_NORMAL
            self._scan_normal(ctx)
        else:
            _set(ctx, 0, ctx.n, self.code)
            ctx.next_state = STATE_CODE_FENCE

    def _scan_continuation_html_comment(self, ctx):
        text = ctx.text
        end = text.find('-->')
        if end >= 0:
            _set(ctx, 0, end + 3, self.comment)
            ctx.i = end + 3
            ctx.next_state = STATE_NORMAL
            self._scan_normal(ctx)
        else:
            _set(ctx, 0, ctx.n, self.comment)
            ctx.next_state = STATE_HTML_COMMENT

    def _scan_continuation_container(self, ctx, closing_tag, next_state):
        """处理 <script>/<style> 跨行续态：找到 </tag> 后恢复普通扫描。"""
        text = ctx.text
        low = text.lower()
        idx = low.find('</' + closing_tag)
        if idx >= 0:
            # 前半部分是语言内容
            if closing_tag == 'script':
                self._scan_c_like(ctx, 0, idx, JS_KEYWORDS, JS_TYPES, JS_CONST)
            else:
                self._scan_css(ctx, 0, idx)
            _set(ctx, idx, ctx.n, self.tag)
            ctx.i = ctx.n
            ctx.next_state = STATE_NORMAL
        else:
            if closing_tag == 'script':
                self._scan_c_like(ctx, 0, ctx.n, JS_KEYWORDS, JS_TYPES, JS_CONST)
            else:
                self._scan_css(ctx, 0, ctx.n)
            ctx.next_state = next_state

    # ---- 普通行 ----
    def _scan_normal(self, ctx):
        text = ctx.text
        fmt = self.file_format
        n = ctx.n
        i = ctx.i
        while i < n:
            ch = text[i]
            # HTML
            if fmt in ('html', 'htm'):
                r = self._parse_html_at(ctx, i)
                if r:
                    i = r
                    continue
                i += 1
                continue
            # Markdown 围栏
            if fmt in ('md', 'markdown'):
                r = self._parse_md_at(ctx, i)
                if r:
                    i = r
                    continue
                i += 1
                continue
            # 语言相关
            r = self._parse_lang_at(ctx, i)
            if r:
                i = r
                continue
            i += 1
        ctx.i = i

    # ==================================================================
    # 各类单步解析（返回推进到的下标；无匹配返回 0）
    # ==================================================================
    def _parse_html_at(self, ctx, i):
        text = ctx.text
        n = ctx.n
        if text[i] == '<':
            # 注释
            if text.startswith('<!--', i):
                end = text.find('-->', i + 4)
                if end >= 0:
                    _set(ctx, i, end + 3, self.comment)
                    return end + 3
                _set(ctx, i, n, self.comment)
                ctx.next_state = STATE_HTML_COMMENT
                return n
            low = text.lower()
            # <script>
            if low.startswith('<script', i):
                close = low.find('</script', i)
                if close >= 0:
                    gt = text.find('>', i)
                    if gt < 0 or gt >= close:
                        gt = i - 1  # 开标签无结束符，退化处理
                    self._emit_tag(ctx, i, gt + 1)
                    # 内容区间 [gt+1, close) 用 JS 高亮（原实现错扫闭合标签段）
                    self._scan_c_like(ctx, gt + 1, close, JS_KEYWORDS, JS_TYPES, JS_CONST)
                    close_gt = text.find('>', close)
                    close_end = close_gt + 1 if close_gt >= 0 else n
                    self._emit_tag(ctx, close, close_end)
                    return close_end
                self._emit_tag(ctx, i, n)
                ctx.next_state = STATE_SCRIPT
                return n
            # <style>
            if low.startswith('<style', i):
                close = low.find('</style', i)
                if close >= 0:
                    gt = text.find('>', i)
                    if gt < 0 or gt >= close:
                        gt = i - 1  # 开标签无结束符，退化处理
                    self._emit_tag(ctx, i, gt + 1)
                    # 内容区间 [gt+1, close) 用 CSS 高亮（原实现错扫闭合标签段）
                    self._scan_css(ctx, gt + 1, close)
                    close_gt = text.find('>', close)
                    close_end = close_gt + 1 if close_gt >= 0 else n
                    self._emit_tag(ctx, close, close_end)
                    return close_end
                self._emit_tag(ctx, i, n)
                ctx.next_state = STATE_STYLE
                return n
            # 普通标签
            end = text.find('>', i)
            if end >= 0:
                self._emit_tag(ctx, i, end + 1)
                return end + 1
            self._emit_tag(ctx, i, n)
            return n
        return 0

    def _emit_tag(self, ctx, s, e):
        """给 [s,e) 标签段着色：标签名 / 属性 / 属性值。"""
        text = ctx.text
        m = _RE_TAG_NAME.match(text, s, e)
        if m:
            _set(ctx, m.start(), m.end(), self.tag)
        # 属性名
        i = s
        while i < e:
            m = _RE_ATTR_NAME.search(text, i, e)
            if not m:
                break
            _set(ctx, m.start(), m.end(), self.attr)
            # 属性值：跳过空格和 = 之后用引号匹配值
            val_start = m.end()
            while val_start < e and text[val_start] in ' \t=':
                val_start += 1
            v = _RE_QUOTED_VALUE.match(text, val_start, e)
            if v:
                _set(ctx, v.start(), v.end(), self.string)
                i = v.end()
            else:
                i = val_start

    def _parse_md_at(self, ctx, i):
        text = ctx.text
        n = ctx.n
        if text[i] == '`':
            # 先判断是否为三反引号围栏（```），再处理行内代码
            if text.startswith('```', i):
                _set(ctx, i, n, self.code)
                ctx.next_state = STATE_CODE_FENCE
                return n
            # 行内代码：寻找配对反引号
            end = text.find('`', i + 1)
            if end >= 0 and '\n' not in text[i + 1:end]:
                _set(ctx, i, end + 1, self.code)
                return end + 1
            # 单个未闭合反引号：仅着色自身，不吞掉后续行
            _set(ctx, i, i + 1, self.code)
            return i + 1
        return 0

    def _parse_lang_at(self, ctx, i):
        text = ctx.text
        n = ctx.n
        fmt = self.file_format
        ch = text[i]

        # C 家族块注释
        if fmt in ('c', 'cpp', 'cxx', 'java', 'csharp', 'cs') and text.startswith('/*', i):
            end = text.find('*/', i + 2)
            if end >= 0:
                _set(ctx, i, end + 2, self.comment)
                return end + 2
            _set(ctx, i, n, self.comment)
            ctx.next_state = STATE_BLOCK_COMMENT
            return n

        # ---- Python 专用 ----
        if fmt in ('python', 'py'):
            if ch == '#':
                _set(ctx, i, n, self.comment)
                return n
            m = _match_python_string_at(text, i, n)
            if m is not None:
                s, e, delim, state = m
                _set(ctx, s, e, self.string)
                if state == STATE_PY_TRIPLE:
                    # 记录定界符并进入跨行续态（本行余下内容全部视为字符串）
                    self._py_triple_delim = delim
                    ctx.next_state = STATE_PY_TRIPLE
                    return n
                return e
            return 0

        # 通用字符串（C 家族 / JS 双/单引号）
        if fmt in ('c', 'cpp', 'cxx', 'java', 'csharp', 'cs', 'javascript', 'js') and ch in ('"', "'"):
            e = i + 1
            while e < n:
                if text[e] == '\\' and e + 1 < n:
                    e += 2
                    continue
                if text[e] == ch:
                    break
                e += 1
            if e < n:
                _set(ctx, i, e + 1, self.string)
                return e + 1
            _set(ctx, i, n, self.string)
            ctx.i = n
            return n
        # JS 模板字符串（反引号）
        if fmt in ('javascript', 'js') and ch == '`':
            end = text.find('`', i + 1)
            if end >= 0:
                _set(ctx, i, end + 1, self.string)
                return end + 1
            _set(ctx, i, n, self.string)
            ctx.i = n
            return n

        # 单行注释（C/JS）
        if fmt in ('c', 'cpp', 'cxx', 'java', 'csharp', 'cs', 'javascript', 'js') and text.startswith('//', i):
            _set(ctx, i, n, self.comment)
            return n
        # ---- VBScript 专用 ----
        if fmt in ('vbs', 'vbscript'):
            if ch == "'":
                _set(ctx, i, n, self.comment)
                return n
            if ch == '"':
                # VBS 字符串："" 为转义引号
                e = i + 1
                while e < n:
                    if text[e] == '"':
                        if e + 1 < n and text[e + 1] == '"':
                            e += 2
                            continue
                        break
                    e += 1
                if e < n:
                    _set(ctx, i, e + 1, self.string)
                    return e + 1
                _set(ctx, i, n, self.string)
                ctx.i = n
                return n
            return 0
        # ---- 批处理 (bat/cmd) 专用 ----
        if fmt in ('bat', 'cmd'):
            # 行首注释：rem 或 ::
            if i == 0:
                if text.lstrip().startswith('::'):
                    _set(ctx, 0, n, self.comment)
                    return n
                if re.match(r'\s*rem\b', text, re.IGNORECASE):
                    _set(ctx, 0, n, self.comment)
                    return n
            if ch == '%':
                # %var% 变量
                end = text.find('%', i + 1)
                if end > i + 1:
                    _set(ctx, i, end + 1, self.const)
                    return end + 1
                return i + 1
            if ch == '"':
                end = text.find('"', i + 1)
                if end >= 0:
                    _set(ctx, i, end + 1, self.string)
                    return end + 1
                _set(ctx, i, n, self.string)
                ctx.i = n
                return n
            return 0
        if fmt == 'sh' and text[i] == '#':
            _set(ctx, i, n, self.comment)
            return n
        if fmt == 'sql' and text.startswith('--', i):
            _set(ctx, i, n, self.comment)
            return n
        if fmt == 'sh' and text[i] == '$':
            # 变量
            end = i + 1
            while end < n and (text[end].isalnum() or text[end] in '_{}'):
                end += 1
            _set(ctx, i, end, self.const)
            return end
        return 0

    # ==================================================================
    # 关键字/数字着色（在字符串与注释识别后处理，避免误着色）
    # ==================================================================
    def _scan_c_like(self, ctx, s, e, kw, types, consts):
        text = ctx.text
        seg = text[s:e]
        base = s
        # 数字
        for m in _RE_C_NUMBER.finditer(seg):
            _set(ctx, base + m.start(), base + m.end(), self.number)
        # 关键字
        for m in kw.finditer(seg):
            _set(ctx, base + m.start(), base + m.end(), self.keyword)
        # 类型
        for m in types.finditer(seg):
            _set(ctx, base + m.start(), base + m.end(), self.type)
        # 常量
        for m in consts.finditer(seg):
            _set(ctx, base + m.start(), base + m.end(), self.const)

    def _scan_css(self, ctx, s, e):
        text = ctx.text
        seg = text[s:e]
        base = s
        for m in _RE_CSS_PROP.finditer(seg):
            _set(ctx, base + m.start(), base + m.end(), self.prop)
        for m in _RE_HEX_COLOR.finditer(seg):
            _set(ctx, base + m.start(), base + m.end(), self.number)
        for m in _RE_CSS_NUMBER.finditer(seg):
            _set(ctx, base + m.start(), base + m.end(), self.number)
        for m in _RE_CSS_SELECTOR.finditer(seg):
            _set(ctx, base + m.start(), base + m.end(), self.tag)

    # -------------------------------------------------------
    # 每种格式的简单行规则（JSON/YAML/XML/CSS/INI/LOG/MD/SQL/BASH/纯语言关键字）
    # -------------------------------------------------------
    def _apply_keywords(self, ctx):
        """在状态机扫描后，对未着色的区间再施加关键字/数字着色。"""
        fmt = self.file_format

        if fmt in ('json',):
            self._kw_pass(ctx, [_RE_BOOL_NULL], self.keyword)
            self._kw_pass(ctx, [_RE_JSON_KEY], self.prop)   # 键名
            self._kw_pass(ctx, [_RE_DOUBLE_STR], self.string)  # 字符串值
            self._kw_pass(ctx, [_RE_JSON_NUMBER], self.number)
        elif fmt == 'yaml' or fmt == 'yml':
            self._kw_pass(ctx, [_RE_YAML_BOOL], self.keyword)
            self._kw_pass(ctx, [_RE_YAML_KEY], self.prop)
            self._kw_pass(ctx, [_RE_YAML_LINE_STR], self.string)
            self._kw_pass(ctx, [_RE_QUOTED_STR], self.string)
            self._kw_pass(ctx, [_RE_YAML_NUMBER], self.number)
        elif fmt == 'xml':
            pass  # 已由状态机处理
        elif fmt == 'css':
            self._kw_pass(ctx, [_RE_AT_RULE], self.keyword)
            self._kw_pass(ctx, [_RE_HEX_COLOR], self.number)
            self._kw_pass(ctx, [_RE_CSS_NUMBER2], self.number)
            self._kw_pass(ctx, [_RE_IMPORTANT], self.keyword)
            self._kw_pass(ctx, [_RE_CSS_SELECTOR2], self.prop)
        elif fmt == 'qss':
            self._kw_pass(ctx, [_RE_qss_CLASS], self.type)
        elif fmt in ('md', 'markdown'):
            self._markdown_pass(ctx)
        elif fmt == 'ini':
            self._kw_pass(ctx, [_RE_INI_KEY], self.prop)
            self._kw_pass(ctx, [_RE_INI_SECTION], self.keyword)
        elif fmt == 'log':
            self._kw_pass(ctx, [_RE_LOG_LEVEL], self.keyword)
            self._kw_pass(ctx, [_RE_LOG_TIMESTAMP], self.number)
            self._kw_pass(ctx, [_RE_HEX_NUMBER], self.type)
        elif fmt == 'sql':
            self._kw_pass(ctx, [SQL_KEYWORDS], self.keyword)
            self._kw_pass(ctx, [_RE_SQL_STR], self.string)
        elif fmt == 'sh':
            self._kw_pass(ctx, [BASH_KEYWORDS], self.keyword)
            self._kw_pass(ctx, [_RE_QUOTED_STR], self.string)
            self._kw_pass(ctx, [_RE_INT], self.number)
        elif fmt in ('python', 'py'):
            self._kw_pass(ctx, [PY_KEYWORDS], self.keyword)
            self._kw_pass(ctx, [PY_TYPES], self.type)
            self._kw_pass(ctx, [PY_CONST], self.const)
            self._kw_pass(ctx, [_RE_DECORATOR], self.type)
            self._kw_pass(ctx, [_RE_PY_NUMBER], self.number)
            # 函数：内置/调用与 def 定义 → 紫色
            self._apply_python_functions(ctx)
        elif fmt in ('javascript', 'js'):
            self._kw_pass(ctx, [JS_KEYWORDS], self.keyword)
            self._kw_pass(ctx, [JS_TYPES], self.type)
            self._kw_pass(ctx, [JS_CONST], self.const)
            self._kw_pass(ctx, [_RE_JS_NUMBER], self.number)
        elif fmt in ('c', 'cpp', 'cxx', 'java'):
            self._kw_pass(ctx, [C_KEYWORDS], self.keyword)
            self._kw_pass(ctx, [C_TYPES], self.type)
            self._kw_pass(ctx, [_RE_C_INT_FLOAT], self.number)
        elif fmt in ('csharp', 'cs'):
            self._kw_pass(ctx, [CSHARP_KEYWORDS], self.keyword)
            self._kw_pass(ctx, [CSHARP_TYPES], self.type)
            self._kw_pass(ctx, [_RE_C_INT_FLOAT], self.number)
        elif fmt in ('vbs', 'vbscript'):
            self._kw_pass(ctx, [VBS_KEYWORDS], self.keyword)
            self._kw_pass(ctx, [VBS_FUNCS], self.func)
            self._kw_pass(ctx, [VBS_CONST], self.const)
            self._kw_pass(ctx, [_RE_C_INT_FLOAT], self.number)
        elif fmt in ('bat', 'cmd'):
            self._kw_pass(ctx, [BAT_KEYWORDS], self.keyword)
            self._kw_pass(ctx, [_RE_C_INT_FLOAT], self.number)
        elif fmt in ('zh-cn', 'zh', 'cn'):
            self._zh_pass(ctx)
        elif fmt in ('en-us', 'en-uk', 'en', 'en-gb', 'de-de', 'de', 'es-es', 'es',
                     'pl-pl', 'pl', 'fi-fi', 'fi'):
            self._lang_text_pass(ctx, fmt)
        else:
            pass

    def _kw_pass(self, ctx, patterns, fmt):
        """只对未着色区间施加关键字格式（不改写已着色的字符串/注释/代码）。

        性能：原实现对每个匹配都做 `all(ctx.fmt[k] is None for k in range(s, e))`
        的逐字符检查，整行文本会退化为 O(n²)（例如中英混排的长行）。这里改为
        先扫描出未被占用的连续区间，再对每个匹配用二分查找 O(log k) 判断是否
        完全落在空闲区间内；同时用一次逐字符遍历收集「已占用索引」，避免为
        每个匹配重复扫描。
        """
        text = ctx.text
        if not text:
            return
        fmt_arr = ctx.fmt
        # 收集已被占用的索引（字符串/注释/前一轮关键字已着色的位置）
        busy = [k for k, f in enumerate(fmt_arr) if f is not None]
        for pat in patterns:
            for m in pat.finditer(text):
                s, e = m.span()
                if e <= s:
                    continue
                if not busy:
                    _set(ctx, s, e, fmt)
                    continue
                # busy 已升序；用二分找到 >= s 的第一个占用位
                idx = bisect.bisect_left(busy, s)
                # 若该占用位 < e，说明区间内存在已被着色的字符 → 跳过
                if idx < len(busy) and busy[idx] < e:
                    continue
                _set(ctx, s, e, fmt)

    def _markdown_pass(self, ctx):
        text = ctx.text
        # 标题（行首）
        for m in _RE_MD_HEADING.finditer(text):
            self._kw_pass_abs(ctx, m.start(), m.end(), self.header)
        # 链接
        for m in _RE_MD_LINK.finditer(text):
            self._kw_pass_abs(ctx, m.start(), m.end(), self.link)
        # 强调
        for m in _RE_MD_BOLD.finditer(text):
            self._kw_pass_abs(ctx, m.start(), m.end(), self.bold)
        for m in _RE_MD_ITALIC.finditer(text):
            self._kw_pass_abs(ctx, m.start(), m.end(), self.italic)
        # 引用
        for m in _RE_MD_QUOTE.finditer(text):
            self._kw_pass_abs(ctx, m.start(), m.end(), self.quote)
        # 列表标记
        for m in _RE_MD_LIST.finditer(text):
            self._kw_pass_abs(ctx, m.start(), m.end(), self.keyword)

    def _kw_pass_abs(self, ctx, s, e, fmt):
        """与 _kw_pass 同义，但用于「绝对区间」调用点；语义保持完全一致。

        原实现 `all(ctx.fmt[k] is None for k in range(s, min(e, ctx.n)))` 在
        正则匹配很长时会逐字符扫描整段，本函数改为先用 slice 做一次 O(len)
        的快速判断——`fmt[s:e]` 的切片比较由 C 层完成，比 Python 逐元素循环快
        数倍；这仍是 O(len)，但常数极小，且对绝大多数短匹配等价于 O(1)。
        """
        s = max(0, s)
        e = min(e, ctx.n)
        if e <= s:
            return
        seg = ctx.fmt[s:e]
        # 全部为 None 才施加格式（与 all(... is None) 等价）
        if seg.count(None) == len(seg):
            _set(ctx, s, e, fmt)

    def _zh_pass(self, ctx):
        """中文文本增强高亮：引号/书名号、URL、数字，以及错别字标红（拼写检查联动）。"""
        text = ctx.text
        for m in _RE_ZH_QUOTE.finditer(text):
            self._kw_pass_abs(ctx, m.start(), m.end(), self.string)
        for m in _RE_ZH_URL.finditer(text):
            self._kw_pass_abs(ctx, m.start(), m.end(), self.link)
        for m in _RE_ZH_EMAIL.finditer(text):
            self._kw_pass_abs(ctx, m.start(), m.end(), self.link)
        for m in _RE_ZH_NUMBER.finditer(text):
            self._kw_pass_abs(ctx, m.start(), m.end(), self.number)
        # 错别字 → 红色波浪线（与拼写检查共用规则表）
        for pat, _ok in _SPELL_COMPILED.get('zh-cn', []):
            for m in pat.finditer(text):
                self._kw_pass_abs(ctx, m.start(), m.end(), self.misspell)

    # 语言代码别名 → 规则表键
    _LANG_ALIAS = {'en': 'en-us', 'de': 'de-de', 'es': 'es-es',
                   'pl': 'pl-pl', 'fi': 'fi-fi', 'en-gb': 'en-uk'}

    def _lang_text_pass(self, ctx, fmt):
        """欧洲语言自然文本高亮：URL/邮箱/数字 + 拼写错误红色波浪线。"""
        text = ctx.text
        key = self._LANG_ALIAS.get(fmt, fmt)
        for m in _RE_ZH_URL.finditer(text):
            self._kw_pass_abs(ctx, m.start(), m.end(), self.link)
        for m in _RE_ZH_EMAIL.finditer(text):
            self._kw_pass_abs(ctx, m.start(), m.end(), self.link)
        for m in _RE_ZH_NUMBER.finditer(text):
            self._kw_pass_abs(ctx, m.start(), m.end(), self.number)
        for pat, _ok in _SPELL_COMPILED.get(key, []):
            for m in pat.finditer(text):
                self._kw_pass_abs(ctx, m.start(), m.end(), self.misspell)

    def _apply_python_functions(self, ctx):
        """给函数定义名与函数调用名着色为紫色（仅作用于未被注释/字符串占用的区间）。"""
        text = ctx.text
        fmt_arr = ctx.fmt
        # 一次构建「空闲区间」查询所需的已占用索引表，避免每个匹配都逐字符扫描。
        busy = [k for k, f in enumerate(fmt_arr) if f is not None]

        def _free(s, e):
            """区间 [s, e) 是否完全没有被占用。"""
            if not busy:
                return True
            idx = bisect.bisect_left(busy, s)
            return not (idx < len(busy) and busy[idx] < e)

        # 1) 定义名：def/async def NAME(  → NAME 紫色
        for m in _RE_PY_DEF.finditer(text):
            s = m.start(1)
            e = m.end(1)
            if _free(s, e):
                _set(ctx, s, e, self.func)
        # 2) 调用名：NAME(  → NAME 紫色（内置函数也归此；跳过 def 已着色的部分）
        for m in _RE_PY_CALL.finditer(text):
            s = m.start()
            e = m.end()
            # 若该名已是关键字、def 关键字或已被定义着色，则不动
            w = text[s:e]
            # 先做廉价的字符串排除，再查占用表（顺序影响性能，不影响结果）
            if w in ('if', 'for', 'while', 'switch', 'catch', 'with', 'elif', 'return', 'not', 'and', 'or', 'del'):
                continue
            if _free(s, e):
                _set(ctx, s, e, self.func)              #不想写了

    # ==================================================================
    # 兼容旧 API（增量高亮）
    # ==================================================================
    def highlight_blocks_range(self, start_block, end_block):
        doc = self.document()
        max_block = doc.blockCount() - 1
        start = max(0, start_block)
        end = min(max_block, end_block)
        for i in range(start, end + 1):
            block = doc.findBlockByNumber(i)
            if not block.isValid():
                continue
            try:
                # 用 rehighlightBlock 而非手动调用 highlightBlock：手动调用时
                # currentBlock()/setFormat 会作用到 Qt 内部的当前块，而非目标块。
                self.rehighlightBlock(block)
            except Exception:
                continue


def get_file_extension_from_path(file_path):
    import os
    _, ext = os.path.splitext(file_path)
    return ext.lstrip('.').lower()


def get_syntax_highlighter_for_file(parent, file_path):
    ext = get_file_extension_from_path(file_path)
    return SyntaxHighlighter(parent, ext)
