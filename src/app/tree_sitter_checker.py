# -*- coding: utf-8 -*-
"""
Copyright (C) LCM_MC (https://github.com/lcm-mc/ https://gitee.com/liu-chimo/) 2022-2026

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.

tree-sitter 语法检查后端。

本模块只依赖 tree-sitter 与对应语法包，不导入 PySide6 / GUI 模块，
因此可以在无界面环境中单独测试。调用方（SyntaxChecker）在依赖或语法包
缺失时会自动回退到传统检查器。

对外接口：
    check_syntax(file_format, content, message_builder=None)
        返回 None 表示当前环境不可用（调用方应回退）；
        返回 (True, []) / (False, [错误描述, ...]) 表示已完成检查。
"""

import logging
import threading

# 内部格式名 -> 对应的 tree-sitter 语法包模块名
_GRAMMAR_MODULES = {
    "json": "tree_sitter_json",
    "yaml": "tree_sitter_yaml",
    "python": "tree_sitter_python",
    "javascript": "tree_sitter_javascript",
    "css": "tree_sitter_css",
    "html": "tree_sitter_html",
    "xml": "tree_sitter_xml",
    "markdown": "tree_sitter_markdown",
    "batch": "tree_sitter_batch",
}

# 个别语法包的入口函数不叫 language()（如 tree-sitter-xml 提供 language_xml/language_dtd）
_LANGUAGE_ACCESSORS = {
    "xml": "language_xml",
}

# 文件格式别名 -> 规范格式名
_FORMAT_ALIASES = {
    "json": "json",
    "yaml": "yaml",
    "yml": "yaml",
    "python": "python",
    "py": "python",
    "javascript": "javascript",
    "js": "javascript",
    "mjs": "javascript",
    "css": "css",
    "qss": "css",
    "html": "html",
    "htm": "html",
    "xml": "xml",
    "markdown": "markdown",
    "md": "markdown",
    "batch": "batch",
    "bat": "batch",
    "cmd": "batch",
}

# 少数语法包（tree-sitter-batch）要求文本以换行结尾，否则会把合法内容误判为错误
_EOF_NEWLINE_FORMATS = {"batch"}

# 单次检查最多报告的错误数，避免病态文件刷屏
_MAX_ERRORS = 50

# 语法包加载缓存：None 表示当前环境确实不可用（同样缓存，避免反复 import）
_language_cache = {}
_language_cache_lock = threading.Lock()


def _canonical_format(file_format):
    """把文件格式别名归一到 tree-sitter 支持的规范格式；不支持则返回 None。"""
    if not file_format:
        return None
    return _FORMAT_ALIASES.get(str(file_format).lower().strip())


def _load_language(fmt):
    """懒加载并缓存 tree-sitter Language；缺少依赖/语法包时返回 None。"""
    with _language_cache_lock:
        if fmt in _language_cache:
            return _language_cache[fmt]
    lang = None
    module_name = _GRAMMAR_MODULES.get(fmt)
    if module_name:
        try:
            import importlib

            import tree_sitter

            grammar = importlib.import_module(module_name)
            accessor = _LANGUAGE_ACCESSORS.get(fmt)
            raw = getattr(grammar, accessor)() if accessor else grammar.language()
            # 不同版本的语法包可能直接返回 Language，也可能返回 PyCapsule
            lang = raw if isinstance(raw, tree_sitter.Language) else tree_sitter.Language(raw)
        except Exception:
            logging.debug("tree-sitter 语法包 %s 不可用，回退传统检查器", module_name, exc_info=True)
            lang = None
    with _language_cache_lock:
        _language_cache[fmt] = lang
    return lang


def _make_positioner(source):
    """构造 byte_offset -> (行, 列) 转换函数（行列均从 1 开始，列按 Unicode 字符计）。

    tree-sitter 的节点偏移是 UTF-8 字节偏移，直接当字符列在中文/表情场景会偏大；
    这里按字节定位到行，再把该行前缀解码成字符数，得到用户可见的列号。
    """
    import bisect

    data = source.encode("utf-8", errors="replace")
    newline_bytes = []
    idx = data.find(b"\n")
    while idx != -1:
        newline_bytes.append(idx)
        idx = data.find(b"\n", idx + 1)

    def position(byte_offset):
        byte_offset = max(0, min(byte_offset, len(data)))
        n = bisect.bisect_right(newline_bytes, byte_offset - 1)
        line_start = newline_bytes[n - 1] + 1 if n else 0
        col = len(data[line_start:byte_offset].decode("utf-8", errors="replace")) + 1
        return n + 1, col

    return position


def _collect_error_nodes(node, out, limit):
    """收集最外层错误/缺失节点，避免同一处错误被重复报告。

    少数语法包会出现「has_error 为真、但子节点里没有显式 ERROR/MISSING 节点」
    的情况（例如 tree-sitter-css 对 ``a{color:;}`` 会给出零宽的 integer_value
    叶子）；此时把该节点本身作为错误位置报告，避免退化成“无法定位具体位置”。
    """
    if node.is_error or node.is_missing:
        out.append(node)
        return
    if not node.has_error:
        return
    started = len(out)
    for child in node.children:
        if len(out) >= limit:
            return
        _collect_error_nodes(child, out, limit)
    if len(out) == started:
        out.append(node)


def _default_message(line, col, node):
    if getattr(node, "is_missing", False):
        detail = "缺少 %s" % node.type
    elif node.type and node.type != "ERROR":
        detail = node.type
    else:
        detail = "无法解析的内容"
    return "语法错误: 第%d行，第%d列（%s）" % (line, col, detail)


def check_syntax(file_format, content, message_builder=None):
    """用 tree-sitter 语法树检查文本。

    :param file_format: 文件格式（支持 json/yaml/python/javascript/css/qss/html/xml/markdown/batch 及其别名）
    :param content: 文本内容
    :param message_builder: 可选，签名 (line, col, node) -> str，用于自定义提示文案
    :return:
        None —— 当前环境缺少 tree-sitter 或对应语法包，调用方应回退；
        (True, []) —— 解析通过；
        (False, [描述, ...]) —— 存在语法错误（最多 50 条）。
    """
    fmt = _canonical_format(file_format)
    if fmt is None:
        return None
    language = _load_language(fmt)
    if language is None:
        return None
    if content is None:
        content = ""
    if not isinstance(content, str):
        content = str(content)
    if fmt in _EOF_NEWLINE_FORMATS and not content.endswith("\n"):
        content += "\n"

    try:
        import tree_sitter

        parser = tree_sitter.Parser(language)
        tree = parser.parse(content.encode("utf-8", errors="replace"))
    except Exception:
        logging.debug("tree-sitter 解析失败，回退传统检查器", exc_info=True)
        return None

    root = tree.root_node
    if not root.has_error:
        return True, []

    nodes = []
    _collect_error_nodes(root, nodes, _MAX_ERRORS)
    if not nodes:
        return False, ["语法错误: 无法定位具体位置"]

    position = _make_positioner(content)
    build = message_builder or _default_message
    messages = []
    for node in nodes:
        line, col = position(node.start_byte)
        try:
            messages.append(build(line, col, node))
        except Exception:
            messages.append(_default_message(line, col, node))
    return False, messages
