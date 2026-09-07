# -*- coding: utf-8 -*-
"""
Copyright (C) LCM_MC(https://github.com/lcm-mc/ https://gitee.com/liu-chimo/ https://github.com/LCMLCMLCMLCMM/) 2022-2026

This program is free software. You can redistribute it and/or modify it
under the terms of the WTFPL (Do What The Fuck You Want To Public License),
Version 2, as published by Sam Hocevar. See http://www.wtfpl.net/ for details.
"""

"""
查找与替换功能测试（含性能/高亮上限/代丢弃/循环导航）。

用法：  python tests/Test_FindReplace.py
需要可用的 PySide6（headless 使用 QT_QPA_PLATFORM=offscreen）。
"""

import os
import sys
import time

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.insert(0, SRC)

from PySide6.QtWidgets import QApplication, QPlainTextEdit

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


def make(path, text=None):
    from app.find_replace_dialog import FindReplaceDialog
    ed = QPlainTextEdit()
    if text is not None:
        ed.setPlainText(text)
    return FindReplaceDialog(None, ed)


def test_match_logic():
    print('== 1) 匹配逻辑 ==')
    f = make(None, 'foo bar FOO fooBar foo baz')
    s = f.editor.toPlainText()
    opt = {'regex': False, 'case': False, 'whole': False}
    m = f._collect_matches(s, 'foo', opt)
    check('忽略大小写匹配数', len(m) == 4, len(m))

    opt['case'] = True
    m = f._collect_matches(s, 'foo', opt)
    check('大小写敏感匹配数', len(m) == 3, len(m))

    opt['case'] = False
    opt['whole'] = True
    m = f._collect_matches(s, 'foo', opt)
    check('整词匹配数', len(m) == 3, len(m))

    opt['whole'] = False
    opt['regex'] = True
    m = f._collect_matches(s, r'f.o\b', opt)
    check('正则匹配非空', len(m) >= 1, len(m))
    f.close()


def test_performance():
    print('== 2) 性能（~1.8MB，8万匹配） ==')
    f = make(None)
    chunk = 'the quick brown fox jumps over the lazy dog. '
    text = chunk * 40000
    opt = {'regex': False, 'case': False, 'whole': False}
    t0 = time.time()
    m = f._collect_matches(text, 'the', opt)
    dt = time.time() - t0
    check('匹配数正确', len(m) == 80000, len(m))
    check('收集速度 < 0.3s', dt < 0.3, '%.3fs' % dt)
    f.close()


def test_match_cap():
    print('== 2b) 匹配数量上限 ==')
    f = make(None)
    f._match_cap = 5000
    text = 'aa ' * 10000          # aa 大量出现
    opt = {'regex': False, 'case': True, 'whole': False}
    m = f._collect_matches(text, 'aa', opt)
    check('匹配被限制到上限', len(m) == 5000, len(m))
    opt2 = dict(opt); opt2['regex'] = True
    mr = f._collect_matches(text, 'aa', opt2)
    check('正则匹配被限制到上限', len(mr) == 5000, len(mr))
    f.close()


def test_text_cache():
    print('== 2c) 文本快照缓存 ==')
    f = make(None, 'hello world foo bar')
    s1 = f._get_text()
    s2 = f._get_text()
    check('二次读取命中同一快照', s1 is s2, 'is_same=%s' % (s1 is s2))
    # 修改编辑器文本应触发缓存失效 -> 重新读取
    f.editor.setPlainText('changed text')
    s3 = f._get_text()
    check('文本变化后重新读取', s3 == 'changed text', repr(s3))
    f.close()


def test_replace_all_subn():
    print('== 2d) 替换（subn 一次扫描计数） ==')
    f = make(None, 'foo bar FOO fooBar foo')
    out = {}
    f.replace_result_ready.connect(lambda p: out.update(p))
    f._replace_all_worker('foo', 'X', 'foo bar FOO fooBar foo',
                          {'regex': False, 'case': False, 'whole': False})
    check('忽略大小写替换计数=4', out.get('count') == 4, out.get('count'))
    check('忽略大小写替换文本', out.get('text') == 'X bar X XBar X', repr(out.get('text')))
    # 正则替换含反向引用走 lambda 路径
    out.clear()
    f._replace_all_worker(r'f(o+)', r'a\1Z', 'foo foooo', {'regex': True, 'case': False, 'whole': False})
    check('正则反向引用替换', out.get('text') == 'aooZ aooooZ', repr(out.get('text')))
    f.close()


