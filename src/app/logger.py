"""
Copyright (C) LCM_MC (https://github.com/lcm-mc/ https://gitee.com/liu-chimo/) 2022-2026
Copyright (C) Konrad Müller (https://gitee.com/konard_muller) 2025-2026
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

import logging
import os

LOG_DIR = os.path.join(os.path.dirname(__file__), '..', 'log')
# TODO(audit): [low] 此处日志写到 latest.log，而 main.py 写到 yunmo.log，同一目录两份日志文件不一致，排查时易混淆；建议统一日志文件命名
LOG_FILE = os.path.join(LOG_DIR, 'latest.log')

if not os.path.exists(LOG_DIR):
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
    except Exception:
        pass

logger = logging.getLogger('yunmo')
logger.setLevel(logging.DEBUG)
# avoid duplicate handlers in interactive runs
if not logger.handlers:
    ch = logging.StreamHandler()            #嗯....
    ch.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    ch.setFormatter(formatter)
    logger.addHandler(ch)

    try:
        fh = logging.FileHandler(LOG_FILE, encoding='utf-8')
        fh.setLevel(logging.DEBUG)
        fh.setFormatter(formatter)
        logger.addHandler(fh)
    except Exception as e:
        # 如果无法创建文件处理器，至少记录到控制台
        logger.warning('无法创建日志文件: %s', e)   #两个笨蛋正在对视0v0

def get_logger():
    return logger


# 记录日志文件的写入位置，便于排查
logger.debug('app.logger 已初始化，日志文件: %s', LOG_FILE)
