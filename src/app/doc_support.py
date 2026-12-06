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

"""Word 文档（.docx / .doc）的纯文本提取。

设计要点（性能优先）：
- 不依赖 python-docx 的 “重建文档树” 路径：.docx 本质是 zip + WordprocessingML，
  这里直接流式解析 ``word/document.xml``，内存与耗时都明显低于逐段落建对象；
  若 zig 版 CPython 无 lxml，则退回 ElementTree（C 加速）实现。
- ``.doc``（97-2003 复合二进制）同样不依赖任何外部软件：内置 OLE2/CFB 容器解析
  + Word 97 FIB / Clx 片段表解析，直接取出正文文本。仅在内置解析失败（例如
  Word 95 格式或加密文档）时才退回系统转换器：Windows → Word COM，
  macOS → ``textutil``，Linux → ``antiword`` / ``catdoc`` / ``wvText``。
- 提取结果带 ``.docx`` 的段落/表格单元边界换行，便于编辑器与 LanguageTool 使用。
"""

import io
import os
import re
import shutil
import subprocess
import tempfile
import zipfile

# 一次解析的 XML 上限（防御异常/巨型的 document.xml）：默认 256MB，可用环境变量覆盖
_MAX_XML_BYTES = 256 * 1024 * 1024

DOC_EXTENSIONS = ("doc", "docx", "docm", "dotx")

# .doc 正文里的分页符（0x0C）、可选连字符（0x1E）等不可见控制字符
_DOC_PAGE_BREAKS = frozenset("\x0c")

# WordprocessingML 命名空间
_NS_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# .docx 里带正文的部件（主文档 + 页眉/页脚 + 脚注/尾注）
_BODY_PART = re.compile(r"^word/(document|header\d*|footer\d*|footnotes|endnotes)\.xml$")

# 各部件被包裹进合成根元素前要剥掉的 XML 声明（声明只能出现在文档开头）
_XML_DECL = re.compile(rb"^\s*<\?xml[^>]*\?>")


class DocExtractionError(RuntimeError):
    """提取 Word 文本失败（缺依赖、文件损坏、系统无转换器）。"""


def is_word_file(file_path) -> bool:
    """按扩展名判断是否为 Word 文档。"""
    if not file_path:
        return False
    ext = os.path.splitext(str(file_path))[1].lstrip(".").lower()
    return ext in DOC_EXTENSIONS


# ---------------------------------------------------------------------------
# .docx（OOXML）
# ---------------------------------------------------------------------------
def _xml_parser():
    """返回一个可增量构造的 XML 解析器工厂（lxml 优先，缺失时用 ElementTree）。"""
    try:
        from lxml import etree
        return etree.XMLPullParser, etree
    except Exception:
        import xml.etree.ElementTree as ET
        return ET.XMLPullParser, ET


def _iter_paragraph_texts(xml_bytes):
    """流式产出每个 ``<w:p>`` 段落的纯文本（遇到段落结束即产出，做大文档友好的增量解析）。"""
    parser_factory, _mod = _xml_parser()
    parser = parser_factory(events=("end",))
    ns_p = _NS_W + "p"
    ns_t = _NS_W + "t"
    ns_tab = _NS_W + "tab"
    ns_br = _NS_W + "br"
    ns_cr = _NS_W + "cr"
    parts = []
    # 大块喂给解析器（lxml 增量解析在 4KB 级别喂入时开销偏高）
    chunk = 1024 * 1024
    try:
        for start in range(0, len(xml_bytes), chunk):
            parser.feed(xml_bytes[start:start + chunk])
            for _event, elem in parser.read_events():
                tag = elem.tag if isinstance(elem.tag, str) else ""
                if tag == ns_t:
                    if elem.text:
                        parts.append(elem.text)
                elif tag == ns_tab:
                    parts.append("\t")
                elif tag in (ns_br, ns_cr):
                    parts.append("\n")
                elif tag == ns_p:
                    if parts:
                        yield "".join(parts)
                        parts = []
                    else:
                        yield ""
        parser.close()
    except DocExtractionError:
        raise
    except Exception as exc:  # 解析器抛出的 XML 错误
        raise DocExtractionError(f"解析 document.xml 失败: {exc}") from exc
    if parts:
        yield "".join(parts)


