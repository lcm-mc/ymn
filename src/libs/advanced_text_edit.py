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
import logging

from PySide6.QtWidgets import QPlainTextEdit, QMessageBox, QFileDialog
from PySide6.QtCore import Signal, QTimer, Qt
from PySide6.QtWidgets import QCompleter
from PySide6.QtCore import QStringListModel
import threading

MAX_AUTO_HIGHLIGHT_LINES = 5000
# 大文件处理阈值：超过该大小采用分块读取与切片加载，避免一次性整串卡死 UI
LARGE_FILE_STREAM_THRESHOLD = 20 * 1024 * 1024  # 20 MB
# 读取与写入切片的固定大小（固定大小切片策略）
READ_CHUNK_SIZE = 4 * 1024 * 1024   # 读取解码块：4 MB
WRITE_SLICE_SIZE = 8 * 1024 * 1024  # 写入编辑器的切片：8 MB（比 1MB 更少次数的追加）
# 超长行软分段：单个逻辑行超过该阈值就被按 SOFTWRAP_WIDTH 拆成多个显示行，
# 避免 QPlainTextEdit 对单个上亿字符的 block 做 O(n) 光标定位/重绘导致假死。
LONG_LINE_SOFTWRAP_THRESHOLD = 4096      # 超过 4096 字符的单行视为超长行
SOFTWRAP_WIDTH = 2048                    # 软分段每段宽度（字符）
# LT 自动红线的大小上限：超过该字符数的文档不做「输入停顿自动检查」，
# 避免每次停顿都复制整篇文本并排队一次远程语言检查（手动检查不受影响）。
LT_AUTO_CHECK_MAX_CHARS = 200_000

from PySide6.QtGui import QTextCursor
import os
import sys
import re

from language_manager import get_language_manager

def _ui_t(*keys, default=None, **kwargs):
    """便捷获取当前语言的 UI 文案翻译（找不到时回退到 default）"""
    try:
        return get_language_manager().t(*keys, default=default, **kwargs)
    except Exception:
        return default or '.'.join(keys)

# 普通 import（用户明确要求不使用动态导入 import_module_from_path）
from libs.syntax_highlighter import SyntaxHighlighter, get_syntax_highlighter_for_file
from libs.syntax_checker import SyntaxChecker

# ---------------------------------------------------------------------------
# LanguageTool(LT) 可选第三方：模块级仅在惰性路径 import 库；避免在无 LT/未启用时
# 引入任何 Java 服务器重量。这里只维护“是否可用的缓存”与单语言 checker 复用器。
# ---------------------------------------------------------------------------
_lt_ready_cached = None


def config_lt_ready_flag():
    """LT 是否已就绪（pack 已下载、Java 可用）。结果缓存，settings 改动会重建。"""
    try:
        global _lt_ready_cached
        if _lt_ready_cached is None:
            from libs import lt_integration
            _lt_ready_cached = lt_integration.is_installed()
        return _lt_ready_cached
    except Exception:
        return False


def reset_lt_ready_flag():
    """settings 下载/移除包后 need to refresh。"""
    global _lt_ready_cached
    _lt_ready_cached = None


_lt_checker_cache = {}


def _get_lt_checker(lt_tag, fmt):
    """取得 (并按需重建) 对应语言的 LanguageToolChecker；保留最近至多 N 台 server。"""
    global _lt_checker_cache
    key = (lt_tag, fmt)
    chk = _lt_checker_cache.get(key)
    if chk is not None:
        return chk
    from libs.lt_integration import LanguageToolChecker
    chk = LanguageToolChecker(lt_tag, fmt)
    # 简单 LRU：键序保活；最多保 3 个 server，超出则关掉最旧的腾出内存
    _lt_checker_cache[key] = chk
    if len(_lt_checker_cache) > 3:
        evict_key = next(iter(_lt_checker_cache))
        old = _lt_checker_cache.pop(evict_key)
        try:
            old.close()
        except Exception:
            pass
    return chk


def shutdown_lt_checkers():
    """应用退出/关停 LT 时批量关闭所有缓存的 Java 服务器。"""
    global _lt_checker_cache
    items = list(_lt_checker_cache.values())
    _lt_checker_cache.clear()
    for chk in items:
        try:
            chk.close()
        except Exception:
            pass


