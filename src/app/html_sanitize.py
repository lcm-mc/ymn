# -*- coding: utf-8 -*-
"""
HTML 预览消毒工具：去除可执行脚本与内联事件处理器，避免在预览视图（QWebEngineView）
中执行文档里夹带的脚本。

仅做「移除危险内容」的最小消毒，不做完整 HTML 白名单过滤；适用于把用户文档的
markdown/html 渲染进预览的场景（脚本不应在预览中运行）。
"""

import re

# <script ...> ... </script>（含跨行）
_SCRIPT_RE = re.compile(r'<script\b[^>]*>.*?</script\s*>', re.IGNORECASE | re.DOTALL)
# 自闭合 <script .../>
_SCRIPT_SELF_RE = re.compile(r'<script\b[^>]*?/>', re.IGNORECASE)
# 内联事件处理器 on*="..."
_EVENT_ATTR_RE = re.compile(
    r'\son\w+\s*=\s*(?:"[^"]*"|\'[^\']*\'|[^\s>]+)', re.IGNORECASE
)


def sanitize_html(content):
    """返回去除了 <script> 与内联 on* 事件的 HTML 片段。"""
    if not content:
        return content
    out = _SCRIPT_RE.sub('', content)
    out = _SCRIPT_SELF_RE.sub('', out)
    out = _EVENT_ATTR_RE.sub('', out)
    return out
