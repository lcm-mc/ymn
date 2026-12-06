"""
独立的预览子进程：在单独进程中托管 QWebEngineView（或 QTextBrowser 回退），从传入的临时 HTML 文件中定期读取内容并渲染。
使用方式：
    python preview_subprocess.py <html_file_path>

子进程将创建自己的 QApplication 和窗口，主进程只需写入 html_file_path 的内容来更新预览。
"""

# Copyright LCM_MC 2026


import sys
import os
import logging

# 尝试导入 PySide6 WebEngine，回退到 QTextBrowser
from PySide6.QtWidgets import QApplication, QTextBrowser
try:
    from PySide6.QtWebEngineWidgets import QWebEngineView
    use_webengine = True
except Exception:
    use_webengine = False

from PySide6.QtCore import QTimer

# 你猜为啥这文件用PyCharm打开全是报错但是真用的时候没事？
# 英文Pycharm眼瞎
from language_manager import get_language_manager
from app.html_sanitize import sanitize_html

def _ui_t(*keys, default=None, **kwargs):
    """便捷获取当前语言的 UI 文案翻译（找不到时回退到 default）"""
    try:
        return get_language_manager().t(*keys, default=default, **kwargs)
    except Exception:
        return default or '.'.join(keys)

def main(html_path):
    app = QApplication(sys.argv)

    # 优先使用 WebEngine；创建失败则回退到 QTextBrowser（两者均支持 setHtml）
    if use_webengine:
        try:
            view = QWebEngineView()
            view.setWindowTitle(_ui_t('preview', 'subprocess_webengine_title', default='外部预览（WebEngine）'))
        except Exception:
            view = QTextBrowser()
            view.setWindowTitle(_ui_t('preview', 'subprocess_textbrowser_title', default='外部预览（QTextBrowser）'))
    else:
        view = QTextBrowser()
        view.setWindowTitle(_ui_t('preview', 'subprocess_textbrowser_title', default='外部预览（QTextBrowser）'))
    view.resize(900, 700)

    # 定期读取文件并渲染（简单而可靠）
    def reload():
        try:
            if os.path.exists(html_path):
                with open(html_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                # 消毒后再渲染：去除 <script> 与内联事件，避免在预览进程内执行脚本
                view.setHtml(sanitize_html(content))
        except Exception:
            # 记录读取/解码错误（含主进程写入时的部分读取），便于排查预览失败
            logging.exception("预览子进程读取/渲染失败: %s", html_path)

    timer = QTimer()
    timer.timeout.connect(reload)
    timer.start(500)  # 每 500ms 检查一次更新

    view.show()
    # 立刻加载一次
    reload()
    sys.exit(app.exec())


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: preview_subprocess.py <html_file_path>', file=sys.stderr)
        sys.exit(2)
    html_path = sys.argv[1]
    main(html_path)