def _detect_euro_language(s):
    """轻量自然语言检测（基于字符特征与停用词），返回格式名或 None。

    仅用于纯文本（txt/text/无扩展名）的自动识别；特异性高的语言先判定。
    """
    low = (' ' + s.lower() + ' ').replace('\n', ' ')

    def has(*ws):
        return sum(1 for w in ws if w in low)

    # 芬兰语：ä/ö 字符 + 特征停用词（ja=和 on=是 ei=不）
    if ('ä' in low or 'ö' in low) and has(' ja ', ' on ', ' ei ', ' että ', ' mutta ', ' kanssa ') >= 2:
        return 'fi-fi'
    # 波兰语：ł/ż/ę/ą/ś/ć/ń 字符 + 特征停用词
    if any(ch in low for ch in 'łżęąśćń') and has(' się ', ' nie ', ' jest ', ' że ', ' w ', ' na ') >= 2:
        return 'pl-pl'
    # 德语
    if has(' der ', ' die ', ' das ', ' und ', ' ist ', ' nicht ', ' ich ', ' wir ', ' mit ') >= 3:
        return 'de-de'
    # 西班牙语
    if has(' que ', ' de ', ' la ', ' es ', ' y ', ' los ', ' las ', ' una ', ' está ',
           ' para ', ' como ', ' con ', ' por ', ' un ') >= 2 \
            or 'ñ' in low or '¿' in low or '¡' in low:
        return 'es-es'
    # 英语（兜底）
    if has(' the ', ' and ', ' of ', ' to ', ' in ', ' is ', ' you ', ' that ', ' it ', ' with ') >= 3:
        return 'en-us'
    return None


def detect_file_type(content, file_path=None):
    """基于内容和（可选）文件路径尝试识别文件类型：html/json/markdown/other
    返回小写格式名（例如 'html', 'json', 'md', 'text'）
    """
    # 先按扩展名取「声明的类型」：明确已知的扩展名优先于内容启发式，
    # 否则一个 .py 文件里出现 `if a<b` 或 `dict[str,int]` 就会被误判成 HTML。
    declared = ''
    if file_path:
        _, ext = os.path.splitext(file_path)            #我！不！要！上！学！
        declared = ext.lstrip('.').lower()

    if not content:
        return declared or 'text'

    # 扩展名是明确的代码/标记语言时，直接采信扩展名，不做内容猜测
    _EXPLICIT_BY_EXT = {
        'py': 'py', 'pyw': 'py', 'js': 'js', 'mjs': 'js', 'cjs': 'js',
        'ts': 'js', 'jsx': 'js', 'tsx': 'js',
        'json': 'json', 'yaml': 'yaml', 'yml': 'yaml', 'xml': 'xml',
        'html': 'html', 'htm': 'html',
        'css': 'css', 'qss': 'qss', 'scss': 'css', 'less': 'css',
        'md': 'md', 'markdown': 'md',
        'ini': 'ini', 'cfg': 'ini', 'conf': 'ini', 'toml': 'ini',
        'log': 'log', 'dat': 'dat',
        'vbs': 'vbs', 'vbscript': 'vbs',
        'bat': 'bat', 'cmd': 'bat',
        'sh': 'sh', 'bash': 'sh', 'sql': 'sql',
    }
    if declared in _EXPLICIT_BY_EXT:
        return _EXPLICIT_BY_EXT[declared]

    s = content.lstrip()[:2000].lower()
    # HTML 启发式：必须出现真正的标签特征（'<name' 后紧跟属性/空白/'>'/'/'），
    # 而不是任意 '<' + 字母（后者会把 `a<b`、`List<int>` 之类误判为 HTML）。
    if (s.startswith('<!doctype') or s.startswith('<html')
            or re.search(r'</?[a-zA-Z][\w:-]*(?:\s[^<>]*)?/?>', s)
            or re.search(r'<(?:script|style|div|span|p|a|img|body|head|html|meta|link|br|ul|ol|li|table)\b', s)):
        return 'html'
    # JSON 启发式
    if s.startswith('{') or s.startswith('['):
        try:
            import json
            json.loads(s)
            return 'json'
        except Exception:
            # 如果以 { 或 [ 开头，仍然视作类似 JSON
            return 'json'

    # Shebang 识别（Python 脚本等）
    first_line = s.split('\n', 1)[0]
    if first_line.startswith('#!'):
        if 'python' in first_line:
            return 'py'
        if 'node' in first_line or 'js' in first_line:
            return 'js'
        if 'sh' in first_line or 'bash' in first_line:
            return 'sh'
        if 'sql' in first_line:
            return 'sql'
        if 'perl' in first_line or 'ruby' in first_line:
            return 'text'

    # 纯文本（.txt/.text/无扩展名）先做语言识别：Markdown 启发式会把以 '#'
    # 开头的中文行（如「# 标题」）误判成 Markdown，导致 .txt 中文文件失去中文
    # 拼写检查与增强高亮。因此这里把文本语言判定提到 Markdown 之前。
    ext = declared
    if ext in ('txt', 'text', '', 'dat', 'log'):
        cjk = re.findall(r'[\u4e00-\u9fff]', content[:4000])
        if len(cjk) >= 4:
            return 'zh-cn'
        euro = _detect_euro_language(content[:4000])
        if euro:
            return euro

    if re.search(r'^(#|>|\* |\-|\d+\.)', s, re.M) or '```' in s:    ## Markdown 启发式（以 #、-、>、``` 开头的行）
        return 'md'
    # 备用：如果有提供扩展，就使用扩展
    if ext:
        return ext or 'text'
    return 'text'


