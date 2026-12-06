# -*- coding: utf-8 -*-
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
import logging
import os
import shutil
import threading
import time
from typing import List, Optional, Tuple

_DOWNLOAD_VERSION = "6.8"
_USER_AGENT = "YunmoNote-LT-Downloader/1.0 (+https://github.com/lcm-mc/)"
_CHUNK_SIZE = 1024 * 1024
# gh-proxy 加速前缀（优先使用，速度通常明显高于直连 GitHub）
GH_PROXY_PREFIX = "https://v4.gh-proxy.org/"
_GHFAST_PREFIX = "https://ghfast.top/"

# 下载进度快照：后台线程写、UI 主线程定时轮询读（避免跨线程直接操作控件）。
_progress_lock = threading.Lock()
_progress_state = {"stage": "", "done": 0, "total": 0, "source": "", "message": ""}


def _report_progress(stage: Optional[str] = None,
                     done: Optional[int] = None,
                     total: Optional[int] = None,
                     source: Optional[str] = None,
                     message: Optional[str] = None) -> None:
    """更新下载进度快照（线程安全）。

    stage 取值：starting / downloading / extracting / installed / failed。
    """
    with _progress_lock:
        if stage is not None:
            _progress_state["stage"] = stage
        if done is not None:
            _progress_state["done"] = max(0, int(done))
        if total is not None:
            _progress_state["total"] = max(0, int(total))
        if source is not None:
            _progress_state["source"] = source
        if message is not None:
            _progress_state["message"] = message


def get_download_progress() -> dict:
    """返回当前 LanguageTool 下载进度快照（供状态栏/设置页轮询）。"""
    with _progress_lock:
        return dict(_progress_state)


# ---------------------------------------------------------------------------
# 语言（内部文件格式名）→ LT language tag
# ---------------------------------------------------------------------------
# 现有 spell/检测体系可产出的自然文本语言格式名（见 detect_file_type /
# syntax_checker.check_syntax_by_format），映射到 LT 的 BCP-47 标签。
LANG_TO_LT = {
    "zh-cn": "zh-CN",
    "zh": "zh-CN",
    "cn": "zh-CN",
    "en-us": "en-US",
    "en": "en-US",
    "en-uk": "en-GB",
    "en-gb": "en-GB",
    "de-de": "de-DE",
    "de": "de-DE",
    "es-es": "es-ES",
    "es": "es-ES",
    "pl-pl": "pl-PL",
    "pl": "pl-PL",
    "fi-fi": "fi-FI",
    "fi": "fi-FI",
    "fr": "fr-FR",
    "fr-fr": "fr-FR",
    "it": "it-IT",
    "it-it": "it-IT",
    "pt": "pt-BR",
    "pt-br": "pt-BR",
    "nl": "nl",
    "ru": "ru-RU",
    "ru-ru": "ru-RU",
    "ja": "ja-JP",
    "ja-ja": "ja-JP",
    "ko": "ko-KR",
    "ko-kr": "ko-KR",
}
# 反向：识别文件扩展等需要校验“是否是候选自然语言”（非代码）
_NL_FORMAT_SET = frozenset(
    {"zh-cn", "zh", "cn", "en-us", "en", "en-uk", "en-gb", "de-de", "de",
     "es-es", "es", "pl-pl", "pl", "fi-fi", "fi", "txt", "text"}
)

# Word 文档格式名（advanced_text_edit.detect_file_type 产出）
_WORD_DOC_FORMATS = frozenset({"docx", "doc"})


def is_code_format(file_format: str) -> bool:
    """判断 file_format 是否代码结构（JSON/脚本等），代码文件不做 LT 语法红线。"""
    if not file_format:
        return True
    f = str(file_format).lower().strip()
    if f in _NL_FORMAT_SET:
        return False
    # Word 文档（.docx/.doc）是自然语言文本，不属于代码
    if f in _WORD_DOC_FORMATS:
        return False
    # 未知扩展名（非文本类）视为代码/未知，跳过 LT 以免误报
    return True


