"""
Copyright (C) LCM_MC (https://github.com/lcm-mc/ https://gitee.com/liu-chimo/) 2022-2026

Copyright (C) LCMLCMLCM_ (https://github.com/LCMLCMLCMLCMM/) 2022-2023

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
"""

import os
import sys
import logging
import threading
from logging.handlers import RotatingFileHandler
from PySide6.QtCore import QTimer, QObject, Signal


# 跨线程把「首次轮询」安全排队到主线程的单例 QObject。
# QTimer.singleShot 必须在含事件循环的线程调用；用信号（跨线程自动 QueuedConnection）
# 把轮询起点抛回主线程，其后 QTimer 都在主线程事件循环里续跑，避免后台线程调用时永不触发。
class _MainThreadScheduler(QObject):
    _invoke = Signal(object)

    def __init__(self):
        super().__init__()
        # 必须连接实例方法（而非静态方法/普通函数）：这样接收方是 QObject（本对象），
        # 跨线程 emit 时才会以 QueuedConnection 回到本对象所属的主线程执行。
        self._invoke.connect(self._run)

    def _run(self, fn):
        try:
            fn()
        except Exception:
            logging.exception("主线程调度回调执行失败")


_scheduler = None
_scheduler_lock = threading.Lock()


def _get_scheduler():
    """惰性创建主线程调度器（保证首次创建发生在 GUI 主线程）。"""
    global _scheduler
    if _scheduler is None:
        with _scheduler_lock:
            if _scheduler is None:
                _scheduler = _MainThreadScheduler()
    return _scheduler


#  帮助在后台运行阻塞任务并将结果传回主线程
def run_in_background(func, on_done=None, on_error=None):
    """
    可读性？不存在的
    """
    result = {'res': None, 'err': None}
    # 用 Event 作为「工作线程完成」的同步点：done.set() 与 done.is_set() 提供
    # 内存屏障，主线程读到已完成后才安全读取 result，避免跨线程数据竞争。
    done = threading.Event()

    def _worker():              # 何意味
        try:
            result['res'] = func()
        except Exception as e:
            logging.exception("后台任务发生异常")
            result['err'] = e
        finally:
            done.set()

    t = threading.Thread(target=_worker, daemon=True)
    t.start()

    def _poll():
        if not done.is_set():
            QTimer.singleShot(50, _poll)
            return
        if result.get('err') and on_error:
            try:
                on_error(result['err'])
            except Exception:
                logging.exception("on_error 回调执行时发生异常")
        else:
            if on_done:
                try:
                    on_done(result.get('res'))              #  脑子靠耶
                except Exception:
                    logging.exception("on_done 回调执行时发生异常")

    # 经主线程单例信号把首次轮询排队到主线程事件循环执行
    _get_scheduler()._invoke.emit(_poll)
    return t

def clear_log_files(log_dir):
    """
    清理日志目录中的日志文件：
    1. 关闭并移除指向该目录的日志文件处理器；
    2. 删除目录中的日志文件（若文件被占用无法删除，则回退为清空内容）；
    3. 重建被关闭的文件处理器，确保后续日志继续写入。

    返回 (removed_files, errors)：
        removed_files: 已删除（或清空）的文件名列表
        errors: 清理过程中产生的错误信息列表
    """
    abs_log_dir = os.path.abspath(log_dir)
    targets = []      #  (logger, baseFilename, is_rotating, formatter)
    errors = []
    removed_files = []

    #  1. 关闭并移除指向日志目录的文件处理器
    for logger in (logging.getLogger(), logging.getLogger('yunmo')):
        for handler in list(logger.handlers):
            if isinstance(handler, logging.FileHandler):
                try:
                    if os.path.abspath(handler.baseFilename).startswith(abs_log_dir + os.sep):
                        targets.append((logger, handler.baseFilename, isinstance(handler, RotatingFileHandler), handler.formatter))
                        handler.close()
                        logger.removeHandler(handler)
                        logging.debug("已关闭日志处理器: %s", handler.baseFilename)
                except Exception as e:
                    errors.append(f"关闭日志处理器失败: {e}")

    #  2. 删除日志文件（失败时回退为截断清空）
    if os.path.isdir(log_dir):
        for name in sorted(os.listdir(log_dir)):
            file_path = os.path.join(log_dir, name)
            if not os.path.isfile(file_path):
                continue
            try:
                os.remove(file_path)
                removed_files.append(name)
            except Exception as e:
                errors.append(f"删除 {name} 失败: {e}")
                try:
                    with open(file_path, 'w', encoding='utf-8'):
                        pass
                    removed_files.append(f"{name} (已清空内容)")
                except Exception as e2:
                    errors.append(f"清空 {name} 失败: {e2}")

    #  3. 重建被关闭的文件处理器，保证后续日志仍然写入
    for logger, base_filename, rotating, formatter in targets:
        try:
            if rotating:
                handler = RotatingFileHandler(base_filename, maxBytes=5 * 1024 * 1024, backupCount=3, encoding='utf-8')
            else:
                handler = logging.FileHandler(base_filename, encoding='utf-8')
            if formatter is not None:
                handler.setFormatter(formatter)
            logger.addHandler(handler)
            logging.debug("已重建日志处理器: %s", base_filename)
        except Exception as e:
            errors.append(f"重建日志处理器 {base_filename} 失败: {e}")           # FUUUUUUUUUUUUUUUUUUUUCK

    return removed_files, errors


def is_compiled_app():
    """是否运行在编译产物（PyInstaller / Nuitka standalone）中。"""
    if getattr(sys, 'frozen', False):
        return True
    argv0 = sys.argv[0] if sys.argv else ''
    return bool(argv0) and argv0.lower().endswith('.exe') and os.path.isfile(argv0)


def app_executable():
    """返回当前应用可执行文件路径。

    - PyInstaller：sys.executable 即 exe；
    - Nuitka standalone：sys.executable 指向不存在的 python.exe，真实 exe 在 argv[0]；
    - 源码运行：sys.executable 即 python 解释器。
    """
    if getattr(sys, 'frozen', False):
        return sys.executable
    argv0 = sys.argv[0] if sys.argv else ''
    if argv0.lower().endswith('.exe') and os.path.isfile(argv0):
        return os.path.abspath(argv0)
    return sys.executable
