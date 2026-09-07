"""
Copyright (C) LCM_MC(https://github.com/lcm-mc/ https://gitee.com/liu-chimo/) 2022-2026
Copyright (C) Konrad Müller(https://gitee.com/konard_muller) 2025-2026
Copyright (C) LCMLCMLCM_(https://github.com/LCMLCMLCMLCMM/) 2022-2023
This program is free software. You can redistribute it and/or modify it
under the terms of the WTFPL (Do What The F**k You Want To Public License),
Version 2, as published by Sam Hocevar. See http://www.wtfpl.net/ for details.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

import sys
import os
import platform
import logging
from logging.handlers import RotatingFileHandler
from PySide6.QtWidgets import QApplication
from lib_1.config_manager import config_manager
from lib_1 import plugin_manager
from language_manager import init_language_manager
from app.app_utils import run_in_background
from app.main_window import MainWindow


def main():
    # Initialize logging early so subsequent modules get logs.
    log_dir = os.path.join(os.path.dirname(__file__), 'log')
    try:
        os.makedirs(log_dir, exist_ok=True)
    except Exception:
        pass
    log_file = os.path.join(log_dir, 'yunmo.log')
    handler = RotatingFileHandler(log_file, maxBytes=5 * 1024 * 1024, backupCount=3, encoding='utf-8')
    formatter = logging.Formatter('%(asctime)s %(levelname)s %(name)s %(message)s')
    handler.setFormatter(formatter)
    root_logger = logging.getLogger()
    # 避免在重复运行时添加重复的处理程序
    if not any(isinstance(h, RotatingFileHandler) and getattr(h, 'baseFilename', None) == os.path.abspath(log_file) for h in root_logger.handlers):
        root_logger.addHandler(handler)
    # 确保在开发期间至少有一个用于 stderr 的流处理器
    if not any(isinstance(h, logging.StreamHandler) for h in root_logger.handlers):
        stream = logging.StreamHandler()
        stream.setFormatter(formatter)
        root_logger.addHandler(stream)
    root_logger.setLevel(logging.DEBUG)
    logging.info("日志已初始化: %s", log_file)
    logging.debug("日志级别: DEBUG 已启用（包含 INFO/WARNING/ERROR）")
    logging.info("运行环境: Python %s, %s %s (%s)", platform.python_version(), platform.system(), platform.release(), platform.machine())

    # 启用 faulthandler，以便在出现 C 层面的访问冲突/段错误时将堆栈信息写入日志文件
    try:
        import faulthandler
        import signal
        fh_path = os.path.join(log_dir, 'faulthandler.log')
        fh_file = open(fh_path, 'a', buffering=1, encoding='utf-8')
        faulthandler.enable(file=fh_file)
        try:
            # 尝试注册 SIGSEGV/SIGFPE 等信号的处理
            faulthandler.register(signal.SIGSEGV, file=fh_file, all_threads=True)
            faulthandler.register(signal.SIGFPE, file=fh_file, all_threads=True)
        except Exception:
            # 可能在 Windows 上不完全支持 register，但 enable 已足够用于收集崩溃堆栈
            pass
        logging.info("faulthandler 已启用，路径: %s", fh_path)
    except Exception as e:
        logging.warning("无法启用 faulthandler: %s", e)

    app = QApplication(sys.argv)
    app.setApplicationName('云墨笔记')
    app.setOrganizationName('Yunmo')            #Noway
    logging.info("正在启动")
    logging.info("加载配置文件")
    
    # 初始化语言管理器

    current_lang = config_manager.get("language", "zh-CN")
    logging.info(f"当前语言设置: {current_lang}, 正在初始化语言管理器")
    logging.info("来看日志是遇到什么问题了吗？去提个Issues吧awa~")
    logging.debug(":)欢迎加入作者的小群: 246030172")
    init_language_manager(current_lang)

    # 检查是否有命令行参数传入文件名
    file_to_open = None
    logging.info("检查命令行参数")
    if len(sys.argv) > 1:
        logging.info(f"命令行参数传入文件: {sys.argv[1]}")
        file_to_open = sys.argv[1]  # 获取第一个参数作为文件路径
    #这官方魔怔了，是个魔方


    # 加载配置中记录的 QSS 插件。
    # 注意：setStyleSheet() 是 QApplication 的 GUI 调用，不能在后台线程里执行，
    # 否则在 Windows 上触发 RPC_E_WRONG_THREAD (0x8001010d) 崩溃
    # 因此这里只把「读取插件文件内容」放到后台线程，应用样式始终在主线程完成
    try:
        # 读取插件内容（纯文件 I/O，可后台执行）
        def _read_qss_plugins():
            loaded = []
            for fname in plugin_manager.get_available_plugins():
                if not plugin_manager.fname_is_qss(fname):
                    continue
                path = os.path.join(plugin_manager.PLUGINS_DIR, fname)
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        loaded.append(f.read())
                    logging.info('读取样式插件: %s', fname)
                except Exception as e:
                    logging.error('读取 qss 插件失败 %s: %s', fname, e)
            return loaded

        def _apply_qss(qss_parts: list[str]):
            app = QApplication.instance()
            if not app or not qss_parts:
                if not qss_parts:
                    logging.info('无 QSS 插件需要应用')            #awa
                return
            combined = '\n'.join(qss_parts)
            try:
                app.setStyleSheet(combined)
                logging.info("已应用 %d 个 QSS 插件样式", len(qss_parts))
            except Exception as e:
                logging.error('应用 QSS 插件样式失败: %s', e)

        run_in_background(_read_qss_plugins, on_done=_apply_qss)
    except Exception:
        logging.exception("无法导入 plugin_manager")
    # 写不动了
    window = MainWindow(file_to_open)
    window.show()
    logging.info("主窗口显示")

    exit_code = app.exec()
    logging.info("应用程序退出，退出码: %d", exit_code)
    # 关闭可能仍驻留的 LanguageTool Java 服务器进程
    try:
        from lib_1.advanced_text_edit import shutdown_lt_checkers
        shutdown_lt_checkers()
    except Exception:
        logging.exception("关闭 LanguageTool 服务器失败")
    sys.exit(exit_code)


if __name__ == '__main__':
    main()
    #:(