def test_highlight_limit():
    print('== 3) 高亮数量上限 ==')
    # 用足够长的真实文本，避免越界警告
    ed = QPlainTextEdit()
    long = ('x' * 5 + ' ') * 3000     # 约 1.8 万个位置
    ed.setPlainText(long)
    f = make(None)
    # 用真实对话框的 editor；替换为 long 文本实例
    f.editor = ed
    # 构造在范围内的 10 万匹配坐标（只取前若干，用真实 find）
    text = ed.toPlainText()
    opts = {'regex': False, 'case': True, 'whole': False}
    matches = f._collect_matches(text, 'xx', opts)  # 找出真实匹配坐标
    f._matches = matches
    f._match_index = min(len(matches) - 1, 90000)
    f._highlight_limit = 2000
    t0 = time.time()
    f._refresh_highlight()
    dt = time.time() - t0
    sel = len(ed.extraSelections())
    check('高亮受限(<=2501)', sel <= 2501, sel)
    check('限时渲染 < 0.2s', dt < 0.2, '%.3fs' % dt)
    f.close()


def test_highlight_contains_current():
    print('== 4) 高亮始终包含当前匹配 ==')
    f = make(None)
    ed = f.editor
    # 用真实文本与导航
    ed.setPlainText('aa bb cc dd ee ff gg')
    f._matches = [(0, 2), (3, 5), (6, 8), (9, 11), (12, 14), (15, 17), (18, 20)]
    f._match_index = 5
    f.highlight_btn.setChecked(True)
    f._refresh_highlight()
    sels = ed.extraSelections()
    # 当前匹配 (15,17) 应在渲染的 selection 中
    rendered = sorted((c.selectionStart(), c.selectionEnd()) for c in [x.cursor for x in sels])
    check('当前匹配被渲染', (15, 17) in rendered, rendered)


def test_stale_drop():
    print('== 5) 过期结果丢弃 ==')
    f = make(None, 'cat')
    f._search_generation = 5
    f._matches = [(0, 3)]
    f._on_search_result_ready({'gen': 3, 'count': 1, 'matches': [(0, 3)], 'query': 'x', 'locate': True})
    check('过期结果被忽略', len(f._matches) == 1, len(f._matches))
    # 当前代结果应被采用
    f._on_search_result_ready({'gen': 5, 'count': 2, 'matches': [(0, 3), (4, 7)], 'query': 'x', 'locate': False})
    check('当前代结果被采用', len(f._matches) == 2, len(f._matches))
    f.close()


def test_replace_all():
    print('== 6) 全部替换 ==')
    f = make(None, 'foo bar FOO fooBar foo')
    out = {}
    f.replace_result_ready.connect(lambda p: out.update(p))
    opts = {'regex': False, 'case': False, 'whole': False}
    # 主线程直接调用 worker（同步 emit -> DirectConnection，无需事件循环）
    f._replace_all_worker('foo', 'X', 'foo bar FOO fooBar foo', opts)
    check('替换计数=4', out.get('count') == 4, out.get('count'))
    check('替换文本正确', out.get('text') == 'X bar X XBar X', repr(out.get('text')))
    # 区分大小写整词
    out.clear()
    f._replace_all_worker('foo', 'X', 'foo bar FOO fooBar foo',
                          {'regex': False, 'case': False, 'whole': True})
    check('整词替换计数=3', out.get('count') == 3, out.get('count'))
    f.close()


if __name__ == '__main__':
    app = QApplication([])
    test_match_logic()
    test_performance()
    test_match_cap()
    test_text_cache()
    test_replace_all_subn()
    test_highlight_limit()
    test_highlight_contains_current()
    test_stale_drop()
    test_replace_all()
    print('-' * 60)
    print('结果: %d 通过, %d 失败' % (_PASS, _FAIL))
    sys.exit(1 if _FAIL else 0)