def format_to_lt(file_format: str) -> Optional[str]:
    """把内部格式名转成 LT tag；无映射或非文本则返回 None。

    Word 文档（docx/doc）本身不含语言信息，按正文内容判定：
    配置里的启用语言优先，否则用中文（简体）兜底。"""
    if not file_format:
        return None
    key = str(file_format).lower().replace("_", "-")
    if key in LANG_TO_LT:
        return LANG_TO_LT[key]
    if key in _WORD_DOC_FORMATS:
        return _preferred_nl_tag()
    # 处理 basename 化的长码，如 "english-uk"
    for alias, tag in sorted(LANG_TO_LT.items(), key=lambda x: -len(x[0])):
        if key.startswith(alias):
            return tag
    return None


def is_word_doc_format(file_format: str) -> bool:
    """是否为 Word 文档格式名（docx/doc）。"""
    if not file_format:
        return False
    return str(file_format).lower().replace("_", "-").strip() in _WORD_DOC_FORMATS


def _preferred_nl_tag() -> str:
    """Word 文档等“无原生语言”的格式：取用户启用的第一个 LT 语言，缺省 zh-CN。"""
    try:
        from app.config_manager import config_manager
        enabled = config_manager.get("lt_enabled_format_langs", []) or []
    except Exception:
        enabled = []
    for fmt in enabled:
        tag = LANG_TO_LT.get(str(fmt).lower().replace("_", "-"))
        if tag:
            return tag
    return LANG_TO_LT["zh-cn"]


def show_language_label(file_format: str) -> str:
    """设置页展示用的语言显示标签（使用 LT 规范码便于辨认）。"""
    tag = format_to_lt(file_format)
    if tag:
        return tag
    return file_format or "text"


# 设置页可启用的候选自然语言（文件内部格式名, LT tag）。文本检测能产出这些格式，
# 用户在这份清单中选择语言 → 下载 LT 后即对该语言的自动红线生效。
OFFERED_FORMAT_LANGS = [
    ("zh-cn", "中文 (简体)"),
    ("en-us", "English (US)"),
    ("en-uk", "English (UK)"),
    ("de-de", "Deutsch"),
    ("fr-fr", "Français"),
    ("es-es", "Español"),
    ("pl-pl", "Polski"),
    ("fi-fi", "Suomi"),
    ("it-it", "Italiano"),
    ("pt-br", "Português (BR)"),
    ("ru-ru", "Русский"),
    ("ja-ja", "日本語"),
    ("ko-kr", "한국어"),
]


# ---------------------------------------------------------------------------
# pack 目录 / Java 定位
# ---------------------------------------------------------------------------
def _resolve_pack_dir() -> Optional[str]:
    """确定 LanguageTool 存放目录（对应“放 src/pack 目录下”的决定）。

    优先级：1) 环境变量 YUNMO_LT_PACK_DIR  2) 配置键 lt_pack_dir
           3) 默认：源码树 src/pack（用户手工放置并解压 zip 的地方）。
    返回绝对路径；确保目录存在。绝不在 import 时初始化下载（仅建目录）。
    """
    override = os.environ.get("YUNMO_LT_PACK_DIR")
    if override:
        return _ensure(os.path.abspath(override))
    try:
        from app.config_manager import config_manager
        cfg = config_manager.get("lt_pack_dir")
        if cfg:
            return _ensure(os.path.abspath(str(cfg)))
    except Exception:
        pass
    # 兜底：源码 src/pack（与用户手工放置 LanguageTool-6.8/ 的位置一致）
    here = os.path.dirname(os.path.abspath(__file__))   # .../src/app
    pack = os.path.join(os.path.dirname(here), "pack")  # .../src/pack
    return _ensure(pack)


def _ensure(path: str) -> str:
    try:
        os.makedirs(path, exist_ok=True)
    except Exception:
        pass
    return path


def resolve_java() -> Optional[str]:
    """返回 java 可执行路径；优先配置/环境，其次 PATH。"""
    from shutil import which

    for cand in (
        os.environ.get("YUNMO_JAVA"),
        None,  # meaning PATH lookup below
    ):
        if cand:
            if os.path.isfile(cand):
                return cand
    p = which("java")
    return p


