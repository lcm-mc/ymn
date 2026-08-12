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
        logger.warning('无法创建日志文件: %s', e)

def get_logger():
    return logger
