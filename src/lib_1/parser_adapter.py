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


from typing import Dict, List, Tuple
import re
import importlib
import sys
import json

Token = Tuple[int, int, str]
TokenMap = Dict[int, List[Token]]

TS_AVAILABLE = False
TS_LANGS = {}          # lang -> language object
PARSERS = {}           # lang -> Parser instance
TREES = {}             # lang -> last Tree for incremental parsing

# candidate package names for common languages
LANG_PACKAGE_CANDIDATES = {
    'json': ['tree_sitter_json', 'tree_sitter-json', 'tree_sitter_json_language'],
    'html': ['tree_sitter_html', 'tree_sitter-html', 'tree_sitter_html_language'],
    'javascript': ['tree_sitter_javascript', 'tree_sitter-javascript', 'tree_sitter_js'],
    'python': ['tree_sitter_python', 'tree_sitter-python'],
    'css': ['tree_sitter_css', 'tree_sitter-css'],
}

# Try to import tree_sitter core
try:
    from tree_sitter import Parser
    # we won't require Language.build_library here; we prefer prebuilt packages
    TS_CORE_AVAILABLE = True
except Exception:
    TS_CORE_AVAILABLE = False

# Try to import prebuilt language packages and retrieve language() from them
if TS_CORE_AVAILABLE:
    for lang, candidates in LANG_PACKAGE_CANDIDATES.items():
        for pkg in candidates:
            try:
                m = importlib.import_module(pkg)
                # many prebuilt packages expose a `language()` function
                if hasattr(m, 'language'):
                    try:
                        lang_obj = m.language()
                        TS_LANGS[lang] = lang_obj
                        break
                    except Exception:
                        # some packages might expose differently; skip if can't build
                        continue
            except Exception:
                continue
    if TS_LANGS:
        TS_AVAILABLE = True

# Lightweight HTML helper
from html.parser import HTMLParser
class _SimpleHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
    def handle_starttag(self, tag, attrs):
        self.tags.append(('start', tag, attrs))
    def handle_endtag(self, tag):
        self.tags.append(('end', tag))

# Fallback heuristics implementations
def _heuristic_json_tokens(lines, start_row, end_row):
    tokens: TokenMap = {}
    str_re = re.compile(r'"(?:\\.|[^"\\])*"')
    num_re = re.compile(r'\b\d+(?:\.\d+)?\b')
    for i in range(start_row, min(len(lines), end_row+1)):
        line = lines[i]
        row_tokens: List[Token] = []
        for m in str_re.finditer(line):
            row_tokens.append((m.start(), m.end()-m.start(),'string'))
        for m in num_re.finditer(line):
            row_tokens.append((m.start(), m.end()-m.start(),'number'))
        for m in re.finditer(r'\b(true|false|null)\b', line):
            row_tokens.append((m.start(), m.end()-m.start(),'keyword'))
        if row_tokens:
            tokens[i] = row_tokens
    return tokens


def _heuristic_html_tokens(lines, start_row, end_row):
    tokens: TokenMap = {}
    tag_re = re.compile(r'<\s*/?\s*([a-zA-Z0-9\-]+)')
    attr_re = re.compile(r'([a-zA-Z_:][a-zA-Z0-9_:.-]*)\s*=\s*("[^"]*"|\'[^\']*\'|[^\s>]+)')
    for i in range(start_row, min(len(lines), end_row+1)):
        line = lines[i]
        row_tokens: List[Token] = []
        for m in tag_re.finditer(line):
            row_tokens.append((m.start(1), m.end(1)-m.start(1), 'tag'))
        for m in attr_re.finditer(line):
            name_start = m.start(1); name_len = m.end(1)-m.start(1)
            val_start = m.start(2); val_len = m.end(2)-m.start(2)
            row_tokens.append((name_start, name_len, 'attr'))
            row_tokens.append((val_start, val_len, 'string'))
        if row_tokens:
            tokens[i] = row_tokens
    return tokens


