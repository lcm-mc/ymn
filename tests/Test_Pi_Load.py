# -*- coding: utf-8 -*-
"""pi.txt 大文件性能测试：读取 / 查找 / 替换 / 保存 计时。

针对历史 Issue（96MB/1 亿字符大文件卡死）的回归性能测试：
  - 读取：load_file_with_highlighting（大文件走后台线程 + 主线程 8MB 切片写入）
  - 查找：FindReplaceDialog._collect_matches（真实搜索逻辑）
  - 替换：FindReplaceDialog.replaceAll（后台计算 + 主线程 setPlainText）
  - 保存：save_file 到临时文件（绝不覆盖 src/pi.txt）

用法： python tests/Test_Pi_Load.py
headless：QT_QPA_PLATFORM=offscreen（脚本内自动设置）
"""

import os
import sys
import time
import tempfile

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.insert(0, SRC)

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer, QEventLoop

PI_PATH = os.path.join(SRC, 'pi.txt')
EXPECTED = 100_000_000  # pi.txt 为 1 亿字符

app = QApplication(sys.argv)

from lib_1.advanced_text_edit import AdvancedTextEdit  # noqa: E402
from app.find_replace_dialog import FindReplaceDialog  # noqa: E402


def wait_until(cond, timeout=600, interval=0.05):
    """运行 Qt 事件循环直到 cond() 为 True 或超时。返回是否成功。"""
    loop = QEventLoop()
    result = {'ok': False}

    def poll():
        if cond():
            result['ok'] = True
            loop.quit()
            return
        QTimer.singleShot(int(interval * 1000), poll)

    QTimer.singleShot(0, poll)
    QTimer.singleShot(int(timeout * 1000), loop.quit)
    loop.exec()
    return result['ok']


def main_test():
    print('=' * 60)
    print('pi.txt 大文件性能测试（读取 / 查找 / 替换 / 保存）')
    print('=' * 60)

    # ---------- 1) 读取 ----------
    print('\n[1/4] 读取 pi.txt ...')
    editor = AdvancedTextEdit()
    t0 = time.time()
    editor.load_file_with_highlighting(PI_PATH)
    done = wait_until(
        lambda: editor._raw_content is not None
        and editor.document().characterCount() >= EXPECTED
    )
    t_read = time.time() - t0
    if not done:
        print('  [FAIL] 读取超时（600s）')
        return 1
    chars = editor.document().characterCount()
    blocks = editor.blockCount()
    print('  读取完成: %.2fs（字符数 %d, 块数 %d）' % (t_read, chars, blocks))

    # ---------- 2) 查找 ----------
    print('\n[2/4] 查找 "14159" ...')
    query = '14159'
    dlg = FindReplaceDialog(None, editor)
    text = editor.toPlainText()
    t0 = time.time()
    matches = dlg._collect_matches(text, query, {'regex': False, 'case': False, 'whole': False})
    t_find = time.time() - t0
    print('  查找完成: %.2fs（命中 %d 处）' % (t_find, len(matches)))

    # ---------- 3) 替换 ----------
    print('\n[3/4] 替换全部 "14159" -> "141590" ...')
    dlg.search_edit.setText(query)
    dlg.replace_edit.setText('141590')
    t0 = time.time()
    dlg.replaceAll()
    # 等待替换真正生效：每个命中 +1 字符，文档字符数必须超过加载后的字符数
    replaced = wait_until(lambda: editor.document().characterCount() > chars, timeout=600)
    t_replace = time.time() - t0
    if not replaced:
        print('  [FAIL] 替换超时（600s）')
        return 1
    new_chars = editor.document().characterCount()
    print('  替换完成: %.2fs（文档字符数 %d，+%d）' % (t_replace, new_chars, new_chars - chars))

    # ---------- 4) 保存 ----------
    print('\n[4/4] 保存到临时文件 ...')
    tmp = tempfile.mktemp(suffix='.txt', prefix='yunmo_pi_test_')
    t0 = time.time()
    ok = editor.save_file(tmp)
    t_save = time.time() - t0
    size = os.path.getsize(tmp) if os.path.exists(tmp) else -1
    try:
        os.remove(tmp)
    except OSError:
        pass
    print('  保存完成: %.2fs（写入 %d 字节, ok=%s）' % (t_save, size, ok))

    print('\n' + '=' * 60)
    print('结果: 读取 %.2fs | 查找 %.2fs | 替换 %.2fs | 保存 %.2fs'
          % (t_read, t_find, t_replace, t_save))
    print('=' * 60)
    return 0


if __name__ == '__main__':
    sys.exit(main_test())