def extract_docx_text(file_path) -> str:
    """提取 .docx / .docm / .dotx 的纯文本（段落按行、表格单元按制表符）。"""
    try:
        with zipfile.ZipFile(file_path, "r") as zf:
            names = [n for n in zf.namelist() if _BODY_PART.match(n)]
            # 主文档必须排第一，页眉页脚等附加部件按名字顺序追加
            names.sort(key=lambda n: (n != "word/document.xml", n))
            if "word/document.xml" not in names:
                raise DocExtractionError("不是有效的 Word 文档：缺少 word/document.xml")
            chunks = []
            for name in names:
                info = zf.getinfo(name)
                if info.file_size > _MAX_XML_BYTES:
                    raise DocExtractionError(
                        f"{name} 体积过大（{info.file_size / 1024 / 1024:.1f}MB），已跳过解析")
                xml_bytes = _XML_DECL.sub(b"", zf.read(info), count=1)
                # 片段不是完整 XML 文档：包一层根元素再流式解析
                wrapped = b"<root>" + xml_bytes + b"</root>"
                if chunks:
                    chunks.append("\n")
                chunks.extend(_iter_paragraph_texts(wrapped))
    except DocExtractionError:
        raise
    except zipfile.BadZipFile as exc:
        raise DocExtractionError("不是有效的 .docx 文件（zip 结构损坏）") from exc
    except OSError as exc:
        raise DocExtractionError(f"读取文件失败: {exc}") from exc
    # 去掉尾部多余空行，正文整体保留
    return "\n".join(chunks).rstrip("\n")


# ---------------------------------------------------------------------------
# .doc（Word 97-2003 二进制）
# ---------------------------------------------------------------------------
def _doc_to_text_windows(file_path, out_path) -> bool:
    """用 Word COM 另存为纯文本。无 Word（或缺 pywin32/comtypes）时返回 False。"""
    com_initialized = False
    try:
        import pythoncom  # type: ignore
        pythoncom.CoInitialize()
        com_initialized = True
    except Exception:
        pass
    app = None
    doc = None
    try:
        try:
            import win32com.client as _w32  # type: ignore
            app = _w32.DispatchEx("Word.Application")
        except Exception:
            try:
                import comtypes.client as _ct  # type: ignore
                app = _ct.CreateObject("Word.Application")
            except Exception:
                # 系统没装 Word：改用命令行转换器
                return False
        app.Visible = False
        try:
            app.DisplayAlerts = 0
        except Exception:
            pass
        doc = app.Documents.Open(os.path.abspath(file_path), ReadOnly=True,
                                 AddToRecentFiles=False, ConfirmConversions=False)
        # wdFormatUnicodeText = 7（带 BOM 的 UTF-16LE）；先存再按 utf-8-sig 读取更稳
        doc.SaveAs2(os.path.abspath(out_path), FileFormat=7)
        return os.path.isfile(out_path) and os.path.getsize(out_path) > 0
    except Exception:
        return False
    finally:
        try:
            if doc is not None:
                doc.Close(SaveChanges=0)
        except Exception:
            pass
        try:
            if app is not None:
                app.Quit()
        except Exception:
            pass
        if com_initialized:
            try:
                import pythoncom  # type: ignore
                pythoncom.CoUninitialize()
            except Exception:
                pass


