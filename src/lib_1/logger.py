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

import logging
import os

LOG_DIR = os.path.join(os.path.dirname(__file__), '..', 'log')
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
    ch = logging.StreamHandler()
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
        # If file handler cannot be created, at least log to console
        logger.warning('无法创建日志文件: %s', e)   #两个笨蛋正在对视0v0

def get_logger():
    return logger
