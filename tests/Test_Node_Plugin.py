"""
Copyright (C) LCM_MC(https://github.com/lcm-mc/ https://gitee.com/liu-chimo/ https://github.com/LCMLCMLCMLCMM/) 2022-2026

This program is free software. You can redistribute it and/or modify it
under the terms of the WTFPL (Do What The Fuck You Want To Public License),
Version 2, as published by Sam Hocevar. See http://www.wtfpl.net/ for details.
"""

"""
Node.js 插件系统测试。

用法： python tests/Test_Node_Plugin.py

覆盖：
  1. node_api.js 预加载后存在全局 yunmo 对象；
  2. NodePluginHost 的 Python 桥分发（pyImport / pyGetAttr / pyCall / 编辑器读写），
     通过一个“假控制器”以无 GUI 方式直接驱动 NodePluginHost._dispatch；
  3. 端到端：若 node 可用，启动一个真实 node 子进程并通过 stdio 跑通往返请求。
"""

import sys
import os
import json
import subprocess

SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.insert(0, SRC)

# 确保 PYTHON 侧能看到 lib_1（PySide6 可能未安装时，仅测试 JS 部分）
_PASS_CTR = 0
_FAIL_CTR = 0


def check(name, cond, detail=''):
    global _PASS_CTR, _FAIL_CTR
    if cond:
        _PASS_CTR += 1
        print('  [PASS] %s %s' % (name, detail))
    else:
        _FAIL_CTR += 1
        print('  [FAIL] %s %s' % (name, detail))


def skip(name, detail=''):
    global _PASS_CTR
    _PASS_CTR += 1
    print('  [SKIP] %s %s' % (name, detail))


def test_node_api_preload():
    print('== 1) node_api.js 预加载 ==')
    try:
        node = shutil_which_node()
        if not node:
            check('node 可执行文件', False, '（未安装 node，跳过）')
            return
        api = os.path.join(SRC, 'node_api.js')
        # 只加载 preload，随后打印是否定义了 yunmo 及 _events 表
        script = ("console.log('YUNMO=' + JSON.stringify(typeof globalThis.yunmo !== 'undefined'));"
                  "console.log('EVENTS=' + JSON.stringify(typeof globalThis.yunmo._events === 'object'));"
                  "globalThis.yunmo.on('click_x', function(){}).catch(function(){ console.log('ON_ERROR'); });"
                  "setTimeout(()=>process.exit(0), 50);")
        p = subprocess.run([node, '-r', api, '-e', script],
                           capture_output=True, text=True, timeout=15,
                           env=dict(os.environ, YUNMO_PLUGIN_PATH='x', NODE_PATH=SRC))
        out = (p.stdout or '') + (p.stderr or '')
        check('node 可用并加载 node_api', p.returncode == 0, 'rc=' + str(p.returncode))
        check('存在全局 yunmo', "YUNMO=" in out and 'undefined' not in out.split('YUNMO=')[1].splitlines()[0],
              out.strip()[-60:])
        check('_events 表已初始化', 'EVENTS=true' in out, out.strip()[-60:])
        check('on() 注册不抛错', 'ON_ERROR' not in out, out.strip()[-60:])
    except Exception as e:
        check('node_api 预加载', False, str(e))


