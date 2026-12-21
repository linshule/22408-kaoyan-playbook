# -*- coding: utf-8 -*-
"""竟成解析26版 题号→PDF页 索引构建与查询

解决通道B定位瓶颈：预建「章节+题号 → 解析PDF页」索引（OCR一次，之后秒查）。

用法：
  python jc_answer_index.py --subject ds                 # 构建/更新 DS 全部章节
  python jc_answer_index.py --subject os --chapter 2     # 增量构建某章
  python jc_answer_index.py --lookup ds 5 10             # 查询：DS第5章第10题在哪个PDF页
  python jc_answer_index.py --show                       # 显示索引摘要

索引文件：references/jc_answer_index.json（与脚本同目录的 ../references/）
核心页码规则（已实测）：
  - 解析书页号 + 5 = fitz 0-based 页索引（本脚本 lookup 输出的 pdf 即此）
  - ⚠️ 若需用 pdf_ocr_range.py 翻页核对，其参数为 1-based 页号，应传 (pdf + 1)
"""
import argparse
import json
import os
import re
import sys

import shutil
from pathlib import Path
import fitz
import pytesseract
from PIL import Image

_TESS = os.environ.get("TESSERACT_CMD") or shutil.which("tesseract")
if _TESS:
    pytesseract.pytesseract.tesseract_cmd = _TESS

_WS = Path(os.environ.get("KAOYAN_WORKSPACE", os.getcwd()))
RESOLVE = os.environ.get(
    "KAOYAN_408_JC_ANSWER_PDF",
    str(_WS / "竟成408 - 真题考点分类做题本" / "解析" / "26版考点分类答案-20250829公开版本.pdf"),
)
INDEX_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "references", "jc_answer_index.json"
)

# 每科: 章号 -> (章名, 解析书页起点)；章终点 = 下一章起点-1（最后一章终点见 END_BOOK）
CHAPTERS = {
    "ds": {
        1: ("绪论", 2), 2: ("线性表", 4), 3: ("栈队列数组", 13), 4: ("树与二叉树", 20),
        5: ("图", 33), 6: ("查找", 48), 7: ("排序", 59),
    },
    "co": {
        1: ("概述", 71), 2: ("数据表示运算", 74), 3: ("存储系统", 83),
        4: ("指令系统", 98), 5: ("CPU", 107), 6: ("总线IO", 122),
    },
    "os": {
        1: ("概述", 132), 2: ("进程管理", 138), 3: ("内存管理", 160),
        4: ("文件管理", 172), 5: ("IO管理", 181),
    },
    "cn": {
        1: ("概述", 188), 2: ("物理层", 190), 3: ("数据链路层", 195),
        4: ("网络层", 203), 5: ("传输层", 215), 6: ("应用层", 222),
    },
}
END_BOOK = {"ds": 70, "co": 131, "os": 187, "cn": 226}  # 每科最后一章的解析书页终点（=解析PDF最大索引-5）
OFFSET = 5  # 解析书页 -> PDF页索引


def chapter_pdf_range(subj, chapter):
    starts = CHAPTERS[subj]
    book_start = starts[chapter][1]
    if chapter < max(starts):
        book_end = min(v[1] for k, v in starts.items() if v[1] > book_start) - 1
    else:
        book_end = END_BOOK[subj]
    return book_start + OFFSET, book_end + OFFSET  # [pdf_start, pdf_end] 闭区间


def ocr_page(doc, i, dpi=200):
    pix = doc[i].get_pixmap(dpi=dpi)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    return pytesseract.image_to_string(img, lang="chi_sim")


def parse_qnums(text):
    """提取形如 '10.【 参 考 答 案 】' 的题号（OCR中文带空格、错字兼容），去重保留顺序。"""
    nums = []
    for m in re.finditer(
        r"(?:^|\n)\s*(\d{1,2})\s*[\.、．]\s*[【\[(]?\s*参\s*考\s*[答咤荅]\s*[案室]",
        text,
    ):
        n = int(m.group(1))
        if n not in nums:
            nums.append(n)
    return nums


def split_answer(text, qnum):
    """从页文本中提取 第qnum题 的答案段落（从 'N.【参考答案】' 到下一个题号标记）。"""
    markers = list(
        re.finditer(
            r"(?:^|\n)\s*(\d{1,2})\s*[\.、．]\s*[【\[(]?\s*参\s*考\s*[答咤荅]\s*[案室]",
            text,
        )
    )
    for i, m in enumerate(markers):
        if int(m.group(1)) == qnum:
            end = markers[i + 1].start() if i + 1 < len(markers) else len(text)
            seg = text[m.start():end]
            # 压缩OCR空格噪声
            seg = re.sub(r"\s+", "", seg)
            return seg[:900]
    return None