def _soft_wrap_long_lines(content):
    """对超长逻辑行做软分段（仅用于显示层，不改动磁盘文件）。

    QPlainTextEdit 以“行(block)”为单位，单个几亿字符的 block 在做光标定位、
    滚动重绘时会退化到 O(行长) 导致界面假死。此函数把超过
    LONG_LINE_SOFTWRAP_THRESHOLD 的单行按 SOFTWRAP_WIDTH 用换行切开，
    使 Qt 面对多个中等长度的 block。
    返回 (显示文本, 是否发生了软分段)。
    """
    if not content or len(content) < LONG_LINE_SOFTWRAP_THRESHOLD:
        return content, False
    # 只 split 一次，避免对超大内容重复构建整行列表
    lines = content.split('\n')
    # 快速预筛：如果没有任何一行超长，直接返回
    if max((len(ln) for ln in lines), default=0) <= LONG_LINE_SOFTWRAP_THRESHOLD:
        return content, False
    parts = []
    wrapped = False
    for line in lines:
        if len(line) > LONG_LINE_SOFTWRAP_THRESHOLD:
            wrapped = True
            for i in range(0, len(line), SOFTWRAP_WIDTH):
                parts.append(line[i:i + SOFTWRAP_WIDTH])
        else:
            parts.append(line)
    return '\n'.join(parts), wrapped