def test_host_dispatch():
    print('== 2) NodePluginHost Python 桥分发（无 GUI 假控制器） ==')
    try:
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        from lib_1.node_plugin_host import NodePluginHost
    except Exception as e:
        check('导入 NodePluginHost', False, '（PySide6 不可用即可跳过）%s' % e)
        return

    from PySide6.QtWidgets import QApplication as _QApp
    _app_ = _QApp.instance() or _QApp(sys.argv)

    class FakeController:
        def __init__(self):
            self._text = 'hello 世界'
            self._sel = 'sel'
            self.widgets = []
            self.path = 'C:/demo.txt'

        def get_editor_text(self):
            return self._text
        def set_editor_text(self, text):
            self._text = text
        def get_selected_text(self):
            return self._sel
        def replace_selected_text(self, text):
            self._sel = text
        def insert_text(self, text):
            self._text = self._text + text
        def get_editor_path(self):
            return self.path
        def add_plugin_widget(self, w):
            self.widgets.append(w)

    host = NodePluginHost(FakeController(), 'fake.js')

    def call(method, params):
        host._reply = lambda rid, ok, result=None, error=None: _capture(rid, ok, result, error)
        host._send = lambda msg: _capture(None, msg)
        # 直接走分发逻辑，便于测试各 handler
        handler = getattr(host, '_m_' + method)
        return handler(params)

    results = {}

    def _capture(rid, ok, result=None, error=None):
        results['ok'] = ok
        results['result'] = result
        results['error'] = error

    # 编辑器读写
    r = host._m_getEditorText({})
    check('getEditorText', r == 'hello 世界')
    host._m_setEditorText({'text': 'abc'})
    check('setEditorText', host.controller._text == 'abc')
    check('getEditorPath', host._m_getEditorPath({}) == 'C:/demo.txt')
    host._m_insertText({'text': 'XY'})
    check('insertText', host.controller._text == 'abcXY')
    host._m_replaceSelectedText({'text': 'zzz'})
    check('replaceSelectedText', host.controller._sel == 'zzz')

    # Python 库桥：import math -> attr sqrt -> call 16
    h_math = host._m_pyImport({'module': 'math'})
    math_handle = h_math['__py_handle__'] if isinstance(h_math, dict) else h_math
    h_sqrt = host._m_pyGetAttr({'handle': math_handle, 'name': 'sqrt'})
    sqrt_handle = h_sqrt['__py_handle__'] if isinstance(h_sqrt, dict) else h_sqrt
    got = host._m_pyCall({'handle': sqrt_handle, 'args': [16]})
    check('pyImport+pyGetAttr+pyCall(math.sqrt)', got == 4.0, 'got=%r' % got)

    # pyRelease 释放句柄后再次使用应报错
    host._m_pyRelease({'handle': sqrt_handle})
    try:
        host._m_pyCall({'handle': sqrt_handle, 'args': [25]})
        check('pyRelease 后句柄失效', False)
    except ValueError:
        check('pyRelease 后句柄失效', True)

    # 新增 API：setWidgetChecked / getWidgetChecked / getSystemInfo / getPluginInfo
    from PySide6.QtWidgets import QCheckBox
    cb = QCheckBox()
    cb_handle = id(cb)
    host._widgets[cb_handle] = cb
    host._m_setWidgetChecked({'handle': cb_handle, 'checked': True})
    check('setWidgetChecked+getWidgetChecked', host._m_getWidgetChecked({'handle': cb_handle}) is True)
    cb.deleteLater()

    si = host._m_getSystemInfo({})
    check('getSystemInfo 提供关键字段', isinstance(si, dict) and 'platform' in si and 'python_version' in si, repr(si))
    pi = host._m_getPluginInfo({})
    check('getPluginInfo 提供插件路径', isinstance(pi, dict) and pi.get('plugin_path', '').endswith('fake.js'), repr(pi))

    # numpy 若可用则测（未安装则为跳过，不计失败）
    try:
        import numpy
    except ImportError:
        skip('numpy 可选测试', '（未安装 numpy）')
    else:
        try:
            h_np = host._m_pyImport({'module': 'numpy'})
            np_handle = h_np['__py_handle__'] if isinstance(h_np, dict) else h_np
            h_arr = host._m_pyGetAttr({'handle': np_handle, 'name': 'array'})
            arr_handle = h_arr['__py_handle__'] if isinstance(h_arr, dict) else h_arr
            h_list = host._m_pyCall({'handle': arr_handle, 'args': [[1, 2, 3]]})
            list_handle = h_list.get('__py_handle__', h_list) if isinstance(h_list, dict) else h_list
            h_sum = host._m_pyGetAttr({'handle': list_handle, 'name': 'sum'})
            sum_handle = h_sum['__py_handle__'] if isinstance(h_sum, dict) else h_sum
            sres = host._m_pyCall({'handle': sum_handle, 'args': []})
            check('pyCall numpy 非可调用标量', sres == 6, 'sum=%r' % sres)
        except Exception as e:
            check('pyCall numpy', False, str(e))

    # log
    host._m_log({'text': '你好'})
    check('log 不抛异常', True)

    # 新增 API：pyExecute / readFile / writeFile / 光标与面板（假控制器未实现时优雅降级）
    pres = host._m_pyExecute({'code': '_result = 2 + 3'})
    check('pyExecute 返回 repr', pres == '5', repr(pres))
    import tempfile
    tf = tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False, encoding='utf-8')
    tf.write('桥测试'); tf.close()
    host._m_writeFile({'path': tf.name, 'content': '你好桥'})
    rw = host._m_readFile({'path': tf.name})
    check('readFile/writeFile 往返', rw == '你好桥', repr(rw))
    os.remove(tf.name)
    # 光标位置：假 controller 无该方法 -> 优雅返回默认
    pos = host._m_getCursorPosition({})
    check('getCursorPosition（无实现降级）', isinstance(pos, dict) and 'block' in pos, repr(pos))
    # setWidgetItems / current index：需要一个真实 QComboBox
    from PySide6.QtWidgets import QApplication, QComboBox
    _app = QApplication.instance() or QApplication(sys.argv)
    cb = QComboBox()
    handle = host._widgets_key(cb) if hasattr(host, '_widgets_key') else id(cb)
    host._widgets[handle] = cb
    host._m_setWidgetItems({'handle': handle, 'items': ['a', 'b', 'c']})
    host._m_setWidgetCurrentIndex({'handle': handle, 'index': 1})
    check('setWidgetItems+setCurrentIndex', host._m_getWidgetCurrentIndex({'handle': handle}) == 1, 'idx=1')
    check('getCurrentItemText', host._m_getWidgetCurrentItemText({'handle': handle}) == 'b', repr(host._m_getWidgetCurrentItemText({'handle': handle})))
    cb.deleteLater()