def load_index():
    if os.path.exists(INDEX_FILE):
        with open(INDEX_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"built_at": None, "subjects": {}}


def save_index(idx):
    os.makedirs(os.path.dirname(INDEX_FILE), exist_ok=True)
    with open(INDEX_FILE, "w", encoding="utf-8") as f:
        json.dump(idx, f, ensure_ascii=False, indent=1)


def build(subj, chapter=None, dpi=200):
    import time
    idx = load_index()
    idx.setdefault("subjects", {}).setdefault(subj, {})
    idx["built_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    chapters = list(CHAPTERS[subj]) if chapter is None else [chapter]
    doc = fitz.open(RESOLVE)
    for ch in chapters:
        name, _ = CHAPTERS[subj][ch]
        pdf_start, pdf_end = chapter_pdf_range(subj, ch)
        pages = []
        for i in range(pdf_start, pdf_end + 1):
            t0 = time.time()
            text = ocr_page(doc, i, dpi)
            nums = parse_qnums(text)
            pages.append({"pdf": i, "nums": nums, "text": text})
            print(f"  [{subj}·第{ch}章 {name}] PDF[{i}] 题号: {nums} ({time.time()-t0:.0f}s)")
        idx["subjects"][subj][str(ch)] = {
            "name": name,
            "book_start": CHAPTERS[subj][ch][1],
            "pdf_start": pdf_start,
            "pages": pages,
        }
        save_index(idx)
    doc.close()
    print(f"✅ {subj} 第{chapters}章 索引已保存 -> {INDEX_FILE}")


def lookup(subj, chapter, qnum):
    idx = load_index()
    sub = idx.get("subjects", {}).get(subj, {}).get(str(chapter))
    if not sub:
        print(f"索引缺失：{subj} 第{chapter}章。先运行 --subject {subj} --chapter {chapter}")
        return
    hits = [p for p in sub["pages"] if qnum in p["nums"]]
    if len(hits) == 1:
        p = hits[0]
        print(f"✅ {subj}第{chapter}章 第{qnum}题 -> 解析PDF页 {p['pdf']}（书页{p['pdf']-OFFSET}）")
        seg = split_answer(p.get("text", ""), qnum)
        if seg:
            print(f"📄 答案文本: {seg[:500]}")
    elif hits:
        print(f"⚠️ 多候选（节内题号重置）：{subj}第{chapter}章 第{qnum}题 可能位于以下页（按题本节号+前后题号判断）：")
        for p in hits:
            seg = split_answer(p.get("text", ""), qnum)
            print(f"   PDF[{p['pdf']}]（书页{p['pdf']-OFFSET}）题号序列: {p['nums']}")
            if seg:
                print(f"     答案文本: {seg[:220]}")
    else:
        print(f"未命中。该章题号分布：")
        for p in sub["pages"]:
            if p["nums"]:
                print(f"  PDF[{p['pdf']}]: {p['nums']}")


def show():
    idx = load_index()
    subs = idx.get("subjects", {})
    if not subs:
        print("索引为空")
        return
    print(f"构建时间: {idx.get('built_at') or '未知（旧版索引）'}")
    for subj, chs in subs.items():
        for ch, info in chs.items():
            nq = sum(len(p["nums"]) for p in info["pages"])
            print(f"  {subj} 第{ch}章 {info['name']}: 书页{info['book_start']}起=PDF{info['pdf_start']}起, 识别题号{nq}个")


if __name__ == "__main__":
    import time
    ap = argparse.ArgumentParser(description="竟成解析26版 题号→PDF页 索引")
    ap.add_argument("--subject", choices=list(CHAPTERS))
    ap.add_argument("--chapter", type=int)
    ap.add_argument("--lookup", nargs=3, metavar=("SUBJ", "CH", "QNUM"))
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--pdf", default=RESOLVE, help="本地竟成解析 PDF 路径")
    args = ap.parse_args()

    RESOLVE = args.pdf

    if args.lookup:
        lookup(args.lookup[0], int(args.lookup[1]), int(args.lookup[2]))
    elif args.show:
        show()
    elif args.subject:
        if args.chapter and args.chapter not in CHAPTERS[args.subject]:
            print(f"章号需为 {sorted(CHAPTERS[args.subject])}", file=sys.stderr)
            sys.exit(1)
        build(args.subject, args.chapter)
    else:
        ap.print_help()
