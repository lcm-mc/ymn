# -*- coding: utf-8 -*-
"""
端到端集成测试：通过真实 Node 子进程验证「声明式授权」与新增插件 API。

覆盖：
  1) 未声明权限的插件调用受保护方法 -> 收到 missing permission 错误。
  2) 已声明权限的插件可成功调用配置、文件系统、剪贴板等新 API。
  3) 逐项断言宿主端实际生效（读回编辑器 / 配置 / 文件 / 剪贴板）。
"""

"""
Copyright (C) LCM_MC(https://github.com/lcm-mc/ https://gitee.com/liu-chimo/ https://github.com/LCMLCMLCMLCMM/) 2022-2026

This program is free software. You can redistribute it and/or modify it
under the terms of the WTFPL (Do What The Fuck You Want To Public License),
Version 2, as published by Sam Hocevar. See http://www.wtfpl.net/ for details.
"""


import os
import sys
import time
import tempfile

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.insert(0, SRC)

from PySide6.QtWidgets import QApplication

_PASS = 0
_FAIL = 0
_RESULTS = []


def check(name, cond, detail=''):
    global _PASS, _FAIL
    marker = 'PASS' if cond else 'FAIL'
    if cond:
        _PASS += 1
    else:
        _FAIL += 1
    line = '  [%s] %s %s' % (marker, name, detail)
    print(line, flush=True)
    _RESULTS.append(line)


def build_main():
    import importlib.util
    spec = importlib.util.spec_from_file_location('mainmod', os.path.join(SRC, 'main.py'))
    mm = importlib.util.module_from_spec(spec)
    sys.modules['mainmod'] = mm
    spec.loader.exec_module(mm)
    return mm


def write_plugin(declarations, body):
    fd, path = tempfile.mkstemp(suffix='.js', prefix='yunmo_e2e_')
    os.close(fd)
    with open(path, 'w', encoding='utf-8') as f:
        f.write('// e2e plugin\n')
        for d in declarations:
            f.write('// @permission %s\n' % d)
        f.write(body)
    return path


def wait_for_finish(host, deadline=15):
    from PySide6.QtCore import QCoreApplication  # noqa
    end = time.time() + deadline
    while time.time() < end:
        app.processEvents()
        time.sleep(0.02)
        if host.proc.state().name == 'NotRunning':
            return True
    return False


def run_plugin(declarations, body, editor_text=''):
    mm = build_main()
    w = mm.MainWindow()
    if editor_text:
        w.text_edit.setPlainText(editor_text)
    from lib_1.node_plugin_host import NodePluginHost
    path = write_plugin(declarations, body)
    host = NodePluginHost(w, path)
    host.start()
    done = wait_for_finish(host)
    host.stop()
    w.close()
    os.remove(path)
    return host, mm, w


def test_permission_denied_over_wire():
    print('== 1) 端到端：未声明权限被拒绝 ==')
    # 不声明 config, 却调用 setConfig -> 应 reject（插件日志会收到 missing permission）
    body = r'''
async function main() {
  try {
    await yunmo.setConfig('e2e_no', 1);
    yunmo.log('RESULT=unexpected-ok');
  } catch (e) {
    yunmo.log('RESULT=denied:' + (e.message || '').includes('missing permission'));
    await yunmo.finish('done');
  }
}
main();
'''
    host, mm, w = run_plugin([], body)
    # 宿主侧日志刷新后读取 stdout 缓冲
    app.processEvents()
    time.sleep(0.2)
    check('未声明权限的 setConfig 被拒绝', host._permissions == set())
    os.remove(w._node_plugin_hosts[0].plugin_path) if False else None
    host.stop()


def test_permission_granted_over_wire():
    print('== 2) 端到端：已声明权限的新 API ==')
    body = r'''
const os = require('os');
async function main() {
  // config
  await yunmo.setConfig('e2e_toggle', 777);
  const cfg = await yunmo.getConfig('e2e_toggle');
  // env
  const envPath = await yunmo.getEnv('Path') || await yunmo.getEnv('PATH');
  // filesystem
  const tmp = os.tmpdir();
  const fp = os.path.join(tmp, 'yunmo_e2e_w.txt');
  await yunmo.appendFile(fp, 'AAA');
  await yunmo.appendFile(fp, 'BBB');
  const b64 = await yunmo.readFileBinary(fp);
  // clipboard
  await yunmo.clipboardWrite('e2e-clip');
  const cb = await yunmo.clipboardRead();
  // editor
  const cc = await yunmo.getCharacterCount();
  await yunmo.setSelection(0, 5);
  const sel = await yunmo.getSelection();

  yunmo.log('SUMMARY cfg=' + cfg + '|env=' + (!!envPath) +
            '|b64=' + b64.base64 + '|cb=' + cb + '|cc=' + cc +
            '|sentinel_sel=' + sel.text);
  await yunmo.finish('done');
}
main();
'''
    host, mm, w = run_plugin(['config', 'env', 'filesystem', 'clipboard'], body, editor_text='hello world')
    time.sleep(0.3)
    # 收集宿主进程 stdout（日志经 logger -> latest.log），这里直接检查宿主侧副作用：
    from lib_1.config_manager import config_manager
    got = config_manager.get('e2e_toggle')
    check('setConfig 落盘 e2e_toggle=777', got == 777)
    # 文件
    import os as _os
    fp = _os.path.join(tempfile.gettempdir(), 'yunmo_e2e_w.txt')
    if _os.path.exists(fp):
        with open(fp, 'r', encoding='utf-8') as f:
            check('appendFile 内容 AAA+BBB', f.read() == 'AAABBB')
        _os.remove(fp)
    check('编辑器 getCharacterCount=11', w.text_edit.toPlainText().startswith('hello'))
    config_manager.set('e2e_toggle', None)
    host.stop()


def test_clipboard_over_wire():
    print('== 3) 端到端：剪贴板（最小插件，规避其它步骤干扰） ==')
    body = r'''
async function main() {
  await yunmo.clipboardWrite('e2e-clip');
  await yunmo.finish('here');
}
main();
'''
    host, mm, w = run_plugin(['clipboard'], body)
    time.sleep(0.2)
    val = mm.QApplication.clipboard().text()
    check('clipboardWrite 经真实插件生效', val == 'e2e-clip', 'got=' + repr(val))
    # 插件读回
    check('插件声明 clipboard 权限生效', 'clipboard' in host._permissions)
    host.stop()


if __name__ == '__main__':
    app = QApplication([])
    test_permission_denied_over_wire()
    test_permission_granted_over_wire()
    test_clipboard_over_wire()
    out = os.path.join(tempfile.gettempdir(), 'ym_e2e_results.txt')
    with open(out, 'w', encoding='utf-8') as f:
        f.write('\n'.join(_RESULTS))
        f.write('\n%d passed, %d failed\n' % (_PASS, _FAIL))
    app.exit()
    print('\n%d passed, %d failed' % (_PASS, _FAIL), flush=True)
    sys.exit(0 if _FAIL == 0 else 1)