def test_end_to_end_stdio():
    print('== 3) 端到端 stdio 往返 ==')
    node = shutil_which_node()
    if not node:
        check('node 可执行文件', False, '（未安装 node，跳过）')
        return
    api = os.path.join(SRC, 'node_api.js')
    script = r"""
'use strict';
(async () => {
  try {
    const text = await yunmo.getEditorText();
    console.error('PYRSP getEditorText=' + JSON.stringify(text));
  } catch (e) {
    console.error('PYERR ' + e.message);
  }
  setTimeout(() => process.exit(0), 200);
})();
"""
    # 首条请求 id=1；以 UTF-8 字节向 stdin 写对应响应，并以 UTF-8 解码输出
    resp = (json.dumps({'type': 'response', 'id': 1, 'ok': True, 'result': 'ping正文'}) + '\n').encode('utf-8')
    p = subprocess.run([node, '-r', api, '-e', script],
                       input=resp, capture_output=True, timeout=15,
                       env=dict(os.environ, YUNMO_PLUGIN_PATH='x', NODE_PATH=SRC))
    out = (p.stdout or b'').decode('utf-8', 'replace') + (p.stderr or b'').decode('utf-8', 'replace')
    check('端到端收到响应', 'PYRSP getEditorText=' in out and 'ping正文' in out,
          (p.stderr or b'').decode('utf-8', 'replace')[-140:])


def test_end_to_end_py_bridge():
    print('== 4) 端到端 Python 库桥（结构化结果 / uncaughtException 报告） ==')
    node = shutil_which_node()
    if not node:
        check('node 可执行文件', False, '（未安装 node，跳过）')
        return

    # 4a) 使用结构化的 Python 桥结果：pyImport('math') -> .sqrt(16)
    api = os.path.join(SRC, 'node_api.js')
    math_env = dict(os.environ, YUNMO_PLUGIN_PATH='x', NODE_PATH=SRC)

    # 4a) 真实集成：用真实 NodePluginHost.py 驱动真实的 node 子进程，
    #     验证惰性链式 Python 代理（math.sqrt 调用 / math.pi 取属性）全链路可用。
    _ok, _detail = run_real_bridge_check(node)
    check('真实 py 桥（math.sqrt(16)==4, math.pi≈3.14）', _ok, _detail)

    # 4b) 非对象方法（getSystemInfo）直接回裸对象
    resp1b = (
        json.dumps({'type': 'response', 'id': 1, 'ok': True,
                    'result': {'platform': 'test', 'python_version': '3.14'}}) + '\n'
    ).encode('utf-8')
    script_info = r"""
'use strict';
(async () => {
  try {
    const info = await yunmo.getSystemInfo();
    console.error('PYRSP info=' + JSON.stringify(info));
  } catch (e) {
    console.error('PYERR2 ' + e.message);
  }
  setTimeout(() => process.exit(0), 200);
})();
"""
    p2 = subprocess.run([node, '-r', api, '-e', script_info],
                        input=resp1b, capture_output=True, timeout=15, env=math_env)
    out2 = (p2.stdout or b'').decode('utf-8', 'replace') + (p2.stderr or b'').decode('utf-8', 'replace')
    check('getSystemInfo 裸对象直接返回', 'PYRSP info=' in out2 and '"platform":"test"' in out2, out2[-160:])

    # 4c) 同步未捕获异常会报告并退出
    script = r"""
'use strict';
(function boom() { throw new Error('sync boom'); })();
setTimeout(() => process.exit(0), 200);
"""
    p2 = subprocess.run([node, '-r', api, '-e', script],
                        capture_output=True, timeout=15, env=math_env)
    out2 = (p2.stdout or b'').decode('utf-8', 'replace') + (p2.stderr or b'').decode('utf-8', 'replace')
    # stdout 最后一行将是 rawLog 输出的“未捕获异常”请求信息
    check('uncaughtException 被报告', 'sync boom' in out2, out2[-200:])


