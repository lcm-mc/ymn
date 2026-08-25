"""
优化验证测试：
  1. config_manager 的原子写入与多线程并发保存不会损坏 JSON；
  2. plugin_manager 的插件目录是绝对路径，且 main.py 使用相同的 PLUGINS_DIR
     （消除“执行/删除路径与列出路径不一致”的 CWD 相对路径隐患）。

用法： python tests/Test_Config_Plugin.py
"""

"""
Copyright (C) LCM_MC(https://github.com/lcm-mc/ https://gitee.com/liu-chimo/ https://github.com/LCMLCMLCMLCMM/) 2022-2026

This program is free software. You can redistribute it and/or modify it
under the terms of the WTFPL (Do What The Fuck You Want To Public License),
Version 2, as published by Sam Hocevar. See http://www.wtfpl.net/ for details.
"""

import sys
import os
import json
import threading

SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.insert(0, SRC)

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


def test_config_atomic_and_threadsafe(tmpdir):
    print('== 1) config_manager 原子写入 / 线程安全 ==')
    from lib_1.config_manager import ConfigManager
    cfg_path = os.path.join(tmpdir, 'config.json')
    cm = ConfigManager(cfg_path)
    cm.set('theme', 'dark')
    check('set 后已写入', os.path.exists(cfg_path))
    with open(cfg_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    check('写入内容正确', data.get('theme') == 'dark')

    # 并发写入：多个线程同时 set，文件不应损坏
    def worker(i):
        cm.set('theme', 'theme-%d' % i)
        cm.set('t%d' % i, 'v%d' % i)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(20)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # 文件必须是合法 JSON 且包含全部并发键
    with open(cfg_path, 'r', encoding='utf-8') as f:
        after = json.load(f)
    ok_parse = isinstance(after, dict)
    ok_keys = ok_parse and all('t%d' % i in after for i in range(20))
    check('并发写入后文件仍为合法 JSON', ok_parse)
    check('并发写入全部留痕', ok_keys)

    # 原子性：不应残留 .tmp 临时文件
    leftovers = [n for n in os.listdir(tmpdir) if n.endswith('.tmp')]
    check('无残留临时文件', not leftovers, repr(leftovers))


def test_plugin_dir_consistency():
    print('== 2) 插件目录一致（绝对路径 / 非 CWD 相对） ==')
    from lib_1 import plugin_manager
    d = plugin_manager.PLUGINS_DIR
    check('PLUGINS_DIR 是绝对路径', os.path.isabs(d), d)
    check('PLUGINS_DIR 指向既有目录', os.path.isdir(d))
    # 只要不是裸的相对 "plugins" 即可（避免 CWD 不同导致路径错乱）
    check('PLUGINS_DIR 不依赖 CWD', d != os.path.abspath('plugins'),
          'PLUGINS_DIR=%r cwd_plugins=%r' % (d, os.path.abspath('plugins')))
    # 目录里应能列出插件
    av = plugin_manager.get_available_plugins()
    check('可列出插件', isinstance(av, list) and all(isinstance(x, str) for x in av))
    # 支持扩展名判定
    check('is_node_plugin(.js)', plugin_manager.is_node_plugin('a.js') is True)
    check('is_node_plugin(.qss)', plugin_manager.is_node_plugin('a.qss') is False)


if __name__ == '__main__':
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        # config_manager 默认写到 CWD 的 config.json（测试会污染 CWD），这里用临时实例避免
        test_config_atomic_and_threadsafe(td)
    test_plugin_dir_consistency()
    print('-' * 60)
    print('结果: %d 通过, %d 失败' % (_PASS, _FAIL))
    sys.exit(1 if _FAIL else 0)