class AdvancedTextEdit(QPlainTextEdit):
    """
    增强补充：支持后台加载、自动类型识别、受控自动刷新与简单补全
    """
    # 用于将任意可调用调度到主线程执行（线程安全）
    run_in_main_signal = Signal(object)

    def _run_in_main(self, func):
        """把任意可调用安全地调度到主线程执行；若已身处主线程则直接执行。

        Qt GUI 调用（QMessageBox、控件修改等）必须发生在主线程，否则在
        Windows 上会触发 RPC_E_WRONG_THREAD 崩溃。
        """
        if threading.current_thread() is threading.main_thread():
            try:
                func()
            except Exception:
                logging.exception('主线程调用执行失败')
            return
        try:
            self.run_in_main_signal.emit(func)
        except Exception:
            try:
                func()
            except Exception:
                logging.exception('主线程调用执行失败')

    """
    增强型文本编辑器，支持语法高亮和语法检查
    """
    # 定义信号，用于通知语法检查结果
    syntax_check_result = Signal(bool, list)  # (is_valid, messages)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_file_path = ''
        self.current_file_format = 'text'
        self._raw_content = None   # 软分段加载时的磁盘原始内容（用于无损保存）
        #关注我关注我关注我关注我关注我关注我
        self.highlighter = None
        # 增量高亮是否已在运行（防止每次击键都重启后台分块链条）
        self._highlighting_in_progress = False
        # 分块高亮期间又有编辑发生 → 链结束后需补做一次高亮
        self._highlight_pending = False
        
        # 启用语法检查定时器
        self.syntax_check_timer = QTimer(self)
        self.syntax_check_timer.setSingleShot(True)  # 单次触发
        self.syntax_check_timer.timeout.connect(self._coalesce_highlight)
        
        # 自动补全器（按文件类型启用）
        self.completer = QCompleter()
        self.completer.setWidget(self)
        self.completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)

        # 监听文本变化，实现实时更新
        self.textChanged.connect(self._on_text_changed)
        # 块关注我B站！

        # 将 run_in_main_signal 连接到执行回调（确保在主线程运行）
        try:
            self.run_in_main_signal.connect(lambda f: f())
        except Exception:
            # 运行时容错：如果连接失败，保持兼容性
            pass

        # 配置定时器延迟（毫秒）
        self.update_delay = 300  # 300ms 延迟后更新
    
    def _on_text_changed(self):
        """每字符变化重启防抖定时器（延迟后做高亮与可选 LT 检查）"""
        # 后台分块高亮进行中时，本次编辑无法立即触发高亮（_coalesce_highlight 会
        # 直接返回），标记 pending 让分块链结束时补做一次，避免漏掉这段编辑。
        if self._highlighting_in_progress:
            self._highlight_pending = True
        if self.syntax_check_timer.isActive():
            self.syntax_check_timer.stop()
        self.syntax_check_timer.start(self.update_delay)

    def _coalesce_highlight(self):
        # 语言_工具：非代码文本的自动语法红线（与代码高亮链条解耦；尽量不阻塞）
        self._trigger_auto_lt_check_async()
        if self._highlighting_in_progress:
            # 记下这次请求，等当前分块链跑完后补做
            self._highlight_pending = True
            return
        self._highlight_pending = False
        self._highlighting_in_progress = True
        try:
            async_armed = self._delayed_syntax_check()
        except Exception:
            # 异常时也要复位，避免锁死后续高亮
            async_armed = False
            logging.exception('增量高亮执行异常')
        if not async_armed:
            self._highlighting_in_progress = False

    # ---------------------------------------------------------------
    # LanguageTool(LT) 自动语法红线（新增，可选第三方）
    # ---------------------------------------------------------------
    def _lt_enabled_for(self, fmt):
        """当前格式是否属于启用 LT 的语言（配置读取 + 是否已安装 pack）。"""
        try:
            from libs.config_manager import config_manager
        except Exception:
            return False
        try:
            if not config_manager.get('lt_auto_check', True):
                return False
            enabled = config_manager.get('lt_enabled_format_langs', []) or []
        except Exception:
            return False
        fmt = (fmt or '').lower().replace('_', '-')
        return fmt in enabled

    def _trigger_auto_lt_check_async(self):
        """防抖后触发：仅当文档是非代码 & 该语言已启用 LT & 已下载 pack 时，
        在后台线程跑 LT 并把绝对范围经信号灌给高亮器，自动出红色波浪线。"""
        if getattr(self, '_lt_worker_busy', False):
            # 上一轮尚未返回，跳过（结果过期处理见 seq），防打字风暴
            self._lt_worker_dirty = True
            return
        if not config_lt_ready_flag():
            return
        fmt = getattr(self, 'current_file_format', 'text') or 'text'
        low = fmt.lower()
        try:
            from libs.lt_integration import is_code_format, format_to_lt
        except Exception:
            return
        if is_code_format(low):
            return               # 决策：代码文件跳过
        if not self._lt_enabled_for(low):
            return               # 未启用该语言 → 不拉 LT
        lt_tag = format_to_lt(low)
        if not lt_tag:
            return
        # 超大文档不做自动 LT：check_text 内部虽然会截断到 200k，但这里每次停顿
        # 仍要复制整篇文本（toPlainText 对大文档是明显开销），且截断结果对用户也
        # 没有意义。超过阈值直接跳过自动红线（手动语法检查仍可用）。
        try:
            if self.document().characterCount() > LT_AUTO_CHECK_MAX_CHARS:
                return
        except Exception:
            pass
        # 空文无意义
        content = self.toPlainText()
        if not content or not content.strip():
            self._apply_lt_ranges_main([])
            return
        # 每次内容变化 seq++，用于丢弃陈旧结果
        self._lt_seq = getattr(self, '_lt_seq', 0) + 1
        seq = self._lt_seq
        self._lt_worker_busy = True
        content_snapshot = content

        def _worker():
            ranges = []
            try:
                from libs import lt_integration
                chk = _get_lt_checker(lt_tag, low)
                raw = chk.check_text(content_snapshot)
                ranges = [(s, ln) for (s, ln, _m) in raw]
            except Exception as e:
                logging.debug('LT 自动检查异常: %s', e)
                ranges = []

            def _apply():
                stale = (self._lt_seq != seq
                         or getattr(self, 'current_file_format', '').lower() != low)
                self._lt_worker_busy = False
                if not stale:
                    self._apply_lt_ranges_main(ranges)
                if getattr(self, '_lt_worker_dirty', False):
                    self._lt_worker_dirty = False
                    self._coalesce_highlight()
            try:
                self.run_in_main_signal.emit(_apply)
            except Exception:
                self._lt_worker_busy = False

        threading.Thread(target=_worker, daemon=True).start()

    def _apply_lt_ranges_main(self, ranges):
        """主线程：把 LT 绝对范围写入高亮器（触发重高亮即自动出红线）。"""
        hl = getattr(self, 'highlighter', None)
        if hl is None:
            return
        try:
            hl.set_lt_ranges(ranges)
        except Exception as e:
            logging.debug('应用 LT 高亮失败: %s', e)

    def clear_lt_marks(self):
        """清空 LT 红线（换格式/清空文档/关闭 LT 时调用）。"""
        self._lt_seq = getattr(self, '_lt_seq', 0) + 1
        self._lt_worker_dirty = False
        if getattr(self, 'highlighter', None) is not None:
            try:
                self.highlighter.set_lt_ranges([])
            except Exception:
                pass

    # ---- 包内（模块级）迟初始化辅助 ----
    _AUTO_LT_INITED = False

    def _delayed_syntax_check(self):
        """
        延迟执行的语法检查（在文本停止变化后执行）
        尝试增量高亮：优先高亮可见区域，后台分批高亮其他区域，避免阻塞主线程。

        返回 True 表示已安排异步分块链（flag 由链末尾复位），False 表示同步完成/退出。
        """
        if not self.highlighter or not self.highlighter.document():
            return False
        try:
            total_blocks = self.document().blockCount()
        except Exception:
            return False
        # 计算可见区域范围
        try:
            first_block = self.firstVisibleBlock().blockNumber()
            visible_lines = max(50, self.viewport().height() // max(1, self.fontMetrics().height()) + 5)
            last_block = first_block + visible_lines
        except Exception:
            first_block = 0
            #Noway
            last_block = min(total_blocks - 1, 200)
        # 立即高亮可见区域
        try:
            self.highlighter.highlight_blocks_range(first_block, last_block)
        except Exception:
            try:
                # 退回到全量高亮作为容错
                self.highlighter.rehighlight()
            except Exception:
                logging.exception('高亮容错失败')
            return False
        # 如果仍有大量未高亮的块，安排后台分批高亮（使用 QTimer 允许事件循环响应）
        remaining_start = last_block + 1
        chunk = 500
        from PySide6.QtCore import QTimer

        # 记下本次链所属的高亮器：切换文件格式/重新加载会换掉 self.highlighter，
        # 旧链必须自行终止，否则会给新文档继续跑毫无意义的旧规则扫描。
        owner_highlighter = self.highlighter

        def schedule_chunk(start):
            # 高亮器已被替换（换格式/重载）→ 终止旧链，避免做无用功
            if self.highlighter is not owner_highlighter:
                self._highlighting_in_progress = False
                return
            if start >= total_blocks:
                self._highlighting_in_progress = False
                # 分块高亮期间若用户继续输入（定时器已被重启过），需要补做一次，
                # 否则这段编辑过的内容会因为「已有高亮在进行中」而被跳过、长期停留
                # 在旧的配色状态。
                if self._highlight_pending:
                    self._highlight_pending = False
                    self._coalesce_highlight()
                return
            end = min(total_blocks - 1, start + chunk - 1)
            try:
                self.highlighter.highlight_blocks_range(start, end)
            except Exception:
                pass
            # 继续安排下一批
            QTimer.singleShot(10, lambda: schedule_chunk(end + 1))

        if remaining_start < total_blocks:
            QTimer.singleShot(50, lambda: schedule_chunk(remaining_start))
            return True
        # 全部在可见范围内，同步完成
        return False
    
    def _apply_loaded_content(self, file_path, content):
        """在主线程设置编辑器文本、应用语法高亮并保存快照（线程安全）。"""
        def apply():
            try:
                self.setPlainText(content)
            except Exception:
                logging.exception('setPlainText 失败')
            try:
                self.current_file_path = file_path
                detected = detect_file_type(content, file_path)
                self.set_syntax_highlighting_for_format(detected)
                self._last_text_snapshot = content
            except Exception:
                logging.exception('更新格式/路径失败')

        if threading.current_thread() is threading.main_thread():
            apply()
        else:
            try:
                # 从任意线程安全地调度回主线程执行
                self.run_in_main_signal.emit(apply)
            except Exception:
                apply()
        return True

    def _apply_large_content_sliced(self, file_path, content):
        """用固定大小切片在主线程写入大文件内容，并对超长行做软分段。

        切片写入避免逐小段追加造成的编辑卡顿；软分段解决单个超长行的
        QPlainTextEdit O(n) 光标定位/重绘假死。原始内容保存在
        _raw_content，保存时若文档未被修改则原样写回（无损）。
        """
        def apply():
            try:
                self.setUpdatesEnabled(False)
                doc = self.document()
                doc.setUndoRedoEnabled(False)
                paused = False
                try:
                    self.textChanged.disconnect(self._on_text_changed)
                    paused = True
                except Exception:
                    paused = False
                # 记录原始内容（用于无损保存）
                self._raw_content = content
                # 显示层软分段：把超长行切成多个中等长度行
                display, _wrapped = _soft_wrap_long_lines(content)
                n = len(display)
                first_end = min(n, WRITE_SLICE_SIZE)
                self.setPlainText(display[:first_end])
                pos = first_end
                cursor = self.textCursor()
                while pos < n:
                    end = min(n, pos + WRITE_SLICE_SIZE)
                    cursor.movePosition(QTextCursor.MoveOperation.End)
                    cursor.insertText(display[pos:end])
                    pos = end
                    from PySide6.QtCore import QCoreApplication
                    QCoreApplication.processEvents()
                if paused:
                    self.textChanged.connect(self._on_text_changed)
                doc.setUndoRedoEnabled(True)
                self.setUpdatesEnabled(True)
                self.current_file_path = file_path
                detected = detect_file_type(content[:4000], file_path)
                self.highlighter = None
                self.current_file_format = detected.lower()
                self._last_text_snapshot = content
                # 初始为未修改状态：软分段后的展示文本与磁盘原始一致（不触发保存差异）
                doc.setModified(False)
            except Exception:
                logging.exception('大文件切片加载失败')
                try:
                    self.setUpdatesEnabled(True)
                except Exception:
                    pass
        if threading.current_thread() is threading.main_thread():
            apply()
        else:
            try:
                self.run_in_main_signal.emit(apply)
            except Exception:
                apply()

    def load_file_with_highlighting(self, file_path):
        """
        异步或同步加载文件并根据内容或扩展名设置语法高亮。
        小文件采用同步读取（更直观），大文件使用后台线程以避免阻塞UI。
        返回 True 表示开始加载（对于同步读取也返回 True）。
        """
        try:
            size = os.path.getsize(file_path)
        except Exception:
            size = None
        # 优先处理 HTML 文件：直接读取完整内容并在主线程设置（避免预览子进程或流式加载导致编辑器空白）
        _, ext = os.path.splitext(file_path)
        ext = ext.lstrip('.').lower()
        if ext in ('html', 'htm'):
            try:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                except Exception:
                    # 回退：二进制读取并替换错误以确保不会抛出
                    with open(file_path, 'rb') as bf:
                        content = bf.read().decode('utf-8', errors='replace')
                return self._apply_loaded_content(file_path, content)
            except Exception as e:
                # 注意：Python 会在 except 块结束时隐式 `del e`，而 _run_in_main 的
                # 回调是延迟执行的 —— 直接在 lambda 里引用 e，会在回调真正运行时抛
                # NameError: cannot access free variable 'e'。
                # 因此在创建闭包之前先把错误信息绑成独立局部变量。
                err_text = str(e)
                self._run_in_main(lambda msg=err_text: QMessageBox.critical(None, _ui_t('messages', 'error', default='错误'), _ui_t('messages', 'file_open_failed', error=msg, default=f'无法打开文件: {msg}')))
                return False

        # 小于 1MB 同步读取以避免异步调度问题
        if size is not None and size <= 1_000_000:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()                                  #这个项目咋样? A.很好 B.非常好 C.我见过最好的项目
                return self._apply_loaded_content(file_path, content)
            except Exception as e:
                # 同上：先把异常文本固化到局部变量，避免闭包捕获已被删除的 e。
                err_text = str(e)
                self._run_in_main(lambda msg=err_text: QMessageBox.critical(None, _ui_t('messages', 'error', default='错误'), _ui_t('messages', 'file_open_failed', error=msg, default=f'无法打开文件: {msg}')))
                return False

        # 大文件处理：如果非常大则以流方式分块加载，避免在内存中一次性创建超大字符串
        try:
            size = os.path.getsize(file_path)
        except Exception:
            size = None

        if size is not None and size > LARGE_FILE_STREAM_THRESHOLD:
            # 固定大小切片策略：后台线程按 READ_CHUNK_SIZE 读取并解码为完整字符串，
            # 再在主线程通过 _apply_large_content_sliced 以 WRITE_SLICE_SIZE 切片写入，
            # 避免逐小段 insertText 造成的 O(n^2) 卡顿。
            def worker_slices():
                import codecs
                decoder = codecs.getincrementaldecoder('utf-8')()
                pieces = []
                try:
                    with open(file_path, 'rb') as bf:
                        while True:
                            b = bf.read(READ_CHUNK_SIZE)
                            if not b:
                                break
                            try:
                                text = decoder.decode(b)
                            except Exception:
                                text = b.decode('utf-8', errors='replace')
                            if text:
                                pieces.append(text)
                    tail = decoder.decode(b'', final=True)
                    if tail:
                        pieces.append(tail)
                except Exception as e:
                    err = str(e)
                    self._run_in_main(lambda: QMessageBox.critical(None, _ui_t('messages','error', default='错误'), _ui_t('messages', 'file_open_failed', error=err, default=f'无法打开文件: {err}')))
                    return
                content = ''.join(pieces)
                logging.info(f"大文件已读取: {file_path} (size={size}) — 使用固定大小切片写入 ({WRITE_SLICE_SIZE} B)")
                # 在主线程固定切片写入，并禁用自动高亮以避免卡顿
                self._apply_large_content_sliced(file_path, content)
            threading.Thread(target=worker_slices, daemon=True).start()
            return True

        # 其它大文件但不超出流阈值：后台一次性读取
        def worker():
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    content = file.read()
            except Exception as e:
                err = str(e)
                self._run_in_main(lambda: QMessageBox.critical(None, _ui_t('messages', 'error', default='错误'), _ui_t('messages', 'file_open_failed', error=err, default=f'无法打开文件: {err}')))
                return
            self._apply_loaded_content(file_path, content)

        threading.Thread(target=worker, daemon=True).start()
        return True
    
    def save_file(self, file_path=None):
        """
        保存文件，如果提供了路径则使用该路径，否则使用当前文件路径
        """
        save_path = file_path or self.current_file_path
        
        if not save_path:
            logging.warning("保存文件失败: 未指定保存路径")
            return False

        logging.info("开始保存文件: %s", save_path)
        try:
            # 若为软分段加载的超长行文件且用户未修改，则原样写回磁盘原始内容（无损），
            # 避免把显示层软换行写入文件。
            if getattr(self, '_raw_content', None) and not self.document().isModified():
                content = self._raw_content
            else:
                content = self.toPlainText()
            with open(save_path, 'w', encoding='utf-8') as file:
                file.write(content)
            self.document().setModified(False)
            logging.info("文件保存完成: %s", save_path)
            return True
        except Exception as e:
            logging.exception("保存文件失败: %s", save_path)
            # 错误弹窗必须等到主线程再弹出（save_file 可能由后台线程触发）。
            # 同样先把错误文本固化到局部变量：except 块结束后 e 会被删除，
            # 闭包若直接引用它会抛 NameError。
            err_text = str(e)
            self._run_in_main(lambda msg=err_text: QMessageBox.critical(
                None,
                _ui_t('messages', 'error', default='错误'),
                _ui_t('messages', 'file_save_failed_detail', error=msg, default=f'无法保存文件: {msg}')
            ))
            return False
    
    def set_syntax_highlighting_for_file(self, file_path, content=None):
        """
        根据文件路径或可选内容设置相应的语法高亮（内容优先）
        """
        if self.highlighter:
            self.highlighter = None
        if content:
            fmt = detect_file_type(content, file_path)
        else:
            _, ext = os.path.splitext(file_path)
            fmt = ext.lstrip('.').lower()
        self.set_syntax_highlighting_for_format(fmt)
    
    def set_syntax_highlighting_for_format(self, file_format):
        """
        直接根据文件格式设置语法高亮
        """
        logging.debug("设置语法高亮格式: %s", file_format)
        # 如果已有高亮器，先断开连接
        if self.highlighter:
            self.highlighter = None
        
        # 更新当前文件格式
        self.current_file_format = file_format.lower()
        
        # 创建新的语法高亮器
        self.highlighter = SyntaxHighlighter(self.document(), self.current_file_format)
        
        # 立即重新高亮（受限于行数）
        try:
            if self.document().blockCount() <= MAX_AUTO_HIGHLIGHT_LINES:
                if self.highlighter:
                    self.highlighter.rehighlight()
        except Exception:
            if self.highlighter:
                self.highlighter.rehighlight()
    
    def check_syntax(self):
        """
        检查当前文档的语法（在主线程触发）

        性能：SyntaxChecker 的方法全是 staticmethod，构造实例没有意义（原实现
        每次检查都新建一个对象）。同时按配置开关短路，避免在用户关闭语法检查后
        仍对大文档跑完整解析。
        """
        content = self.toPlainText()
        fmt = self.current_file_format
        logging.debug("语法检查开始: format=%s, length=%d", fmt, len(content))

        try:
            if not config_manager.get('syntax_checking_enabled', True):
                logging.debug("语法检查已在设置中关闭，跳过")
                self.syntax_check_result.emit(True, [])
                return True, []
        except Exception:
            pass

        is_valid, messages = SyntaxChecker.check_syntax_by_format(fmt, content)
        logging.debug("语法检查完成: is_valid=%s, messages_count=%d", is_valid, len(messages) if messages else 0)

        # 发射信号通知检查结果
        self.syntax_check_result.emit(is_valid, messages)

        return is_valid, messages

    def keyPressEvent(self, event):
        """增强：Tab → 插入 4 个空格，Shift+Tab 反向缩进，回车保留缩进；同时在 HTML/JSON 模式下提供简易补全提示。"""
        from PySide6.QtCore import Qt as _Qt
        # 处理 Tab / Shift+Tab
        if event.key() == _Qt.Key.Key_Tab and not (event.modifiers() & _Qt.KeyboardModifier.ShiftModifier):
            cursor = self.textCursor()
            if cursor.hasSelection():
                # 对每一行添加缩进
                start = cursor.selectionStart()
                end = cursor.selectionEnd()
                cursor.setPosition(start)
                cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
                start_pos = cursor.position()
                cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
                cursor.movePosition(QTextCursor.MoveOperation.EndOfLine)
                end_pos = cursor.position()
                cursor.setPosition(start_pos)
                # 逐行插入
                while cursor.position() <= end_pos:
                    cursor.insertText('    ')
                    if not cursor.movePosition(QTextCursor.MoveOperation.Down):
                        break
                return
            else:
                self.insertPlainText('    ')
                return
        if event.key() in ( _Qt.Key.Key_Backtab, ) or (event.key() == _Qt.Key.Key_Tab and (event.modifiers() & _Qt.KeyboardModifier.ShiftModifier)):
            # 取消缩进：删除每行前面的4个空格（如果存在）
            cursor = self.textCursor()
            if cursor.hasSelection():
                start = cursor.selectionStart()
                end = cursor.selectionEnd()
                cursor.setPosition(start)
                cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
                start_pos = cursor.position()
                cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
                cursor.movePosition(QTextCursor.MoveOperation.EndOfLine)
                end_pos = cursor.position()
                cursor.setPosition(start_pos)
                while cursor.position() <= end_pos:
                    cursor.select(QTextCursor.SelectionType.LineUnderCursor)
                    line = cursor.selectedText()
                    if line.startswith('    '):
                        # 删除前4空格
                        cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
                        cursor.deleteChar()
                        cursor.deleteChar()
                        cursor.deleteChar()
                        cursor.deleteChar()
                    if not cursor.movePosition(QTextCursor.MoveOperation.Down):
                        break
                return
        # 处理回车自动缩进（保留当前行缩进）
        if event.key() in ( _Qt.Key.Key_Return, _Qt.Key.Key_Enter ):
            cursor = self.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
            line = cursor.block().text()
            leading_ws = ''
            for ch in line:
                if ch in (' ', '\t'):
                    leading_ws += ' ' if ch == ' ' else '    '
                else:
                    break
            super().keyPressEvent(event)
            self.insertPlainText(leading_ws)
            return

        # 处理删除配对行为：当删除开括号或闭合括号时自动删除对应配对（无弹窗）
        ch = event.text()
        fmt = getattr(self, 'current_file_format', 'text')
        cursor = self.textCursor()
        pairs = {'{': '}', '[': ']', '(': ')', '"': '"', "'": "'"}
        rev_pairs = {v:k for k,v in pairs.items()}
        # Backspace 自动删除配对
        from PySide6.QtCore import Qt as _Qt
        if event.key() == _Qt.Key.Key_Backspace and not cursor.hasSelection():
            doc = self.document()
            pos = cursor.position()
            prev_char = doc.characterAt(pos-1) if pos-1 >= 0 else ''
            next_char = doc.characterAt(pos) if pos < doc.characterCount() else ''
            if prev_char in pairs and next_char == pairs[prev_char]:
                # 删除一对
                # 删除后一个（next_char）再删除前一个
                cursor.deleteChar()  # deletes next_char
                cursor.deletePreviousChar()  # deletes prev_char
                return
        # Delete 键在成对位置也删除配对
        if event.key() == _Qt.Key.Key_Delete and not cursor.hasSelection():
            doc = self.document()
            pos = cursor.position()
            next_char = doc.characterAt(pos) if pos < doc.characterCount() else ''
            prev_char = doc.characterAt(pos-1) if pos-1 >= 0 else ''
            if next_char in pairs.values() and prev_char == rev_pairs.get(next_char, None):
                # 删除后一再删除前一
                cursor.deleteChar()
                cursor.deletePreviousChar()
                return

        # 自动补对（括号、引号、花括号等）以及 HTML 标签自动闭合
        ch = event.text()
        if ch in pairs and fmt in ('json','js','javascript','html','htm'):
            # 包裹选择或插入配对
            if cursor.hasSelection():
                sel = cursor.selectedText()
                cursor.insertText(ch + sel + pairs[ch])
                return
            else:
                # 插入 pair 并将光标置于中间
                cursor.insertText(ch + pairs[ch])
                cursor.movePosition(QTextCursor.MoveOperation.Left)
                self.setTextCursor(cursor)
                return

        # HTML 标签自动闭合：在输入 '>' 后检测前面的标签并插入对应的闭合标签（除自闭合和 void tags）
        if ch == '>' and fmt in ('html','htm'):
            # 自行插入 '>' 并基于当前行（未插入之前）判断是否需要插入闭合标签
            cursor = self.textCursor()
            block = cursor.block()
            pos_in_block = cursor.position() - block.position()
            left = block.text()[:pos_in_block]
            left_plus = left + '>'
            import re as _re
            m = _re.search(r'<\s*([a-zA-Z0-9\-]+)([^>]*)>$', left_plus)
            # 先插入 '>'
            cursor.insertText('>')
            # 如果匹配到开始标签，且非自闭合/void 则插入闭合标签
            if m:
                tag = m.group(1)
                attrs = m.group(2) or ''
                if not attrs.strip().endswith('/'):
                    void_tags = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
                    if tag.lower() not in void_tags:
                        closing = f'</{tag}>'
                        cursor.insertText(closing)
                        new_pos = cursor.position() - len(closing)
                        cursor.setPosition(new_pos)
                        self.setTextCursor(cursor)
                        return
            return

        # 否则保留原行为并提供补全
        super().keyPressEvent(event)
        try:
            fmt = self.current_file_format
        except Exception:
            fmt = 'text'
        cursor = self.textCursor()
        cursor.select(QTextCursor.SelectionType.WordUnderCursor)
        prefix = cursor.selectedText()
        # HTML 补全（当输入 '<' 或单词为标签时）
        if fmt in ('html', 'htm'):
            # 自动弹窗提示已禁用（以前在这里触发补全弹窗），保留未来手动触发的可能性
            pass
        # JSON 补全（常量/常用键）
        elif fmt in ('json','js'):
            # 自动弹窗提示已禁用（以前在这里触发补全弹窗）
            pass
    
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