def _decode_any(raw: bytes) -> str:
    """把转换器输出的字节尽量解码为文本（嗅探 UTF-16/UTF-8 BOM）。"""
    if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
        return raw.decode("utf-16", errors="replace")
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw[3:].decode("utf-8", errors="replace")
    for enc in ("utf-8", "gb18030"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def _doc_to_text_cli(file_path):
    """用系统命令行转换器（textutil / antiword / catdoc / wvText）提取 .doc 文本。"""
    if shutil.which("textutil"):
        proc = subprocess.run(
            ["textutil", "-convert", "txt", "-stdout", os.path.abspath(file_path)],
            capture_output=True, timeout=120)
        if proc.returncode == 0 and proc.stdout:
            return _decode_any(proc.stdout)
    for tool, args in (
        ("antiword", ["-m", "UTF-8.txt"]),
        ("antiword", []),
        ("catdoc", ["-d", "utf-8"]),
    ):
        exe = shutil.which(tool)
        if not exe:
            continue
        proc = subprocess.run([exe] + args + [os.path.abspath(file_path)],
                              capture_output=True, timeout=120)
        if proc.returncode == 0 and proc.stdout:
            return _decode_any(proc.stdout)
    exe = shutil.which("wvText")
    if exe:
        tmp_txt = None
        try:
            fd, tmp_txt = tempfile.mkstemp(suffix=".txt")
            os.close(fd)
            proc = subprocess.run([exe, os.path.abspath(file_path), tmp_txt],
                                  capture_output=True, timeout=120)
            if proc.returncode == 0 and os.path.isfile(tmp_txt):
                with open(tmp_txt, "rb") as fh:
                    return _decode_any(fh.read())
        finally:
            if tmp_txt and os.path.isfile(tmp_txt):
                try:
                    os.remove(tmp_txt)
                except OSError:
                    pass
    return None


# ---------------------------------------------------------------------------
# .doc（Word 97-2003，OLE2 复合文档）内置解析：不依赖 Word / LibreOffice / antiword
# ---------------------------------------------------------------------------
_CFB_MAGIC = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
_CFB_END = 0xFFFFFFFE


def _cfb_read_stream(data: bytes, names):
    """从 OLE2/CFB 容器里取出指定名字的流（如 WordDocument / 1Table 或 0Table）。

    纯标准库实现：解析 FAT / 目录项 / MiniFAT，只在需要时才组装目标流。
    返回 dict{名字: bytes}，找不到流则为空 dict；文件不是 CFB 或结构损坏时抛出 ValueError。
    """
    if len(data) < 512 or data[:8] != _CFB_MAGIC:
        raise ValueError("不是 OLE2 复合文档（可能是 RTF 或 HTML 伪装的 .doc）")
    sector_shift = int.from_bytes(data[30:32], "little")
    mini_shift = int.from_bytes(data[32:34], "little")
    sector_size = 1 << sector_shift
    mini_size = 1 << mini_shift
    if sector_size not in (512, 4096) or mini_size != 64:
        raise ValueError("CFB 扇区大小异常")
    num_fat = int.from_bytes(data[44:48], "little")
    first_dir = int.from_bytes(data[48:52], "little")
    mini_cutoff = int.from_bytes(data[56:60], "little")
    first_minifat = int.from_bytes(data[60:64], "little")
    first_difat = int.from_bytes(data[68:72], "little")
    num_difat = int.from_bytes(data[72:76], "little")

    def sector_off(sid):
        off = (sid + 1) * sector_size
        if off + sector_size > len(data):
            raise ValueError("扇区越界")
        return off

    def sector(sid):
        off = sector_off(sid)
        return data[off:off + sector_size]

    # DIFAT → FAT 扇区号列表
    fat_sids = []
    for i in range(109):
        v = int.from_bytes(data[76 + i * 4:80 + i * 4], "little")
        if v < _CFB_END:
            fat_sids.append(v)
    sid = first_difat
    guard = 0
    while sid < _CFB_END and len(fat_sids) < num_fat and guard <= num_difat:
        blk = sector(sid)
        for i in range(0, sector_size // 4 - 1):
            v = int.from_bytes(blk[i * 4:i * 4 + 4], "little")
            if v < _CFB_END:
                fat_sids.append(v)
        sid = int.from_bytes(blk[-4:], "little")
        guard += 1
    fat = []
    for fsid in fat_sids[:num_fat]:
        blk = sector(fsid)
        for i in range(sector_size // 4):
            fat.append(int.from_bytes(blk[i * 4:i * 4 + 4], "little"))

    def chain(start):
        out = []
        cur = start
        while cur < _CFB_END and len(out) < len(fat) + 1:
            if cur >= len(fat):
                break
            out.append(cur)
            cur = fat[cur]
        return out

    # 目录项：每个 128 字节，前 64 字节是 UTF-16LE 名字
    dir_bytes = b"".join(sector(s) for s in chain(first_dir))
    entries = []
    mini_stream = b""
    for i in range(0, len(dir_bytes) - 127, 128):
        raw = dir_bytes[i:i + 128]
        name_len = int.from_bytes(raw[64:66], "little")
        name = raw[:max(0, min(name_len, 64) - 2)].decode("utf-16-le", errors="replace")
        etype = raw[66]
        start = int.from_bytes(raw[116:120], "little")
        size = int.from_bytes(raw[120:128], "little")
        if etype == 5:            # root entry：它的流是 MiniFAT 的容器
            mini_stream = b"".join(sector(s) for s in chain(start)) if start < _CFB_END else b""
            continue
        if etype != 2:
            continue              # 只取非空流（storage / 空项 都跳过）
        entries.append((name, etype, start, size))
    if not entries:
        raise ValueError("CFB 目录中没有可读的流")
    minifat = []
    if first_minifat < _CFB_END:
        for msid in chain(first_minifat):
            blk = sector(msid)
            minifat.extend(int.from_bytes(blk[i:i + 4], "little") for i in range(0, sector_size, 4))

    def read_chain(start, size):
        out = bytearray()
        for sid in chain(start):
            out.extend(sector(sid))
            if len(out) >= size:
                break
        return bytes(out[:size])

    def read_mini(start, size):
        out = bytearray()
        cur = start
        while cur < _CFB_END and len(out) < size and cur < len(minifat):
            chunk = mini_stream[cur * mini_size:(cur + 1) * mini_size]
            if not chunk:
                break
            out.extend(chunk)
            cur = minifat[cur]
        return bytes(out[:size])

    wanted = {n.lower(): n for n in names}
    found = {}
    for name, etype, start, size in entries:
        key = name.lower()
        if etype != 2 or key not in wanted or key in found:
            continue
        if size < mini_cutoff:
            found[key] = read_mini(start, size)
        else:
            found[key] = read_chain(start, size)
    if "0table" in found:
        found["1table"] = found.pop("0table")
    return found


def _doc_pieces(word: bytes, table: bytes) -> str:
    """从 WordDocument 主文档区还原正文文本（Word 97-2003 FIB + Clx 片段表）。

    只处理 CP 落在主文档区（0..ccpText）的片段：页眉页脚、脚注、批注的文本放在
    其它 CP 区间里，纯文本提取不需要。
    """
    if len(word) < 0x1AA:
        raise ValueError("WordDocument 流过短")
    magic = int.from_bytes(word[0:2], "little")
    if magic not in (0xA5EC, 0xA5DC):
        raise ValueError("不是 Word 97-2003 主文档流")
    if int.from_bytes(word[0x0A:0x0C], "little") < 0x00C0:
        raise ValueError("Word 文档版本过旧（低于 Word 97），无法解析")
    ccp_text = int.from_bytes(word[0x4C:0x50], "little")
    fc_clx = int.from_bytes(word[0x1A2:0x1A6], "little")
    lcb_clx = int.from_bytes(word[0x1A6:0x1AA], "little")
    if not lcb_clx or fc_clx + lcb_clx > len(table):
        raise ValueError("文档缺少 Clx 文本索引")
    clx = table[fc_clx:fc_clx + lcb_clx]
    # Clx = 若干 Prc(0x01) + 一个 Pcdt(0x02)
    pos = 0
    pcdt = None
    while pos < len(clx):
        kind = clx[pos]
        if kind == 0x01:
            cb = int.from_bytes(clx[pos + 1:pos + 3], "little")
            pos += 3 + cb
        elif kind == 0x02:
            lcb = int.from_bytes(clx[pos + 1:pos + 5], "little")
            pcdt = clx[pos + 5:pos + 5 + lcb]
            break
        else:
            raise ValueError("Clx 结构异常")
    if pcdt is None:
        # 没有任何文本（空文档）
        return ""
    n = (len(pcdt) - 4) // 12
    if n <= 0:
        return ""
    cps = [int.from_bytes(pcdt[i * 4:i * 4 + 4], "little") for i in range(n + 1)]
    pcd_base = (n + 1) * 4
    parts = []
    for i in range(n):
        cp_start, cp_end = cps[i], cps[i + 1]
        if cp_start == cp_end or cp_start >= ccp_text:
            continue
        pcd = pcdt[pcd_base + i * 8: pcd_base + i * 8 + 8]
        if len(pcd) < 8:
            break
        fc_raw = int.from_bytes(pcd[2:6], "little")
        prm = pcd[6:8]
        if prm != b"\x00\x00":
            raise ValueError("文档片段带有不可解析的快速保存属性")
        compressed = bool(fc_raw & 0x40000000)
        fc = fc_raw & 0x3FFFFFFF
        cch = cp_end - cp_start
        if cp_start + cch > ccp_text:
            cch = ccp_text - cp_start     # 主文档区之外还有页眉/脚注等 CP，纯文本不要
        if cch <= 0:
            continue
        if compressed:
            fc //= 2
            if fc + cch > len(word):
                raise ValueError("文本片段越界")
            # 压缩片段用 cp1252 的单字节字符；0x81/0x8D 等在 cp1252 里没有定义，
            # 直接丢弃比显示成 U+FFFD 更接近原意（Word 基本不会写入这些字节）。
            parts.append(word[fc:fc + cch].decode("cp1252", errors="ignore"))
        else:
            if fc + cch * 2 > len(word):
                raise ValueError("文本片段越界")
            parts.append(word[fc:fc + cch * 2].decode("utf-16-le", errors="replace"))
    return "".join(parts)


def _doc_clean(text: str) -> str:
    """把 Word 的域代码、分页符等控制字符整理成纯文本。"""
    # 域结构：0x13 指令 0x14 结果 0x15 —— 只保留结果（如 HYPERLINK "..." 后面的显示文字）
    out = []
    in_result = []          # 每个域的当前阶段：False=指令区，True=结果区
    for ch in text:
        if ch == "\x13":
            in_result.append(False)
            continue
        if ch == "\x14":
            if in_result:
                in_result[-1] = True
            continue
        if ch == "\x15":
            if in_result:
                in_result.pop()
            continue
        if in_result and not in_result[-1]:
            continue        # 仍在域指令里
        if ch in _DOC_PAGE_BREAKS:
            continue        # 分页符：编辑器里按段落处理，不产生空行
        if ch in ("\r", "\x0b"):
            out.append("\n")
        elif ch == "\x07":
            out.append("\t")     # 表格单元格/行结束符
        elif ch in ("\x08", "\x01", "\x02", "\x05", "\x1e", "\x1f"):
            continue
        else:
            out.append(ch)
    return "".join(out)


def _doc_text_builtin(data: bytes) -> str:
    """.doc 内置提取（无外部依赖）。"""
    streams = _cfb_read_stream(data, ["WordDocument", "1Table", "0Table"])
    word = streams.get("worddocument")
    if not word:
        raise ValueError("缺少 WordDocument 流")
    table = streams.get("1table") or streams.get("0table") or b""
    return _doc_clean(_doc_pieces(word, table))


def extract_doc_text(file_path) -> str:
    """提取 .doc（Word 97-2003）纯文本：内置解析优先，系统转换器兜底。"""
    with open(file_path, "rb") as fh:
        data = fh.read()
    try:
        text = _doc_text_builtin(data)
        return text.rstrip("\r\n")
    except Exception as exc:
        builtin_error = exc
    # 内置解析失败时才尝试外部转换器；此处需要临时目录
    tmp_dir = tempfile.mkdtemp(prefix="yunmo_doc_")
    try:
        out_path = os.path.join(tmp_dir, "converted.txt")
        text = None
        if os.name == "nt":
            if _doc_to_text_windows(file_path, out_path):
                with open(out_path, "rb") as fh:
                    text = _decode_any(fh.read())
        if text is None:
            text = _doc_to_text_cli(file_path)
        if text is None:
            raise DocExtractionError(
                f"无法读取 .doc 文件（内置解析失败：{builtin_error}）。"
                "Windows 可安装 Microsoft Word 或 LibreOffice，"
                "macOS 使用系统 textutil，Linux 需安装 antiword / catdoc / wvText；"
                "也可以先把文件另存为 .docx 再打开。") from builtin_error
        return text.rstrip("\r\n")
    except DocExtractionError:
        raise
    except subprocess.TimeoutExpired as exc:
        raise DocExtractionError("转换 .doc 文件超时") from exc
    except OSError as exc:
        raise DocExtractionError(f"读取 .doc 文件失败: {exc}") from exc
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)



def extract_word_text(file_path) -> str:
    """按扩展名提取 Word 文档文本（.docx 走 zip 解析，.doc 走系统转换器）。"""
    ext = os.path.splitext(str(file_path))[1].lstrip(".").lower()
    if ext in ("docx", "docm", "dotx"):
        return extract_docx_text(file_path)
    if ext == "doc":
        return extract_doc_text(file_path)
    raise DocExtractionError(f"不是 Word 文档: {ext}")


# ---------------------------------------------------------------------------
# 内容 → .docx（用于在编辑器里直接新建/编辑并保存 Word 文档）
# ---------------------------------------------------------------------------
def _esc(text: str) -> str:
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                .replace('"', "&quot;"))


def text_to_docx_bytes(text: str, title: str = "") -> bytes:
    """把纯文本按段落写成一个最小可用的 .docx（不依赖 python-docx）。"""
    paragraphs = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    body = []
    for line in paragraphs:
        # 保留行内制表符：转换成分隔的多个 run 没有意义，直接写 w:t 会丢失，用 <w:tab/>
        segs = []
        for idx, part in enumerate(line.split("\t")):
            if idx:
                segs.append("<w:tab/>")
            if part:
                segs.append(
                    '<w:r><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" '
                    'w:eastAsia="宋体"/></w:rPr><w:t xml:space="preserve">'
                    f"{_esc(part)}</w:t></w:r>")
        body.append(f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr>{"".join(segs)}</w:p>')
    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:body>" + "".join(body)
        + '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
        '<w:pgMar w:top="1440" w:right="1800" w:bottom="1440" w:left="1800" '
        'w:header="851" w:footer="992" w:gutter="0"/></w:sectPr>'
        "</w:body></w:document>"
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" ContentType="application/'
        'vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        '<Override PartName="/docProps/core.xml" '
        'ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
        '<Override PartName="/docProps/app.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
        "</Types>"
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="word/document.xml"/>'
        '<Relationship Id="rId2" '
        'Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" '
        'Target="docProps/core.xml"/>'
        '<Relationship Id="rId3" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" '
        'Target="docProps/app.xml"/>'
        "</Relationships>"
    )
    core = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<cp:coreProperties '
        'xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/">'
        f"<dc:title>{_esc(title)}</dc:title><dc:creator>Yunmo Note</dc:creator>"
        "</cp:coreProperties>"
    )
    app_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
        "<Application>Yunmo Note</Application></Properties>"
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("word/document.xml", document_xml)
        zf.writestr("docProps/core.xml", core)
        zf.writestr("docProps/app.xml", app_xml)
    return buf.getvalue()