def parse_for_highlight(content: str, lang: str, start_row:int=0, end_row:int=None) -> TokenMap:
    """Parse content for highlight tokens. If tree-sitter prebuilt language is available,
    use it (with incremental parse if possible). Otherwise fall back to heuristics.
    Returns a mapping block_number -> list of (start,len,category).
    """
    if end_row is None:
        end_row = content.count('\n')
    lang = (lang or '').lower()
    lines = content.splitlines()

    # Use tree-sitter if available for this language
    if TS_AVAILABLE and lang in TS_LANGS:
        try:
            parser = PARSERS.get(lang)
            if not parser:
                parser = Parser()
                parser.set_language(TS_LANGS[lang])
                PARSERS[lang] = parser
            old_tree = TREES.get(lang)
            # Use parse with bytes for simplicity
            new_tree = parser.parse(bytes(content, 'utf8'), old_tree)
            TREES[lang] = new_tree
            # Walk tree and produce tokens (lightweight categorization)
            tokens: TokenMap = {}
            cursor = new_tree.walk()
            stack = [new_tree.root_node]
            while stack:
                node = stack.pop()
                typ = node.type
                srow, scol = node.start_point           #我要把注释全删了！哈哈哈哈哈哈！
                erow, ecol = node.end_point
                if srow > end_row or erow < start_row:
                    continue
                cat = None
                if 'string' in typ:
                    cat = 'string'
                elif 'number' in typ or typ in ('number','integer','float'):
                    cat = 'number'
                elif typ in ('true','false','null') or 'boolean' in typ:
                    cat = 'keyword'
                elif 'tag' in typ or typ in ('element','start_tag','end_tag') or typ.endswith('tag'):
                    cat = 'tag'
                elif 'identifier' in typ or typ.endswith('name'):
                    cat = 'identifier'
                if cat:
                    length = max(0, ecol - scol)
                    tokens.setdefault(srow, []).append((scol, length, cat))
                # push children
                for c in node.children:
                    stack.append(c)
            return tokens
        except Exception:
            # fallback to heuristics if tree-sitter parse fails
            pass

    # Heuristic fallbacks
    if lang == 'json':
        return _heuristic_json_tokens(lines, start_row, end_row)
    if lang == 'html':
        return _heuristic_html_tokens(lines, start_row, end_row)                #你猜为啥这里的注释是英文？
                                                                                #诶，猜对了这个文件是ChatGPT写的
    # generic: mark common patterns
    tokens: TokenMap = {}
    for i in range(start_row, min(len(lines), end_row+1)):
        line = lines[i]
        row_tokens: List[Token] = []
        for m in re.finditer(r'\b(ERROR|WARN|WARNING|INFO|DEBUG|TRACE|Exception)\b', line):
            row_tokens.append((m.start(), m.end()-m.start(),'keyword'))
        if row_tokens:
            tokens[i] = row_tokens
    return tokens


def get_completions(prefix: str, lang: str, context: str = '') -> List[str]:
    lang = (lang or '').lower()
    # If tree-sitter available, simple heuristics for completions (could be extended to queries)
    if TS_AVAILABLE and lang in TS_LANGS:
        # Very small, safe rules: provide tag names for HTML, booleans/keys for JSON
        if lang in ('html','htm'):
            tags = ['html','head','body','div','span','p','a','img','script','style','link','meta','title','h1','h2','ul','li','table','tr','td','th']
            return [t for t in tags if t.startswith(prefix.strip('<'))]
        if lang in ('json','js'):
            items = ['true','false','null','"id"','"name"','"type"','"value"']
            return [i for i in items if i.startswith(prefix)]
    # Fallback
    if lang in ('html','htm'):
        tags = ['html','head','body','div','span','p','a','img','script','style','link','meta','title','h1','h2','ul','li','table','tr','td','th']
        return [t for t in tags if t.startswith(prefix.strip('<'))]
    if lang in ('json','js'):
        items = ['true','false','null','"id"','"name"','"type"','"value"']
        return [i for i in items if i.startswith(prefix)]
    return []


def check_syntax(content: str, lang: str) -> Tuple[bool, List[str]]:
    lang = (lang or '').lower()
    if lang == 'json':
        try:
            json.loads(content)
            return True, []
        except Exception as e:
            return False, [str(e)]
    if lang == 'html':
        # best-effort: HTML is forgiving
        return True, []
    return True, []

if __name__ == '__main__':
    if __name__ == '__main__':
        if __name__ == '__main__':
            print("qwq")
        else:
            print("你猜这行意义何在")
    elif __name__ != '__main__':
        pass
    else:
        print("我感觉我要被图灵诅咒了")
else:
    pass