def _set_lt_env(pack_dir: str) -> None:
    """把 language_tool 的下载/安装目录指到 pack_dir（须在首次 import language_tool 前调用）。

    用直接赋值而非 setdefault：配置页里的 pack 路径可能在运行期改变，
    setdefault 会让第一次写入的默认路径永久生效，导致库去错误目录找引擎。
    """
    os.environ["LTP_PATH"] = pack_dir
    # 若 pack 内已解包出一版，则让 LT 直接使用，避免重复探测
    sub = installed_lt_dirs(pack_dir)
    if sub:
        os.environ["LTP_JAR_DIR_PATH"] = sub[0]


# ---------------------------------------------------------------------------
# 可见性 / 容量查询（不触发下载）
# ---------------------------------------------------------------------------
def pack_size_mb() -> int:
    """pack/ 目录当前占用（MB），用于设置页显示。"""
    d = _resolve_pack_dir()
    if not os.path.isdir(d):
        return 0
    total = 0
    for root, _, files in os.walk(d):
        for fn in files:
            try:
                total += os.path.getsize(os.path.join(root, fn))
            except OSError:
                pass
    return int(total // (1024 * 1024))


def installed_lt_dirs(pack_dir: Optional[str] = None) -> List[str]:
    """pack 目录下已解包的 LanguageTool-* 目录（不含下载失败残留）。"""
    d = pack_dir or _resolve_pack_dir()
    if not os.path.isdir(d):
        return []
    out = []
    for name in os.listdir(d):
        sub = os.path.join(d, name)
        if name.startswith("LanguageTool-") and os.path.isdir(sub):
            # 光有目录还不够，须含 languagetool-server.jar（下载解包完成的标志）
            jars = [f for f in os.listdir(sub)
                    if f.startswith("languagetool-server") and f.endswith(".jar")]
            if jars:
                out.append(sub)
    return sorted(out)


def is_installed() -> bool:
    """是否已把 LanguageTool 解包到 pack/。"""
    return bool(installed_lt_dirs())


def remove_all_packs() -> int:
    """递归删除 pack/ 下的 LanguageTool 目录，返回释放的 MB。返回可清除。"""
    d = _resolve_pack_dir()
    freed = pack_size_mb()
    for sub in installed_lt_dirs(d):
        if not sub:
            continue
        try:
            if os.sep != "/":
                import time
                attempts = 0
                while attempts < 5:
                    try:
                        shutil.rmtree(sub)
                        break
                    except PermissionError:
                        time.sleep(0.3)
                        attempts += 1
            else:
                shutil.rmtree(sub)
        except Exception:
            logging.exception("移除 LanguageTool 目录失败: %s", sub)
    return max(0, freed - pack_size_mb())


# ---------------------------------------------------------------------------
# 下载（后台线程调用；进度经 _report_progress 快照给 UI 轮询）
# 顺序：1) 离线：pack/<version>.zip 已由用户放下 → 本地解包不联网
#      2) gh-proxy 加速（默认首选，速度明显快于直连）
#      3) ghfast 备用镜像 → 4) GitHub 官方直连
# ---------------------------------------------------------------------------
def _canonical_release_url():
    """构造官方 GitHub release zip 链接（与库内 BASE_URL_NEW_RELEASES 一致）。"""
    ver = _DOWNLOAD_VERSION
    return ("https://github.com/jxmorris12/language_tool_python/releases/"
            f"download/LanguageTool-{ver}/LanguageTool-{ver}.zip")


def _zip_name() -> str:
    return f"LanguageTool-{_DOWNLOAD_VERSION}.zip"


def _mirror_urls() -> List[str]:
    """按推荐顺序返回下载源：gh-proxy 加速 → ghfast → 官方直连。"""
    canon = _canonical_release_url()
    return [GH_PROXY_PREFIX + canon, _GHFAST_PREFIX + canon, canon]


def _extract_zip_into(zip_path: str, pack_dir: str) -> bool:
    """把 zip 解包到 pack/，返回是否解出可用的 LanguageTool-*/ 目录。

    优先复用 language_tool_python 的 SafeZipExtractor（与其内部解包布局一致，
    保证后续库能找到引擎）；该私有接口可能随库版本升级消失，此时退回标准库
    zipfile 的安全解包（拒绝绝对路径与 ".."，按 realpath 校验落点，防止 zip-slip）。
    """
    import tempfile
    import zipfile
    from pathlib import Path

    _report_progress(stage="extracting", done=0, total=0, source=zip_path)
    with tempfile.TemporaryDirectory(dir=pack_dir) as td, \
         zipfile.ZipFile(zip_path, "r") as zf:
        try:
            from language_tool_python.download_lt import _SAFE_ZIP_EXTRACTOR
            _SAFE_ZIP_EXTRACTOR.extractall(zf, Path(pack_dir), work_dir=Path(td))
        except Exception:
            logging.debug("SafeZipExtractor 不可用，改用标准库安全解包", exc_info=True)
            if not _safe_extract_zip(zf, pack_dir):
                return False
    #  必须按本次的 pack_dir 校验，不能用全局 is_installed()（它走 _resolve_pack_dir）
    return bool(installed_lt_dirs(pack_dir))


def _safe_extract_zip(zf, pack_dir: str) -> bool:
    """标准库 zip 安全解包：拒绝绝对路径与 ".."，并校验落点仍在 pack/ 内。"""
    root = os.path.realpath(pack_dir)
    try:
        members = zf.infolist()
        total = len(members)
        for idx, member in enumerate(members, 1):
            if idx % 200 == 0:
                _report_progress(stage="extracting", done=idx, total=total)
            name = member.filename.replace("\\", "/")
            if not name or name.startswith("/") or ".." in name.split("/"):
                logging.warning("跳过可疑 zip 成员: %s", member.filename)
                continue
            dest = os.path.realpath(os.path.join(root, name))
            if dest != root and not dest.startswith(root + os.sep):
                logging.warning("跳过越界 zip 成员: %s", member.filename)
                continue
            if member.is_dir():
                os.makedirs(dest, exist_ok=True)
            else:
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with zf.open(member) as src, open(dest, "wb") as out:
                    shutil.copyfileobj(src, out)
    except Exception:
        logging.exception("标准库解包 zip 失败: %s", zf.filename)
        return False
    return True


def _download_once(url: str, tmp: str) -> int:
    """单次流式下载（支持断点续传）到 tmp，返回最终字节数；不完整则抛异常。

    速度优化：1MB 分块 + 连接/读超时分离；若 URL 走 gh-proxy，Content-Length 由
    代理给出，仍可做完整性比对与断点续传。
    """
    import requests

    log = logging.getLogger(__name__)
    resume_from = os.path.getsize(tmp) if os.path.exists(tmp) else 0
    headers = {"User-Agent": _USER_AGENT}
    if resume_from > 0:
        headers["Range"] = f"bytes={resume_from}-"
    with requests.get(url, stream=True, timeout=(20, 120), headers=headers) as r:
        if r.status_code == 416 and resume_from > 0:
            log.info("服务器返回 416，认为 .part 已完整: %s", tmp)
            return resume_from
        r.raise_for_status()
        if r.status_code == 206 and resume_from > 0:
            mode, done = "ab", resume_from
            try:
                total = int(r.headers.get("Content-Range", "").rsplit("/", 1)[1])
            except (IndexError, ValueError):
                total = 0
        else:
            mode, done = "wb", 0
            try:
                total = int(r.headers.get("Content-Length") or 0)
            except (TypeError, ValueError):
                total = 0
        encoding = (r.headers.get("Content-Encoding") or "").lower()
        if encoding and encoding != "identity":
            total = 0
        _report_progress(stage="downloading", done=done, total=total, source=url)
        with open(tmp, mode) as f:
            for chunk in r.iter_content(chunk_size=_CHUNK_SIZE):
                if not chunk:
                    continue
                f.write(chunk)
                done += len(chunk)
                _report_progress(done=done)
        true_size = os.path.getsize(tmp)
        if total and true_size != total:
            raise IOError(f"下载不完整：{true_size}/{total} 字节")
        return true_size


def _download_to_file(url: str, dest: str, attempts: int = 3) -> int:
    """带自动重试与断点续传地把 url 下载到 dest，成功返回字节数。"""
    log = logging.getLogger(__name__)
    tmp = dest + ".part"
    last_exc = None
    for attempt in range(1, attempts + 1):
        try:
            log.info("正在下载 LanguageTool（第 %d/%d 次）: %s", attempt, attempts, url)
            size = _download_once(url, tmp)
            os.replace(tmp, dest)
            log.info("下载完成: %d MB -> %s", size // (1024 * 1024), dest)
            return size
        except Exception as e:  # 网络/磁盘异常统一重试
            last_exc = e
        if attempt < attempts:
            delay = min(8, 2 ** (attempt - 1))
            log.warning("下载失败（第 %d 次）: %s，%d 秒后重试", attempt, last_exc, delay)
            time.sleep(delay)
    try:
        if os.path.exists(tmp):
            os.remove(tmp)
    except OSError:
        pass
    if last_exc is not None:
        raise last_exc
    raise RuntimeError("下载失败")


def _try_sources(pack_dir: str, zip_path: str) -> bool:
    """依次试镜像/直连下载 zip 并解包，返回是否最终安装成功。"""
    zip_name = os.path.basename(zip_path)
    # 若 pack 下(或上一级目录)已有该版本 zip，优先离线
    offline = [p for p in (zip_path,
                           os.path.join(os.path.dirname(pack_dir), zip_name))
               if os.path.isfile(p)]
    if offline:
        try:
            _report_progress(stage="extracting", source=offline[0])
            if _extract_zip_into(offline[0], pack_dir):
                logging.info("使用本地 zip 离线安装成功: %s", offline[0])
                _report_progress(stage="installed", message="offline")
                return True
            logging.warning("离线 zip 无效（未发现引擎目录），继续尝试联网: %s", offline[0])
        except Exception as e:
            logging.error("离线 zip 解包失败: %s，继续尝试联网", e)
    last_err = None
    for url in _mirror_urls():
        try:
            _download_to_file(url, zip_path)
            if _extract_zip_into(zip_path, pack_dir):
                _report_progress(stage="installed", message=url)
                return True
            logging.warning("zip 解包后未发现可用引擎，继续试下一个源: %s", url)
            try:
                os.remove(zip_path)  # 删掉坏包，避免下次误当成离线包
            except OSError:
                pass
        except Exception as e:
            last_err = e
            logging.warning("源 %s 失败: %s（尝试下一个）", url, e)
    if last_err:
        logging.error("LanguageTool 未从任何源成功安装: %s", last_err)
    _report_progress(stage="failed", message=str(last_err or ""))
    return False


def download_lt_now() -> bool:
    """下载并按优先级方案安装 LanguageTool 到 pack/。须在后台线程调用。

    返回是否已可用。网络不可达时会抛出带中文提示的 RuntimeError。
    进度：get_download_progress() 轮询（状态栏/设置页显示百分比）。
    """
    logging.info("开始准备 LanguageTool ...")
    _report_progress(stage="starting", done=0, total=0, source="", message="")
    if is_installed():
        logging.info("LanguageTool 已安装，无需重复下载")
        _report_progress(stage="installed", message="already")
        return True
    pack_dir = _resolve_pack_dir()
    _set_lt_env(pack_dir)
    if not resolve_java():
        _report_progress(stage="failed", message="java")
        raise RuntimeError("未找到 Java（LanguageTool 6.8 需要 Java 17 及以上，推荐 21）。"
                           "请先安装 Java，并通过环境变量 YUNMO_JAVA 或系统 PATH 配置。")
    zip_path = os.path.join(pack_dir, _zip_name())
    ok = _try_sources(pack_dir, zip_path)
    installed = bool(installed_lt_dirs(pack_dir))
    if not ok and not installed:
        raise RuntimeError(
            "LanguageTool 下载失败：已依次尝试 gh-proxy 加速、ghfast 与 GitHub 直连，"
            "并对网络错误自动重试/断点续传，仍未成功。"
            f"如仍失败，请在有网络的机器下载 {_zip_name()} 放到本地 pack 目录"
            f"（{pack_dir}）后点“下载并启用”重试（会自动离线安装）。")
    return installed


# ---------------------------------------------------------------------------
# 语法检查工作进程
# ---------------------------------------------------------------------------
class LanguageToolChecker:
    """对单个绝对 LT tag 复用检查的封装（一个 tag 复用同一台 Java 服务器）。

    属性：
      _tool: LanguageTool 实例（惰性创建；创建即拉起/复用 Java 进程）
      _lock: 内部串行化（同一服务器一次处理一个请求；language_tool_python 内部
             已有请求并发锁，此处再加一层防止文档频繁触发时叠加）
    线程：本类不为调用者新开线程；调用者负责在后台线程调用 check_text()。
    """

    def __init__(self, lt_tag: str, granular: str):
        self.tag = lt_tag
        self.granular = granular      # 内部文件格式名
        self._tool = None
        self._lock = threading.Lock()
        self._last_error: Optional[str] = None

    def _ensure_tool(self):
        # 持锁做 check-then-create，避免并发 check_text 重复创建 LanguageTool（泄漏 Java 进程）
        with self._lock:
            if self._tool is None:
                # 让 LT 使用 pack 目录（可能已下载）；否则 LT 会回落到 ~/.cache 找不到引擎
                try:
                    _set_lt_env(_resolve_pack_dir())
                except Exception:
                    pass
                from language_tool_python import LanguageTool
                self._tool = LanguageTool(language=self.tag)
            return self._tool

    def check_text(self, content: str, limit: int = 400) -> List[Tuple[int, int, str]]:
        """在后台线程检查给定文本，返回 [(start, length, message), ...]。

        只返回可映射到原文本 offset 的匹配，忽略 ruleIssueType 与拼写类别混合；
        为限制负载最多取前 limit 条。
        """
        if not content or not content.strip():
            return []
        if len(content) > 200_000:
            # 超大文本剪到头部段落，避免耗时过长
            content = content[:200_000]
        try:
            tool = self._ensure_tool()
            with self._lock:
                if self._tool is None:
                    raise RuntimeError(self._last_error or "LT 未初始化")
                matches = tool.check(content)
        except Exception as e:
            self._last_error = str(e)
            # 异常路径关闭底层 server 再置空，避免 Java 子进程泄漏
            with self._lock:
                tool, self._tool = self._tool, None
            if tool is not None:
                try:
                    tool.close()
                except Exception:
                    pass
            logging.warning("LT 检查失败 tag=%s: %s", self.tag, e)
            return []
        out = []
        for m in matches[:limit]:
            try:
                off = getattr(m, "offset", None)
                ln = getattr(m, "error_length", None)
                if ln is None:
                    ln = getattr(m, "length", None)  # 旧库兼容
                msg = getattr(m, "message", "") or ""
                if off is None or ln is None:
                    continue
                out.append((int(off), int(ln), str(msg)))
            except Exception:
                continue
        return out

    def close(self):
        # 持锁交换并置空，保证与 check_text/_ensure_tool 无竞争
        with self._lock:
            tool, self._tool = self._tool, None
        if tool is not None:
            try:
                tool.close()
            except Exception:
                pass

    @property
    def last_error(self) -> Optional[str]:
        return self._last_error


# ---------------------------------------------------------------------------
# 一个应用内共享的存在性标记：按 pack 目录建立，避免重复 import 副作用
# ---------------------------------------------------------------------------
_inited = False
_inited_lock = threading.Lock()


def ensure_lt_ready() -> bool:
    """应用启动时调用一次：若 pack 已解包，则把 LTP 指向 pack 供后续 check 用。

    不触发任何下载 / 不拉起服务器。
    """
    global _inited
    with _inited_lock:
        if _inited:
            return is_installed()
        pack_dir = _resolve_pack_dir()
        _set_lt_env(pack_dir)
        _inited = True
        return is_installed()