def run_real_bridge_check(node):
    """用真实的 NodePluginHost + 真实的 node 子进程跑通 Python 惰性代理桥：
    pyImport('math') -> await math.sqrt(16)=4, await math.pi≈3.14, await math.sqrt(25)=5。"""
    import threading
    try:
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        from lib_1.node_plugin_host import NodePluginHost

        class FakeController:
            def get_editor_text(self):
                return ''
            def set_editor_text(self, text):
                pass
            def get_selected_text(self):
                return ''
            def replace_selected_text(self, text):
                pass
            def insert_text(self, text):
                pass
            def get_editor_path(self):
                return ''
            def add_plugin_widget(self, w):
                pass
            def clear_plugin_panel(self):
                pass
            def get_parent_widget(self):
                return None
            def get_cursor_position(self):
                return 0, 0
            def set_cursor_position(self, b, c):
                pass
            def get_block_count(self):
                return 0
            def get_line_text(self, line):
                return ''

        host = NodePluginHost(FakeController(), 'bridge_test.js')
        api = os.path.join(SRC, 'node_api.js')
        plugin = r"""
'use strict';
(async () => {
  try {
    const math = await yunmo.pyImport('math');
    const isCallable = (typeof math === 'function');
    const s16 = await math.sqrt(16);
    const s25 = await math.sqrt(25);
    const pi = await math.pi;
    console.error('BRIDGE isCallable=' + isCallable + ' s16=' + s16 + ' s25=' + s25 + ' pi=' + pi);
  } catch (e) {
    console.error('BRIDGEERR ' + (e && e.stack ? e.stack : e));
  }
  setTimeout(() => process.exit(0), 500);
})();
"""
        env = dict(os.environ, YUNMO_PLUGIN_PATH='x', NODE_PATH=SRC)
        import subprocess
        proc = subprocess.Popen(
            [node, '-r', api, '-e', plugin],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, env=env,
        )

        result = {'output': '', 'done': False, 'exc': None}

        def _read_loop():
            try:
                while True:
                    line = proc.stdout.readline()
                    if not line:
                        break
                    text = line.decode('utf-8', 'replace').strip()
                    if not text:
                        continue
                    if text.startswith('BRIDGE'):
                        result['output'] += text + '\n'
                        continue
                    # 插件发来的 request，交给宿主分发，宿主 _send 回写到 node 的 stdin
                    try:
                        msg = json.loads(text)
                    except Exception:
                        continue
                    if msg.get('type') == 'request':
                        host._dispatch(msg)
            except Exception as e:
                result['exc'] = e
            finally:
                result['done'] = True

        got = {'count': 0}

        # 让宿主把响应写到 node 的 stdin
        def _send(msg):
            try:
                payload = (json.dumps(msg, ensure_ascii=False) + '\n').encode('utf-8')
                if proc.poll() is None:
                    proc.stdin.write(payload)
                    proc.stdin.flush()
                    got['count'] += 1
            except Exception:
                pass

        host._send = _send
        t = threading.Thread(target=_read_loop, daemon=True)
        t.start()
        t.join(timeout=12)

        try:
            proc.stdin.close()
        except Exception:
            pass
        try:
            proc.kill()
        except Exception:
            pass

        out = result['output']
        return ('BRIDGE isCallable=true s16=4 s25=5' in out and 'pi=3.14' in out), out[:400]
    except Exception as e:
        return False, '集成测试异常: %s' % e


def shutil_which_node():
    import shutil
    n = shutil.which('node')
    if n:
        return n
    for c in (
        os.path.join(os.environ.get('ProgramFiles', ''), 'nodejs', 'node.exe'),
        os.path.join(os.environ.get('ProgramFiles(x86)', ''), 'nodejs', 'node.exe'),
    ):
        if c and os.path.exists(c):
            return c
    return None


if __name__ == '__main__':
    test_node_api_preload()
    test_host_dispatch()
    test_end_to_end_stdio()
    test_end_to_end_py_bridge()
    print('-' * 60)
    print('结果: %d 通过, %d 失败' % (_PASS_CTR, _FAIL_CTR))
    sys.exit(1 if _FAIL_CTR else 0)
