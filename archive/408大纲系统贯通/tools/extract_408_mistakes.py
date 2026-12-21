#!/usr/bin/env python3
"""
408 历年实考错题与日常盲区提取器 (2009–2024 已做真题 + 2025/2026 自动挂载钩子)

数据源：
1. <WORKSPACE>/批改与错题库/*_408_*年统考真题/ (02_错题集 / 01_批改报告 / 03_逐题复盘 / official_solution_text)
2. <WORKSPACE>/批改与错题库/408_日常零散错题与盲区收集库/00_408日常零散错题与盲区收集本.md
3. <WORKSPACE>/408真题及解析（09-25）/408真题2009-2026-A4 竖版试卷-勘误修订版.pdf (高保真原题校验与题图无损裁切)
4. <WORKSPACE>/408大纲系统贯通/L*.md (自动读取各讲真题锚点与 🔥【个人实考踩坑】 映射)

输出：
- <WORKSPACE>/408大纲系统贯通/data/mistakes_408.json
- <WORKSPACE>/408大纲系统贯通/images/mistakes/*.png / *.jpg

后续做好 2025 / 2026 真题并生成 `02_错题集` 后，只需运行：
  py -3.11 tools/extract_408_mistakes.py && py -3.11 tools/build_site.py
即可零手改网页自动将新错题附到对应讲次末尾。
"""

from __future__ import annotations

import datetime
import glob
import json
import os
import re
import shutil
from pathlib import Path
from typing import Any

import fitz  # PyMuPDF

ROOT_DIR = Path(r"<WORKSPACE>/408大纲系统贯通")
ARCHIVE_DIR = Path(r"<WORKSPACE>/批改与错题库")
DAILY_FILE = ARCHIVE_DIR / "408_日常零散错题与盲区收集库" / "00_408日常零散错题与盲区收集本.md"
MASTER_PDF_PATH = Path(r"<WORKSPACE>/408真题及解析（09-25）\408真题2009-2026-A4 竖版试卷-勘误修订版.pdf")
DATA_DIR = ROOT_DIR / "data"
MISTAKE_IMG_DIR = ROOT_DIR / "images" / "mistakes"
MANUAL_OVERRIDES_PATH = DATA_DIR / "mistakes_manual_overrides.json"

# Multi-lecture / explicit primary lecture overrides verified against 🔥【个人实考踩坑】 anchors
PRIMARY_LECTURE_OVERRIDES: dict[tuple[int, int], str] = {
    (2009, 42): "L01-P1",
    (2009, 43): "L11",
    (2012, 41): "L02-P2",
    (2013, 44): "L05",
    (2014, 44): "L06",
    (2016, 45): "L07",
    (2017, 44): "L05",
    (2019, 45): "L05",
    (2020, 42): "L02-P2",
    (2021, 47): "L15",
    (2022, 5): "L02-P2",
    (2023, 47): "L14",
    # 2025 explicit lecture mapping (verified against L01~L15 syllabus & anchors)
    (2025, 4): "L02-P2",
    (2025, 8): "L03-P2",
    (2025, 12): "L04",
    (2025, 20): "L11",
    (2025, 27): "L08",
    (2025, 30): "L08",
    (2025, 32): "L11",
    (2025, 34): "L12",
    (2025, 41): "L01-P1",
    (2025, 43): "L07",
    (2025, 44): "L04",
    (2025, 45): "L10",
    (2025, 47): "L12",
    # 2026 explicit lecture mapping (verified against L01~L15 syllabus)
    (2026, 6): "L02-P3",
    (2026, 8): "L03-P1",
    (2026, 11): "L03-P4",
    (2026, 17): "L05",
    (2026, 19): "L07",
    (2026, 20): "L06",
    (2026, 24): "L08",
    (2026, 35): "L12",
    (2026, 37): "L13",
    (2026, 41): "L03-P1",
    (2026, 42): "L01-P3",
    (2026, 43): "L05",
    (2026, 44): "L06",
    (2026, 45): "L09",
    (2026, 46): "L11",
    (2026, 47): "L14",
}

RELATED_LECTURE_OVERRIDES: dict[tuple[int, int], list[str]] = {
    (2025, 43): ["L08"],
    (2025, 45): ["L09"],
    (2025, 47): ["L13"],
    (2026, 19): ["L08"],
    (2026, 24): ["L09"],
}

SLUG_TO_SUBJECT: dict[str, str] = {
    "L01-P1": "DS", "L01-P2": "DS", "L01-P3": "DS", "L01-P4": "DS",
    "L02-P1": "DS", "L02-P2": "DS", "L02-P3": "DS", "L02-P4": "DS",
    "L03-P1": "DS", "L03-P2": "DS", "L03-P3": "DS", "L03-P4": "DS",
    "L04": "CO", "L05": "CO", "L06": "CO", "L07": "CO",
    "L08": "OS", "L09": "OS", "L10": "OS", "L11": "OS",
    "L12": "CN", "L13": "CN", "L14": "CN", "L15": "CN",
}

# Fallback keyword routing for unanchored future (e.g., 2025/2026) questions
FALLBACK_TOPIC_RULES: list[tuple[str, str]] = [
    ("KMP|next|矩阵|三元组|数组", "L01-P4"),
    ("链表|顺序表|双指针|单链表", "L01-P1"),
    ("队列|双端队列|循环队列", "L01-P2"),
    ("栈|后缀表达式|卡特兰|中缀|括号匹配", "L01-P3"),
    ("线索二叉树|先序|中序|后序|完全二叉树|叶子结点", "L02-P1"),
    ("哈夫曼|最优二叉树|最佳归并|并查集|前缀编码|WPL|森林|树与二叉树", "L02-P2"),
    ("邻接表|邻接矩阵|BFS|DFS|深度优先|广度优先|图的存储", "L02-P3"),
    ("拓扑|关键路径|AOE|最小生成树|Prim|Kruskal|Dijkstra|Floyd|最短路径", "L02-P4"),
    ("AVL|平衡二叉树|二叉排序树|BST|红黑树|折半查找|判定树", "L03-P1"),
    ("B树|B\\+树|散列表|哈希|ASL|装填因子|平方探测|线性探测", "L03-P2"),
    ("快排|快速排序|大根堆|小根堆|堆排|希尔|计数排序|基数排序|Top-K|归并排序", "L03-P3"),
    ("外部排序|败者树|置换-选择", "L03-P4"),
    ("IEEE 754|浮点数|补码|原码|溢出|OF|CF|ZF|SF|乘法|除法|ALU|小端|大端|字长", "L04"),
    ("指令格式|扩展操作码|寻址方式|变址|相对寻址|CISC|RISC|汇编|slli|add|lw|call|ret|栈帧", "L05"),
    ("流水线|数据通路|单总线|控制信号|微操作|控制冒险|数据冒险|CU|控制器|异常|中断隐指令", "L06"),
    ("Cache|TLB|SRAM|DRAM|多体交叉|地址复用|刷新|主存|组相联|直接映射|缺失率|局部性", "L07"),
    ("虚存|页表|虚页号|页框|工作集|CLOCK|LRU|FIFO|缺页|动态分区|Best Fit|段页式", "L08"),
    ("进程|线程|调度|周转时间|状态转换|阻塞态|系统调用|内核态|用户态|原语", "L09"),
    ("PV|信号量|同步|互斥|死锁|哲学家|读者|写者|swap|原子|临界区", "L10"),
    ("文件|目录|inode|FAT|混合索引|磁盘|旋转延迟|寻道|SSTF|C-SCAN|DMA|中断服务|驱动程序|I/O", "L11"),
    ("物理层|链路层|CSMA|MAC|802\\.11|交换机|GBN|滑动窗口|以太网|最小帧长|争用期|CRC|虚电路", "L12"),
    ("网络层|IP|OSPF|RIP|BGP|NAT|DHCP|ARP|路由|子网|CIDR|TTL", "L13"),
    ("TCP|UDP|三次握手|四次挥手|拥塞|ssthresh|cwnd|TIME_WAIT|流量控制|窗口", "L14"),
    ("HTTP|DNS|FTP|SMTP|MIME|POP3|应用层|Web|RTT", "L15"),
]


def load_lecture_mappings() -> tuple[dict[tuple[int, int], list[str]], dict[tuple[int, int], list[str]], dict[str, str]]:
    """Scan all L*.md lecture files for真题 anchors & 🔥【个人实考踩坑】 mappings."""
    q_to_lecs: dict[tuple[int, int], list[str]] = {}
    fire_to_lecs: dict[tuple[int, int], list[str]] = {}
    slug_to_file: dict[str, str] = {}

    for lf in sorted(ROOT_DIR.glob("L*.md")):
        if lf.name.startswith("L00"):
            continue
        slug = lf.name.split("_")[0]
        slug_to_file[slug] = lf.name
        txt = lf.read_text(encoding="utf-8")
        for line in txt.splitlines():
            is_fire = ("🔥" in line or "实考踩坑" in line)
            for m in re.finditer(r"(20\d{2})\s*[·・]\s*Q0*(\d{1,2})\b", line):
                key = (int(m.group(1)), int(m.group(2)))
                lst = q_to_lecs.setdefault(key, [])
                if slug not in lst:
                    lst.append(slug)
                if is_fire:
                    flst = fire_to_lecs.setdefault(key, [])
                    if slug not in flst:
                        flst.append(slug)
    return q_to_lecs, fire_to_lecs, slug_to_file


def resolve_lecture_slug(
    year: int,
    qnum: int,
    title: str,
    body_text: str,
    q_to_lecs: dict[tuple[int, int], list[str]],
    fire_to_lecs: dict[tuple[int, int], list[str]],
) -> tuple[str, list[str]]:
    """Return (primary_slug, related_slugs)."""
    key = (year, qnum)
    fire_list = fire_to_lecs.get(key, [])
    all_list = q_to_lecs.get(key, [])

    if key in PRIMARY_LECTURE_OVERRIDES:
        primary = PRIMARY_LECTURE_OVERRIDES[key]
    elif len(fire_list) == 1:
        primary = fire_list[0]
    elif len(all_list) == 1:
        primary = all_list[0]
    elif fire_list:
        primary = fire_list[0]
    elif all_list:
        primary = all_list[0]
    else:
        # Subject range baseline + regex match
        combined = f"{title}\n{body_text[:400]}"
        primary = ""
        for pat, target_slug in FALLBACK_TOPIC_RULES:
            if re.search(pat, combined, re.I):
                primary = target_slug
                break
        if not primary:
            if 1 <= qnum <= 11 or qnum in (41, 42):
                primary = "L01-P1"
            elif 12 <= qnum <= 22 or qnum in (43, 44):
                primary = "L05"
            elif 23 <= qnum <= 32 or qnum in (45, 46):
                primary = "L09"
            else:
                primary = "L13"

    related = [s for s in fire_list if s != primary]
    for rs in RELATED_LECTURE_OVERRIDES.get(key, []):
        if rs != primary and rs not in related:
            related.append(rs)
    return primary, related


# ---------------------------------------------------------------------------
# Master PDF question indexer & diagram cropper
# ---------------------------------------------------------------------------

class MasterPaperExtractor:
    """Extracts clean question stems & authentic diagram crops from Master 408 PDF."""

    def __init__(self, pdf_path: Path) -> None:
        self.doc = fitz.open(str(pdf_path))
        self.year_pages: dict[int, list[int]] = {}
        self.year_spans: dict[int, tuple[list[tuple], dict[int, int]]] = {}
        for pno in range(len(self.doc)):
            txt = self.doc[pno].get_text("text")
            m = re.search(r"(20(?:09|1\d|2[0-6]))\s*年\s*[·|]\s*408", txt)
            if not m:
                m = re.search(r"^(20(?:09|1\d|2[0-6]))\s*年", txt, re.M)
            if m:
                self.year_pages.setdefault(int(m.group(1)), []).append(pno)

    def _build_year(self, year: int) -> tuple[list[tuple], dict[int, int]]:
        if year in self.year_spans:
            return self.year_spans[year]
        pnos = self.year_pages.get(year, [])
        items: list[tuple] = []  # (pno, y0, y1, kind, data)

        for pno in pnos:
            page = self.doc[pno]
            pdict = page.get_text("dict")
            img_info_by_bbox = {}
            for im in page.get_image_info(xrefs=True):
                bx = tuple(round(v, 1) for v in im["bbox"])
                img_info_by_bbox[bx] = im

            for b in pdict["blocks"]:
                x0, y0, x1, y1 = b["bbox"]
                if y0 < 62 or y1 > 795:
                    continue
                if b["type"] == 0:
                    for line in b["lines"]:
                        lx0, ly0, lx1, ly1 = line["bbox"]
                        if ly0 < 62 or ly1 > 795:
                            continue
                        ltxt = "".join(sp["text"] for sp in line["spans"]).strip()
                        if not ltxt:
                            continue
                        if ("统考真题" in ltxt and "年度第" in ltxt) or ("答案请前往" in ltxt):
                            continue
                        items.append((pno, ly0, ly1, "line", ltxt, line["bbox"]))
                elif b["type"] == 1:
                    w, h = x1 - x0, y1 - y0
                    # Match xref cleanly
                    bx = tuple(round(v, 1) for v in b["bbox"])
                    im = img_info_by_bbox.get(bx)
                    xref = im["xref"] if im else 0
                    items.append((pno, y0, y1, "img", {"w": w, "h": h, "xref": xref}, b["bbox"]))

            # Detect vector diagram clusters (drawings >= 4 rects/lines in vertical proximity)
            draws = [
                dr["rect"]
                for dr in page.get_drawings()
                if 65 < dr["rect"].y0 < 790 and (dr["rect"].width > 8 or dr["rect"].height > 8)
            ]
            # Filter out tiny table underlines or single lines
            if len(draws) >= 6:
                draws.sort(key=lambda r: r.y0)
                clusters: list[list[float]] = []
                for r in draws:
                    if not clusters or r.y0 > clusters[-1][3] + 22:
                        clusters.append([r.x0, r.y0, r.x1, r.y1, 1])
                    else:
                        clusters[-1][0] = min(clusters[-1][0], r.x0)
                        clusters[-1][1] = min(clusters[-1][1], r.y0)
                        clusters[-1][2] = max(clusters[-1][2], r.x1)
                        clusters[-1][3] = max(clusters[-1][3], r.y1)
                        clusters[-1][4] += 1
                for gx0, gy0, gx1, gy1, cnt in clusters:
                    if cnt >= 6 and (gy1 - gy0) >= 35 and (gx1 - gx0) >= 90:
                        items.append((pno, gy0, gy1, "vec", {"w": gx1 - gx0, "h": gy1 - gy0, "cnt": cnt}, (gx0, gy0, gx1, gy1)))

        # Sort reading order
        items.sort(key=lambda x: (x[0], x[1], x[5][0]))

        # Locate question starts cleanly at line resolution
        q_idx: dict[int, int] = {}
        expected_min = 1
        for idx, it in enumerate(items):
            if it[3] != "line":
                continue
            txt = it[4]
            # Match "14." / "41." / "1." at start of line
            m = re.match(r"^(\d{1,2})\s*[\.．]\s*(?:（|\(|$|\S)", txt)
            if not m:
                continue
            qn = int(m.group(1))
            if not (1 <= qn <= 47):
                continue
            # Avoid false triggers like version numbers or step numbers inside code/options
            # Question headers always start near left margin (x0 < 85) and are monotonically increasing
            if it[5][0] > 95:
                continue
            if qn in q_idx:
                continue
            if qn >= expected_min and (qn - expected_min <= 8 or qn >= 40):
                q_idx[qn] = idx
                expected_min = qn + 1

        self.year_spans[year] = (items, q_idx)
        return items, q_idx

    def get_question_pdf_text(self, year: int, qnum: int) -> str:
        items, q_idx = self._build_year(year)
        if qnum not in q_idx:
            return ""
        st = q_idx[qnum]
        nxt = min([v for k, v in q_idx.items() if k > qnum], default=len(items))
        lines = []
        for it in items[st:nxt]:
            if it[3] != "line":
                continue
            t = it[4]
            # Strip trailing section banner like "二、综合应用题..." or "计算机网络..."
            if re.match(r"^[一二三四]、(?:单项选择|综合应用)题", t):
                break
            lines.append(t)
        return self._format_pdf_lines(lines)

    def _format_pdf_lines(self, lines: list[str]) -> str:
        """Convert raw PDF question lines into readable Markdown."""
        out: list[str] = []
        buf = ""
        for raw in lines:
            s = raw.strip()
            if not s:
                continue
            # Option lines or Roman numerals or sub-questions start a new paragraph
            if re.match(r"^(?:[A-D]\s*[\.．、]|(?:I{1,3}|IV|V)\s*[\.．、]|[（(]?[1-5][）)]\s*\S|请回答下列问题)", s):
                if buf:
                    out.append(buf)
                    buf = ""
                split_opts = re.split(r"\s+(?=[B-D]\s*[\.．])", s)
                for sp in split_opts[:-1]:
                    out.append(sp.strip())
                buf = split_opts[-1].strip()
            elif re.match(r"^(?:typedef|struct|int\s+|void\s+|while\s*\(|for\s*\(|if\s*\(|return\s+|else|slli|add|lw|\{|\})", s):
                if buf:
                    out.append(buf)
                    buf = ""
                out.append(f"`{s}`" if len(s) < 90 and not s.startswith("`") else s)
            else:
                if not buf:
                    buf = s
                elif re.search(r"[。？！]$", buf) and len(buf) > 40 and re.match(r"^(?:请|若|问|假|设|已知)", s):
                    out.append(buf)
                    buf = s
                else:
                    sep = "" if (re.search(r"[\u4e00-\u9fff]$", buf) and re.match(r"^[\u4e00-\u9fff（(0-9]", s)) else " "
                    buf += sep + s
        if buf:
            out.append(buf)
        return "\n\n".join(out)

    def extract_question_diagrams(self, year: int, qnum: int, out_dir: Path) -> list[str]:
        """Extract genuine visual figures (topologies, datapaths, trees, tables, code images) cleanly."""
        items, q_idx = self._build_year(year)
        if qnum not in q_idx:
            return []
        st = q_idx[qnum]
        nxt = min([v for k, v in q_idx.items() if k > qnum], default=len(items))

        # Check all non-trivial img blocks inside span
        candidates = []
        for it in items[st:nxt]:
            pno, y0, y1, kind, meta, bbox = it
            if kind == "img":
                w, h = meta["w"], meta["h"]
                # Exclude tiny inline equation sprites (<38pt tall and <140pt wide) or full-page artifacts
                if (h >= 42 and w >= 80) or (h >= 28 and w >= 220):
                    candidates.append((pno, bbox, w, h, meta["xref"], "img"))
            elif kind == "vec":
                w, h = meta["w"], meta["h"]
                # Vector diagram (e.g., 2009 Q44 / 2010 Q46 / 2017 Q46/47 / 2022 Q45)
                # Ensure no big img already covers nearly the same bbox
                candidates.append((pno, bbox, w, h, 0, "vec"))

        # Deduplicate overlapping vec/img bboxes on same page
        filtered: list[tuple] = []
        for c in candidates:
            pno, bx, w, h, xref, kind = c
            if kind == "vec":
                overlapped = any(
                    o[0] == pno and max(o[1][1], bx[1]) < min(o[1][3], bx[3]) and max(o[1][0], bx[0]) < min(o[1][2], bx[2])
                    for o in candidates
                    if o[5] == "img"
                )
                if overlapped:
                    continue
            filtered.append(c)

        rel_paths: list[str] = []
        out_dir.mkdir(parents=True, exist_ok=True)
        for idx, (pno, bx, w, h, xref, kind) in enumerate(filtered, 1):
            fname = f"fig_{year}_q{qnum:02d}_{idx}.png"
            out_path = out_dir / fname
            page = self.doc[pno]
            if kind == "img" and xref > 0:
                try:
                    raw = self.doc.extract_image(xref)
                    ext = raw.get("ext", "png")
                    if ext == "png":
                        out_path.write_bytes(raw["image"])
                    else:
                        # Convert cleanly to PNG via Pixmap clip at 220 DPI
                        clip = fitz.Rect(bx[0] - 4, bx[1] - 4, bx[2] + 4, bx[3] + 4)
                        pix = page.get_pixmap(clip=clip, dpi=220, alpha=False)
                        pix.save(str(out_path))
                except Exception:
                    clip = fitz.Rect(bx[0] - 4, bx[1] - 4, bx[2] + 4, bx[3] + 4)
                    pix = page.get_pixmap(clip=clip, dpi=220, alpha=False)
                    pix.save(str(out_path))
            else:
                clip = fitz.Rect(max(20, bx[0] - 8), max(55, bx[1] - 2), min(575, bx[2] + 8), min(805, bx[3] + 2))
                pix = page.get_pixmap(clip=clip, dpi=220, alpha=False)
                pix.save(str(out_path))
            rel_paths.append(f"assets/mistake_imgs/{fname}")
        return rel_paths


# ---------------------------------------------------------------------------
# Parse 02_错题集 & 03_逐题复盘 per year
# ---------------------------------------------------------------------------

CARD_HDR_PAT = re.compile(
    r"^(## 📌 错题[一二三四五六七八九十]+：.*|"
    r"### ❌ 错题.*|### ✅ 【已平反修正】.*|### ⚠️ 错题.*|"
    r"## 📌 (?:错题 )?ERR-\d{4}-\d+.*|"
    r"## 错题 \d+ / 第 \d+ 题：.*|"
    r"### 📌 (?:增补)?错题 \d+.*|"
    r"### (?:\d+\.\s*)?第\s*\d+\s*题（.*|"
    r"### ⚡\s*高亮存疑题（.*)$"
)
STOP_HDR_PAT = re.compile(r"^##\s+(?:📅|🧭|📈|🔁|🛡️|🧠|📌 专题|📌 计算机网络高频)")

STEM_SUB_KWS = ("原题", "题目", "题面", "设问", "遗漏位置", "题干")
WRONG_SUB_KWS = ("错误作答", "考生作答", "作答痕迹", "作答实录", "扣分点", "错因", "失分", "列式", "算法缺陷", "漏洞", "笔迹", "严重硬伤", "答卷", "思维盲区", "思维还原", "平反与采点", "失分病灶")
SOL_SUB_KWS = ("官方", "标答", "标准解法", "标准解答", "标准规范", "正解", "满分解法", "黄金法宝", "完整闭环代码", "计算公式", "三步走", "标准写法", "推演与做题疏漏", "计算铁律", "状态机推演", "权威题解", "采分基石", "破局解法", "参考答案")
DIAG_SUB_KWS = ("避坑", "口诀", "记忆", "防过拟合", "深挖", "机理", "纠偏", "追问", "策略", "底层", "质询", "特化场景", "专题", "军规", "小结", "定论", "复盘", "全解", "辨析", "归因")

BULLET_SOL_KWS = ("官方", "标答", "保底通法", "满分", "正确计算", "正确划分", "核心底层机理", "核心机理辨析", "其余规范提醒", "彻底澄清反例", "底层机理补齐", "快速核验", "公式记牢")
BULLET_DIAG_KWS = ("记忆口诀", "防翻车口诀", "记忆清单", "考场军规", "考前验算", "避坑提醒", "数据通路答题军规", "反过拟合", "对比记忆", "王道 2027", "变式追问", "追问定论", "亮眼细节")
BULLET_WRONG_KWS = ("草稿", "作答", "病灶", "扣分", "失分", "报错", "硬伤", "设问细节", "原题选项")


def clean_markdown_block(txt: str) -> str:
    """Clean standalone file:/// links and trailing horizontal rules inside extracted fragments."""
    s = txt.strip()
    # Replace local file:/// links to L*.md or 02_*.md with clean readable labels
    def repl_file_link(m: re.Match) -> str:
        label = m.group(1)
        url = m.group(2)
        lm = re.search(r"/(L\d{2}(?:-P\d)?|0[0-3])_[^/]+\.md", url)
        if lm:
            code = lm.group(1)
            slug_map = {"00": "00-master", "01": "01-blindspots", "02": "02-pitfalls", "03": "03-cheatsheet"}
            target = slug_map.get(code, code)
            return f"[{label}]({target}.html)"
        return label

    s = re.sub(r"\[([^\]]+)\]\((<本地路径（未上传）>)]+)\)", repl_file_link, s)
    # Strip dead local markdown same-file anchors like [👉 查看专题八](#...) that don't exist in lecture HTML pages
    s = re.sub(r"\[([^\]]+)\]\(#[^)\s]+\)", r"\1", s)
    # Normalize over-indented blockquote table rows (e.g. ">    | col |" -> "> | col |") so Markdown-it parses tables
    s = re.sub(r"(?m)^((?:\s*>\s*)+)\s{2,}(\|)", r"\1\2", s)
    s = re.sub(r"(?m)^[ \t]{4,}(\|)", r"\1", s)
    # Ensure a blank line immediately before a Markdown table header when preceded by a prose line (tolerating trailing spaces)
    s = re.sub(
        r"(?m)^((?:\s*>\s*)?[^\n|>][^\n]*?)[ \t]*\n((?:\s*>\s*)?\|[^\n]+\|[ \t]*\n(?:\s*>\s*)?\|[\s:|-]+\|)",
        lambda m: m.group(1) + ("\n>\n" if m.group(2).lstrip().startswith(">") else "\n\n") + m.group(2),
        s,
    )
    # Strip trailing spaces on Markdown table lines so markdown-it recognizes tables even inside list/blockquote continuations
    s = re.sub(r"(?m)^(\s*(?:>\s*)*\|[^\n]+\|)[ \t]+$", r"\1", s)
    # Remove trailing divider lines and trailing anchor tags belonging to the next card (<a id="q..."></a>)
    s = re.sub(r"(?:\n---\s*|\n<a id=\"[^\"]+\"></a>\s*)+$", "", s).strip()
    # Also remove any stray <a id="..."></a> sitting above a divider mid-block
    s = re.sub(r"(?m)^<a id=\"q[^\"]+\"></a>\s*$", "", s).strip()
    s = re.sub(r"(\n---\s*)+$", "", s).strip()
    # Remove any 二刷打卡 trailing checkbox bullet inside card text (UI provides interactive checkbox!)
    s = re.sub(r"(?m)^###?\s*\d*\.?\s*防过拟合二刷打卡.*?(?=\n#|\Z)", "", s, flags=re.S).strip()
    s = re.sub(r"(?m)^-\s*\[\s*[xX ]?\s*\]\s*\*\*.*二刷.*\*\*.*$", "", s).strip()
    # Also promote #####/###### deep headings cleanly inside fold panel if needed, keep <= h5
    return s.strip()


def split_02_sections(md_text: str) -> list[dict[str, Any]]:
    lines = md_text.splitlines()
    starts = [
        i for i, l in enumerate(lines)
        if CARD_HDR_PAT.match(l) and not any(k in l for k in ("复盘增补", "考点延伸", "考点增补"))
    ]
    raw_cards: list[dict[str, Any]] = []
    for idx, st in enumerate(starts):
        end = starts[idx + 1] if idx + 1 < len(starts) else len(lines)
        for k in range(st + 1, end):
            if STOP_HDR_PAT.match(lines[k]):
                end = k
                break
        hdr = lines[st].strip()
        qm = re.search(r"(?:第\s*0*(\d{1,2})\s*题|Q0*(\d{1,2}))", hdr)
        qnum = int(qm.group(1) or qm.group(2)) if qm else 0
        raw_cards.append({
            "hdr": hdr,
            "qnum": qnum,
            "lines": lines[st + 1 : end],
        })
    return raw_cards


def parse_02_card_subsections(card_lines: list[str]) -> tuple[str, str, str, str]:
    """Split a card's inner headings into (stem_raw, wrong_raw, sol_raw, diag_raw)."""
    # Find subsection headings (### or ####, occasionally ##? no, cards start at ## or ###, subheadings are ###/####)
    sub_pat = re.compile(r"^(#{3,5})\s+(.*)$")
    subs: list[tuple[int, int, str]] = []
    for i, l in enumerate(card_lines):
        m = sub_pat.match(l)
        if m:
            subs.append((i, len(m.group(1)), m.group(2).strip()))

    # Only split on the top-most subheading level inside the card
    if not subs:
        return _parse_bullet_card_sections(card_lines)

    top_lvl = min(s[1] for s in subs)
    top_subs = [(i, txt) for i, lvl, txt in subs if lvl == top_lvl]

    stems, wrongs, sols, diags = [], [], [], []
    # Also check preamble before first subheading (if any non-empty content like **原题**)
    pre = "\n".join(card_lines[: top_subs[0][0]]).strip()
    if pre and pre != "---":
        wrongs.append(pre)

    for idx, (si, stitle) in enumerate(top_subs):
        nxt = top_subs[idx + 1][0] if idx + 1 < len(top_subs) else len(card_lines)
        chunk = "\n".join(card_lines[si + 1 : nxt]).strip()
        if not chunk:
            continue

        # Handle combined heading like "1. 📖 原题重现 & 考生作答" or "1. 题目重现"
        elif "& 考生作答" in stitle or "原题重现与扣分诊断" in stitle or "原题重现 & 考生作答" in stitle:
            stem_part, ans_part = _split_stem_and_student_ans(chunk)
            if stem_part:
                stems.append(stem_part)
            if ans_part:
                # Separate embedded 官方标准 bullets if any
                m_off = re.search(r"(?m)^(?:[*>-]+\s*)?\*\*官方(?:标准|标答)", ans_part)
                if m_off:
                    wrongs.append(ans_part[: m_off.start()].strip())
                    sols.append(ans_part[m_off.start() :].strip())
                else:
                    wrongs.append(ans_part)
        elif any(k in stitle for k in STEM_SUB_KWS) and not any(k in stitle for k in ("错因", "偏差", "漏洞")):
            stem_part, ans_part = _split_stem_and_student_ans(chunk)
            if stem_part:
                stems.append(stem_part)
            if ans_part:
                wrongs.append(ans_part)
        elif any(k in stitle for k in SOL_SUB_KWS):
            sols.append(f"##### {stitle}\n{chunk}" if len(sols) >= 1 else chunk)
        elif any(k in stitle for k in WRONG_SUB_KWS):
            wrongs.append(f"##### {stitle}\n{chunk}" if len(wrongs) >= 1 else chunk)
        elif any(k in stitle for k in DIAG_SUB_KWS):
            diags.append(f"##### {stitle}\n{chunk}")
        else:
            # Default extra notes to diagnosis
            diags.append(f"##### {stitle}\n{chunk}")

    return (
        clean_markdown_block("\n\n".join(stems)),
        clean_markdown_block("\n\n".join(wrongs)),
        clean_markdown_block("\n\n".join(sols)),
        clean_markdown_block("\n\n".join(diags)),
    )


def _strip_outer_backtick_lines(md: str) -> str:
    """Unwrap backtick-only prose/option lines while preserving fenced code blocks."""
    out: list[str] = []
    in_fence = False
    for line in md.splitlines():
        s = line.strip()
        if s.startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        if not in_fence:
            m = re.match(r"^[ \t]*`([^`\n]{8,})`[ \t]*$", line)
            if m:
                inner = m.group(1)
                # Convert bare LaTeX powers like 2^{15}+1 inside options into KaTeX math
                inner = re.sub(r"([0-9A-Za-z]+\^\{[^}]+\}(?:[+-][0-9A-Za-z]+\^\{[^}]+\}|[+-]\d+)*)", r"$\1$", inner)
                out.append(inner)
                continue
        out.append(line)
    return "\n".join(out)


def _parse_bullet_card_sections(card_lines: list[str]) -> tuple[str, str, str, str]:
    """Parse 2025/2026 bullet-structured cards (- **小节标题**：...) into (stem, wrong, sol, diag)."""
    top_pat = re.compile(r"^-\s+\*\*([^*]+)\*\*(?:（[^）]*）|\([^)]*\))?[：:]\s*(.*)$")
    stems: list[str] = []
    wrongs: list[str] = []
    sols: list[str] = []
    diags: list[str] = []

    blocks: list[tuple[str, list[str]]] = []
    cur_label = ""
    cur_lines: list[str] = []
    in_fence = False

    for line in card_lines:
        s = line.strip()
        if s.startswith("```"):
            in_fence = not in_fence
        if not in_fence:
            m = top_pat.match(line)
            if m:
                if cur_label or cur_lines:
                    blocks.append((cur_label, cur_lines))
                cur_label = m.group(1).strip()
                first_body = m.group(2).strip()
                cur_lines = [line] if first_body else [f"- **{cur_label}**："]
                continue
            # Standalone non-bullet blockquote tips/notes at end (e.g. > 💡 ...)
            if s.startswith("> 💡") or s.startswith("> *("):
                if cur_label or cur_lines:
                    blocks.append((cur_label, cur_lines))
                cur_label = "__TIP__"
                cur_lines = [line]
                continue
        cur_lines.append(line)

    if cur_label or cur_lines:
        blocks.append((cur_label, cur_lines))

    for lbl, blines in blocks:
        txt = "\n".join(blines).strip()
        if not txt or txt == "---":
            continue
        if lbl == "__TIP__":
            diags.append(txt)
            continue
        if not lbl:
            wrongs.append(txt)
            continue

        # Only extract verbatim "原题题干" into blind-solve stem; big-question summaries belong inside folded trace/notes!
        if "原题题干" in lbl and "作答" not in lbl:
            raw_stem = re.sub(r"^-\s+\*\*[^*]+\*\*(?:（[^）]*）|\([^)]*\))?[：:]\s*", "", txt, count=1).strip()
            sp = re.search(r"（你的答案[：:].*?官方标答[：:].*?）\s*$", raw_stem)
            if sp:
                spoiler_str = sp.group(0).strip("（） ")
                raw_stem = raw_stem[: sp.start()].strip()
                wrongs.append(f"- **考场填涂对照**：{spoiler_str}")
                om = re.search(r"官方标答[：:]\s*(.+)$", spoiler_str)
                if om:
                    sols.append(f"- **官方参考答案**：{om.group(1).strip()}")
            raw_stem = _strip_outer_backtick_lines(raw_stem)
            stems.append(raw_stem)
        elif any(k in lbl for k in BULLET_SOL_KWS):
            sols.append(txt)
        elif any(k in lbl for k in BULLET_DIAG_KWS):
            diags.append(txt)
        elif any(k in lbl for k in BULLET_WRONG_KWS):
            wrongs.append(txt)
        else:
            wrongs.append(txt)

    return (
        clean_markdown_block("\n\n".join(stems)),
        clean_markdown_block("\n\n".join(wrongs)),
        clean_markdown_block("\n\n".join(sols)),
        clean_markdown_block("\n\n".join(diags)),
    )


def _split_stem_and_student_ans(chunk: str) -> tuple[str, str]:
    """Remove any embedded student-answer/mistake lines from a stem block so blind solving has zero spoilers."""
    stem_lines: list[str] = []
    ans_lines: list[str] = []
    in_ans = False
    for line in chunk.splitlines():
        ls = line.strip()
        if re.match(
            r"^(?:[-*>]+\s*)?(?:\*\*)?(?:考生作答|考生手写|考生卷面|考生得分|考生|我的作答|我的错误|错误作答|参考答案|官方答案|官方标准|官方标答|官方满分|官方采点|手写答案|正确选项|本题实得|扣分点|实得分数|暴露真相)",
            ls,
        ):
            in_ans = True
        elif re.match(r"^(?:[-*>]+\s*)?(?:\*\*|`)?题干：", ls):
            in_ans = False
        if in_ans:
            ans_lines.append(line)
        else:
            stem_lines.append(line)
    stem_out = "\n".join(stem_lines).strip()
    stem_out = re.sub(r"^-\s*\*\*题干[：:]\*\*\s*", "", stem_out)
    stem_out = re.sub(r"^-\s*题干[：:]\s*", "", stem_out)
    return stem_out.strip(), "\n".join(ans_lines).strip()


def find_03_question_stem_and_sol(p03_paths: list[Path], qnum: int) -> tuple[str, str, str]:
    """Extract (stem, official_solution, anti_overfitting_qa) from 03_逐题复盘*.md."""
    ans_split_pat = r"(?m)^(?:[*>-]+\s*)?\*\*(?:官方标答[^\n*]*|官方标准[^\n*]*|教育部[^\n*]*|参考答案[^\n*]*|官方答案[^\n*]*|官方采点[^\n*]*|官方满分[^\n*]*|标答[^\n*]*|答案[^\n*]*)\*\*.*$"
    stu_split_pat = r"(?m)^(?:[*>-]+\s*)?\*\*(?:手写答案|考生手写|考生卷面|考生作答|考生得分)[^\n*]*\*\*"
    for p in p03_paths:
        lines = p.read_text(encoding="utf-8").splitlines()
        pat = re.compile(rf"^(#{{2,3}})\s+(?:📌\s*|📝\s*)?(?:第\s*0*{qnum}\s*题|【第\s*0*{qnum}\s*题】|Q0*{qnum}\b)")
        for i, l in enumerate(lines):
            m = pat.match(l)
            if not m:
                continue
            lvl = len(m.group(1))
            end = len(lines)
            for k in range(i + 1, len(lines)):
                hm = re.match(r"^(#{1,3})\s+", lines[k])
                if hm and len(hm.group(1)) <= lvl:
                    end = k
                    break
            sec_lines = lines[i + 1 : end]
            stem_out = ""
            sol_out = ""
            qa_out = ""
            sub_pat = re.compile(r"^(#{3,4})\s+(.*)$")
            subs = [(idx, len(sm.group(1)), sm.group(2).strip()) for idx, sl in enumerate(sec_lines) if (sm := sub_pat.match(sl))]
            if subs:
                for sidx, (pos, slvl, stitle) in enumerate(subs):
                    nxt = subs[sidx + 1][0] if sidx + 1 < len(subs) else len(sec_lines)
                    body = "\n".join(sec_lines[pos + 1 : nxt]).strip()
                    if any(k in stitle for k in ("题目重现", "原卷真题题面", "原卷题干", "原题")):
                        sm_split = re.split(ans_split_pat, body, maxsplit=1)
                        raw_stem = sm_split[0].strip()
                        raw_stem = re.split(stu_split_pat, raw_stem, maxsplit=1)[0].strip()
                        raw_stem = re.sub(r"(?m)^\*\s*\*\*题干考点\*\*：.*(?:\n|$)", "", raw_stem).strip()
                        raw_stem = re.sub(r"(?m)^\*\s*\*\*原题完整题干\*\*：\s*", "", raw_stem).strip()
                        raw_stem = re.split(r"(?m)^(?:[*>-]+\s*)?\*\*(?:官方满分|官方采点)", raw_stem, maxsplit=1)[0].strip()
                        if raw_stem:
                            raw_stem = _strip_uniform_blockquote(raw_stem)
                        stem_out = stem_out or raw_stem
                        m_ans = re.search(ans_split_pat, body)
                        if m_ans:
                            ans_tail = body[m_ans.start() :]
                            sol_out = sol_out or clean_markdown_block(ans_tail)
                    elif any(k in stitle for k in ("官方解析", "官方大纲解析", "大纲解析", "官方标答", "官方权威", "权威题解", "采分基石", "破局解法", "采点分析", "标准解法", "标准解答", "规范解答", "标准答案", "正解")):
                        sol_out = sol_out or clean_markdown_block(body)
            else:
                # Parse bullet-structured 03_ section (2025/2026 style)
                bullet_sols: list[str] = []
                bullet_qas: list[str] = []
                cur_b: list[str] = []
                cur_k = ""
                for sl in sec_lines:
                    bm = re.match(r"^-\s+\*\*([^*]+)\*\*[：:]\s*", sl)
                    if bm:
                        if cur_b and cur_k:
                            btxt = "\n".join(cur_b).strip()
                            if any(k in cur_k for k in ("防过拟合自问自答",)):
                                bullet_qas.append(btxt)
                            elif any(k in cur_k for k in ("官方标答", "核心机理", "逐项", "底层机理", "精确核查", "完整核验", "完整 TCP", "题 44 图")):
                                bullet_sols.append(btxt)
                        cur_k = bm.group(1)
                        cur_b = [sl]
                    else:
                        cur_b.append(sl)
                if cur_b and cur_k:
                    btxt = "\n".join(cur_b).strip()
                    if any(k in cur_k for k in ("防过拟合自问自答",)):
                        bullet_qas.append(btxt)
                    elif any(k in cur_k for k in ("官方标答", "核心机理", "逐项", "底层机理", "精确核查", "完整核验", "完整 TCP", "题 44 图")):
                        bullet_sols.append(btxt)
                sol_out = clean_markdown_block("\n\n".join(bullet_sols))
                qa_out = clean_markdown_block("\n\n".join(bullet_qas))
            return clean_markdown_block(stem_out), clean_markdown_block(sol_out), clean_markdown_block(qa_out)
    return "", "", ""


def _strip_uniform_blockquote(md: str) -> str:
    """De-indent uniform > quote lines while keeping nested tables/code clean."""
    lines = md.splitlines()
    non_empty = [l for l in lines if l.strip()]
    if non_empty and all(l.lstrip().startswith(">") for l in non_empty):
        return "\n".join(re.sub(r"^\s*>\s?", "", l) for l in lines).strip()
    return md


def is_stem_complete(stem: str, qnum: int) -> bool:
    """Check whether extracted Markdown stem is self-contained & blind-solve ready."""
    if not stem or len(stem.strip()) < 45:
        return False
    s = stem.strip()
    if any(kw in s for kw in ("【略】", "见原卷", "图略", "题干略", "标答", "采分点", "采点", "实得", "考生作答", "考生手写", "考生卷面", "官方答案", "参考答案")):
        return False
    head = re.sub(r"^[>\-\*\s`]+", "", s)[:40]
    if qnum >= 41:
        if len(s) < 135:
            return False
        if re.match(r"^(?:第\s*)?[\(（]?[2-5][\)）]|\d{2}\s*[\(（]\d+[\)）]|在指令执行阶段", head):
            return False
        has_sub2 = bool(re.search(r"(?:^|\n|\s)(?:[（(]?2[）)]|2\s*\))\s*\S", s))
        has_sub1 = bool(re.search(r"(?:^|\n|\s)(?:[（(]?1[）)]|1\s*\))\s*\S", s))
        if has_sub2 and not has_sub1:
            return False
    if 1 <= qnum <= 40:
        opts = re.findall(r"(?:^|\n|\s)(?:>\s*)?(?:\*\*)?([A-D])\s*[\.．、]\s*(?:\S)", s)
        if not {"A", "B", "C", "D"}.issubset(set(opts)):
            return False
    return True


def make_neutral_title(raw_hdr: str, qnum: int, overview_topic: str) -> str:
    """Extract clean neutral knowledge-point title without spoiling the error diagnosis."""
    if "——" in raw_hdr:
        t = raw_hdr.split("——", 1)[1].strip()
    elif "：" in raw_hdr:
        t = raw_hdr.split("：", 1)[1]
        t = re.sub(r"（[^）]*）$", "", t).strip()
        t = re.sub(r"`?\[[^\]]+\]`?", "", t).strip(" ：·")
    else:
        t = ""
    t_is_generic = not t or len(t) < 4 or bool(re.match(r"^(?:第\s*0*\d+\s*题|错题)", t))
    if not t_is_generic and "草稿标注" in t and overview_topic:
        t = overview_topic
    if "（" in raw_hdr and t_is_generic:
        inside = raw_hdr.split("（", 1)[1].rsplit("）", 1)[0]
        inside = re.sub(r"^(?:计算机网络|计算机组成原理|组成原理|计组|操作系统|数据结构|计网|DS|CO|OS|CN)\s*(?:算法)?\s*(?:[·・]\s*|\s+)", "", inside)
        inside = re.sub(r"[，,]\s*(?:实得|扣|失|复核|已平反|隐患|盲区|待回炉|原猜对|Q\d+).*$", "", inside)
        inside = re.sub(r"\s*[·・]\s*\d+(?:\.\d+)?\s*/\s*\d+(?:\.\d+)?\s*分.*$", "", inside)
        inside = re.sub(r"^[Q第]\d+[题\s\(（\d\)]*[·・,，\s]*", "", inside)
        title = inside.strip(" ·，,。")
        if not title or re.match(r"^\d+(?:\.\d+)?\s*/\s*\d+(?:\.\d+)?\s*分", title):
            title = overview_topic or f"第 {qnum:02d} 题"
    else:
        title = t or overview_topic or f"第 {qnum:02d} 题错题复盘"
    if not title or len(title) < 4 or bool(re.match(r"^(?:第\s*0*\d+\s*题)", title)):
        title = overview_topic or f"第 {qnum:02d} 题"

    # Sanitize explicit mistake spoiler phrasing like "笔误"/"漏算"/"跨图抄错"/"写反"/"失分"/"空白"/"颠倒" in visible blind-solve title
    spoiler_re = [
        (r"跨图抄错", "与控制信号译码"),
        (r"格式失分", "汇编指令表示"),
        (r"判定原因笔误", "临界区代码判定"),
        (r"字段划分笔误", "字段划分与寻址计算"),
        (r"TCP 挥手字段：seq 不因纯 ACK 递增", "TCP 连接管理、流控、挥手序号与 RTT 计时"),
        (r"算法代码缺陷", "拓扑序列唯一性算法"),
        (r"遗漏", "控制信号分析"),
        (r"漏乘请求数", "时间计算与调度"),
        (r"！8分全灭惨剧", ""),
        (r"三地址颠倒", "三地址映射与报文分析"),
        (r"与报文空白", "与报文类型"),
        (r"概念偏差", "开销与时间占比计算"),
        (r"（.*?）", lambda m: "" if any(k in m.group(0) for k in ("扣", "实得", "平反", "警钟", "猜对")) else m.group(0)),
        (r"\s*·\s*🔴.*$", ""),
    ]
    clean_t = title.replace("`", "")
    for pat, rep in spoiler_re:
        clean_t = re.sub(pat, rep, clean_t)
    clean_t = re.sub(r"(.)\1+", r"\1", clean_t) if "会话会话" in clean_t else clean_t
    clean_t = clean_t.replace("会话会话", "会话").replace("控制信号控制信号", "控制信号")
    clean_t = re.sub(r"\s{2,}", " ", clean_t).strip(" ··-&")
    return clean_t or f"第 {qnum:02d} 题"


def _split_md_table_row(line: str) -> list[str]:
    """Split a Markdown table row on | outside $...$ math and `...` code spans."""
    safe = re.sub(r"(\$[^$\n]+\$|`[^`\n]+`)", lambda m: m.group(0).replace("|", "\x00"), line.strip().strip("|"))
    return [c.replace("\x00", "|").strip() for c in safe.split("|")]


def parse_overview_table(md_text: str) -> dict[int, dict[str, str]]:
    """Extract score_str and loss_tag per qnum from the overview markdown table of 02_错题集."""
    info: dict[int, dict[str, str]] = {}
    for line in md_text.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = _split_md_table_row(line)
        if len(cells) < 4:
            continue
        row_txt = " ".join(cells[:3])
        qm = re.search(r"(?:第\s*0*(\d{1,2})\s*题|Q0*(\d{1,2}))", row_txt)
        if not qm:
            continue
        qnum = int(qm.group(1) or qm.group(2))
        topic = ""
        score_str = ""
        loss_tag = ""
        # Detect score pattern "0.0 / 2.0" or "2.0 分 | 0.0 分"
        joined = " | ".join(cells)
        plain_pair = []
        if len(cells) >= 5 and re.fullmatch(r"(?:\*\*)?\d+(?:\.\d+)?(?:\*\*)?", cells[3]) and re.fullmatch(r"(?:\*\*)?\d+(?:\.\d+)?(?:\*\*)?", cells[4]):
            plain_pair = [cells[3].strip("* "), cells[4].strip("* ")]
        score_cols_str = " | ".join(cells[:5])
        sm_pair = re.search(r"(?<![.\d])(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)\s*(?:分|$)", score_cols_str) or re.search(r"(?<![.\d])(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", " | ".join(c for c in cells[:5] if "/" in c and not c.startswith(("[", "**["))))
        sm_two_cols = [re.search(r"^(?:\*\*)?(\d+(?:\.\d+)?)\s*分(?:\*\*)?", c) for c in cells]
        two_nums = [m.group(1) for m in sm_two_cols if m]
        if len(plain_pair) == 2:
            score_str = f"实得 {plain_pair[1]} / {plain_pair[0]} 分"
        elif sm_pair:
            score_str = f"实得 {sm_pair.group(1)} / {sm_pair.group(2)} 分"
        elif len(two_nums) >= 2:
            score_str = f"实得 {two_nums[1]} / {two_nums[0]} 分"
        elif "2.0" in joined and ("蒙对" in joined or "侥幸" in joined):
            score_str = "蒙对回炉 · 0失分隐患"
        # Loss tag usually inside `[...]` or col 5 in 2025/2026 tables
        tm = re.search(r"`\[([^\]]+)\]`", joined)
        if tm:
            loss_tag = tm.group(1)
        elif len(plain_pair) == 2 and len(cells) >= 6:
            loss_tag = re.sub(r"\*\*", "", cells[5])
        elif len(cells) >= 5:
            # pick longest descriptive cell not starting with [x] or 🔴
            for c in reversed(cells):
                if len(c) > 6 and not c.startswith(("[", "🔴", "🟡", "🟢", "⚠️", "- [", "⭐")):
                    loss_tag = re.sub(r"\*\*", "", c)
                    break
        # Topic cell usually col 2 or 3
        for c in cells[2:4]:
            if not re.search(r"\d+(?:\.\d+)?\s*(?:/|分)", c) and not re.fullmatch(r"\d+(?:\.\d+)?", c) and len(c) > 2:
                topic = re.sub(r"^(?:数据结构|计组|计算机组成(?:原理)?|操作系统|计算机网络|计网|DS|CO|OS|CN)\s*[·・]?\s*", "", c.replace("**", ""))
                topic = re.sub(r"^⚡\s*(?:存疑高亮|草稿隐患)[：:]\s*", "", topic)
                break
        info[qnum] = {"score_str": score_str, "loss_tag": loss_tag, "topic": topic}
    return info


def extract_2009_q42(folder: Path, pdf_ext: MasterPaperExtractor) -> dict[str, Any]:
    """2009 Q42 had a -1 pointer typo deducted in 01_批改报告 (14/15) without a separate 02 section."""
    p01 = folder / "01_批改报告_408_2009年统考真题.md"
    txt01 = p01.read_text(encoding="utf-8")
    m = re.search(r"(### 【第 42 题】.*?)(?=\n---|\Z)", txt01, re.S)
    block = m.group(1) if m else ""
    stem_pdf = pdf_ext.get_question_pdf_text(2009, 42)
    sol_match = re.search(r"-\s*\*\*官方标准采分点\*\*：\s*(.*?)(?=-\s*\*\*考生手写作答\*\*)", block, re.S)
    wrong_match = re.search(r"-\s*\*\*考生手写作答\*\*：\s*(.*?)(?=-\s*\*\*采点给分\*\*)", block, re.S)
    return {
        "qnum": 42,
        "hdr": "### 📌 第 42 题：单链表倒数第 k 个结点查找算法（14.0 / 15.0 分）",
        "title": "单链表倒数第 k 个结点双指针查找算法",
        "score_str": "实得 14.0 / 15.0 分",
        "loss_tag": "while(p1!=NULL) 退出后误打印 p1->data 空指针笔误 (-1)",
        "status_kind": "partial",
        "stem_md": stem_pdf,
        "wrong_trace_md": clean_markdown_block(wrong_match.group(1) if wrong_match else block),
        "solution_md": clean_markdown_block(sol_match.group(1) if sol_match else ""),
        "diagnosis_md": "循环结束退出条件是 `p1 == NULL`，此时 `p1` 必定为空指针，输出必须读 **`p2->data`**！考场写完代码务必手代入特例走一遍终止行。",
        "diagrams": [],
        "source_rel": f"{folder.name}/01_批改报告_408_2009年统考真题.md",
    }


def extract_2022_q05(folder: Path, md02: str, p03_list: list[Path], pdf_ext: MasterPaperExtractor) -> dict[str, Any]:
    """2022 Q05 boundary correction card (纠偏 11)."""
    stem03, sol03, _ = find_03_question_stem_and_sol(p03_list, 5)
    if not is_stem_complete(stem03, 5):
        stem03 = pdf_ext.get_question_pdf_text(2022, 5)
    m = re.search(r"1\.\s*\*\*【纠偏 11 · Q05】.*?(?=\n2\.\s*\*\*【)", md02, re.S)
    diag = clean_markdown_block(m.group(0)) if m else ""
    return {
        "qnum": 5,
        "hdr": "### 📌 纠偏 11：哈夫曼编码树 T1 与定长编码树 T2 对比（Q05 · 边界纠偏）",
        "title": "哈夫曼编码树 T1 与定长编码树 T2 深度及 WPL 对比",
        "score_str": "复盘边界纠偏",
        "loss_tag": "n=2^k 且 max<=2*min 系等WPL的充分不必要条件（反例 {1,2,2,3}）",
        "status_kind": "alert",
        "stem_md": stem03,
        "wrong_trace_md": "做对本客观题，但考后复盘曾误以为“$n=2^k$ 且 $\\max \\le 2\\min$”是两者 WPL 相等的**充要条件**。",
        "solution_md": sol03 or "正确答案：依据二叉树编码性质，仅前缀编码性质与字符均在叶子等价；$T_1$ 与 $T_2$ 等带权路径长度的严格反例见下（如 `{1,2,2,3}`）。",
        "diagnosis_md": diag,
        "diagrams": [],
        "source_rel": f"{folder.name}/02_错题集_408_2022年统考真题.md",
    }


def extract_daily_cards(pdf_ext: MasterPaperExtractor) -> list[dict[str, Any]]:
    """Extract cards from 408_日常零散错题与盲区收集本.md."""
    if not DAILY_FILE.exists():
        return []
    txt = DAILY_FILE.read_text(encoding="utf-8")
    # Split each ## 📌 条目 #NNN：...
    pat = re.compile(r"^## 📌 条目 #(\d+)：(.*)$", re.M)
    matches = list(pat.finditer(txt))
    out: list[dict[str, Any]] = []
    for idx, m in enumerate(matches):
        num = m.group(1)
        raw_title = re.sub(r"（\d{4}-\d{2}-\d{2}\s*收录）", "", m.group(2)).strip()
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(txt)
        body = txt[start:end].strip()

        # Find linked lecture slug if mentioned e.g. [`L13`](...)
        lm = re.search(r"\b(L\d{2}(?:-P\d)?)\b", body)
        slug = lm.group(1) if lm else "L13"

        # Copy any referenced local image cleanly into images/mistakes/
        diagrams: list[str] = []
        for im in re.finditer(r"!\[([^\]]*)\]\(([^)]+)\)", body):
            img_rel = im.group(2)
            src_img = DAILY_FILE.parent / img_rel
            if src_img.exists():
                dst_name = f"daily_{num}_{src_img.name}"
                # Keep ASCII safe filename
                dst_name = f"daily_{num}_card{src_img.suffix.lower()}"
                MISTAKE_IMG_DIR.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_img, MISTAKE_IMG_DIR / dst_name)
                diagrams.append(f"assets/mistake_imgs/{dst_name}")

        # Split stem/image summary vs solution/notes
        sec_info = re.search(r"### 2\. .*?\n(.*?)(?=\n### 3\.|\Z)", body, re.S)
        sec_teach = re.search(r"### 3\. .*?\n(.*)", body, re.S)
        out.append({
            "id": f"408-DAILY-{num}",
            "year": 2026,
            "qnum": 0,
            "sort_key": (9999, int(num)),
            "lecture_slug": slug,
            "related_slugs": [],
            "subject": SLUG_TO_SUBJECT.get(slug, "CN"),
            "qtype": "daily",
            "status_kind": "alert",
            "badge_label": f"日常#{num}",
            "title": raw_title,
            "score_str": "日常盲区图卡",
            "loss_tag": "王道图卡 · 待抽空对照学",
            "stem_md": f"（日常零散盲区收录）请先闭卷默写：**{raw_title}** 的封装位置、交互三阶段与 5 种分组 Type 值及作用，再点击展开核对图卡与精讲。",
            "diagrams": diagrams,
            "wrong_trace_md": clean_markdown_block(sec_info.group(1) if sec_info else ""),
            "solution_md": clean_markdown_block(sec_teach.group(1) if sec_teach else body),
            "diagnosis_md": "",
            "source_rel": "408_日常零散错题与盲区收集库/00_408日常零散错题与盲区收集本.md",
        })
    return out


def extract_all() -> dict[str, Any]:
    q_to_lecs, fire_to_lecs, _ = load_lecture_mappings()
    pdf_ext = MasterPaperExtractor(MASTER_PDF_PATH)

    # Load optional manual overrides if present
    overrides: dict[str, dict[str, Any]] = {}
    if MANUAL_OVERRIDES_PATH.exists():
        overrides = json.loads(MANUAL_OVERRIDES_PATH.read_text(encoding="utf-8"))

    # Clean & regenerate mistake diagram dir cleanly
    MISTAKE_IMG_DIR.mkdir(parents=True, exist_ok=True)
    for old in MISTAKE_IMG_DIR.glob("*"):
        if old.is_file():
            old.unlink()

    folders = sorted(ARCHIVE_DIR.glob("*_408_*年统考真题"))
    all_cards: list[dict[str, Any]] = []
    years_done: list[int] = []
    stats = {"from_02_stem": 0, "from_03_stem": 0, "from_pdf_stem": 0, "diagrams": 0}

    for folder in folders:
        ym = re.search(r"408_(\d{4})年", folder.name)
        if not ym:
            continue
        year = int(ym.group(1))
        f02_list = sorted(folder.glob("02_*.md"))
        if not f02_list:
            continue
        f02 = f02_list[0]
        p03_list = sorted(folder.glob("03_*.md"))
        years_done.append(year)

        md02 = f02.read_text(encoding="utf-8")
        ov_tbl = parse_overview_table(md02)
        parsed_cards = split_02_sections(md02)

        # Normalize extracted cards
        for pc in parsed_cards:
            qnum = pc["qnum"]
            hdr = pc["hdr"]
            stem02, wrong02, sol02, diag02 = parse_02_card_subsections(pc["lines"])

            # Fetch 03_ stem, official sol & anti-overfitting QA for verification / fallback
            stem03, sol03, qa03 = find_03_question_stem_and_sol(p03_list, qnum)
            stem_pdf = pdf_ext.get_question_pdf_text(year, qnum)

            # Choose best spoiler-free complete stem
            if is_stem_complete(stem02, qnum):
                final_stem = stem02
                stats["from_02_stem"] += 1
            elif is_stem_complete(stem03, qnum):
                final_stem = stem03
                stats["from_03_stem"] += 1
            elif is_stem_complete(stem_pdf, qnum):
                final_stem = stem_pdf
                stats["from_pdf_stem"] += 1
            else:
                candidates = [c for c in (stem_pdf, stem03, stem02) if c]
                final_stem = max(candidates, key=len) if candidates else f"第 {qnum} 题（原卷第 {qnum} 题）"
                stats["from_pdf_stem"] += 1

            # Year-specific PDF inline-math sprite / flattened-table cleanups (2014..2026)
            if year == 2014 and qnum == 42 and "3)" not in final_stem and "3）" not in final_stem:
                m3 = re.search(r"(3[）)].*)$", stem_pdf, re.S)
                if m3:
                    final_stem = final_stem.rstrip() + "\n" + m3.group(1).strip()

            if year == 2025 and qnum == 41:
                final_stem = final_stem.replace("A[j]（ ）", "A[j]（$0 \\le i \\le j \\le n-1$）")
            elif year == 2025 and qnum == 43:
                final_stem = re.sub(
                    r"`int x, d\[2048\], i;`\s*\n+\.\.\.\s*\n+`for \(i = 0; i < 2048; i\+\+\)`\s*\n+d\[i\] = d\[i\] / x; \.\.\.",
                    "```c\nint x, d[2048], i;\n...\nfor (i = 0; i < 2048; i++)\n    d[i] = d[i] / x;\n...\n```",
                    final_stem,
                )
            elif year == 2025 and qnum == 44:
                final_stem = re.sub(
                    r"\.\.\. // x 在 R2 中.*?// R1 <- \(\{R0, R1\} / R2\) \.\.\.",
                    "\n\n```text\n...\n// x 在 R2 中，i 在 R4 中\n// 数组 d 的首地址在 R3 中\nmov  R1, (R3 + R4 * 4)    // R1 <- d[i]\nscov R1                   // {R0, R1} <- SEXT(R1)\nidiv R1, R3               // R1 <- ({R0, R1} / R2)\n...\n```",
                    final_stem,
                    flags=re.S,
                )
            elif year == 2026 and qnum == 41:
                final_stem = re.sub(
                    r"`typedef struct BSTNode.*?`typedef BinTNode \* BTree;[^\n]*`",
                    "```cpp\ntypedef struct BSTNode              // 二叉搜索树结点\n{\n    int data;                       // 保存结点的关键字值\n    struct BSTNode *left, *right;   // 指向左孩子、右孩子的指针\n} BinTNode;\ntypedef BinTNode *BTree;            // 二叉搜索树\n```",
                    final_stem,
                    flags=re.S,
                )
                final_stem = final_stem.replace("非空二叉搜索树 （root 为指向  的根结点的指针）和整数 ", "非空二叉搜索树 $T$（`root` 为指向 $T$ 的根结点的指针）和整数 $k$")
                final_stem = final_stem.replace("查找  中其关键字值与  之差", "查找 $T$ 中其关键字值与 $k$ 之差")
            elif year == 2026 and qnum == 42:
                final_stem = (
                    "42. 一个栈的入栈序列是 $1, 2, \\dots, n$（$n \\ge 3$）。请回答下列问题。\n\n"
                    "（1）当 $n = 9$ 时，是否能得到出栈序列 $2, 3, 1, 6, 4, 7, 5, 9, 8$？是否能得到出栈序列 $2, 3, 1, 5, 6, 7, 4, 9, 8$？（2 分）\n\n"
                    "（2）对于由 $1, 2, \\dots, n$ 组成的任意序列 $P_1, P_2, \\dots, P_n$ 中的元素 $P_i, P_j, P_k$（$i < j < k$），当 $P_i, P_j, P_k$ 的大小满足什么关系时，序列 $P_1, P_2, \\dots, P_n$ 不是可以得到的出栈序列？（2 分）\n\n"
                    "（3）当 $n = 4$ 时，可以得到的以 2 开头的出栈序列的个数是多少？（2 分）\n\n"
                    "（4）若当 $n = k - 1$ 时可以得到的出栈序列个数为 $M$，则当 $n = k$ 时可以得到的以 1 开头的出栈序列的个数是多少？可以得到的以 2 开头的出栈序列的个数是多少？可以得到的所有出栈序列的个数是多少？（4 分）"
                )
            elif year == 2026 and qnum == 43:
                final_stem = final_stem.replace("（4）若变量 、 均为 16 位带符号整数，在存储器中依次从低地址向高地址连续存放， 的地址在 R15 中", "（4）若变量 $x$、$y$ 均为 16 位带符号整数，在存储器中依次从低地址向高地址连续存放，$x$ 的地址在 R15 中")
                final_stem = re.sub(r"\s*题 43 表\s+I1:.*$", "（见下方题 43 表原图，其中 ② 为 8 位空）", final_stem)
            elif year == 2026 and qnum == 44:
                final_stem = final_stem.replace("IR 为 IR 中低 12 位", "$\\text{IR}_{11\\sim 0}$ 为 IR 中低 12 位")
            elif year == 2026 and qnum == 45:
                final_stem = re.sub(r"\s*题 45 表进程到达时刻.*?(?=\n\n请回答)", "", final_stem, flags=re.S)
            elif year == 2026 and qnum == 46:
                final_stem = re.sub(r"\s*题 46 表文件名.*?(?=\n\n请回答)", "", final_stem, flags=re.S)
            elif year == 2026 and qnum == 47:
                final_stem = (
                    "47. 人工智能（AI）是引领未来的战略性技术，其发展高度依赖强大的算力供给，通过网络互联分散的算力中心，可以充分聚合算力资源，满足人工智能对大规模算力的需求，支撑人工智能国家发展战略。"
                    "某算力调度交易平台聚合各地的算力中心的算力，向用户提供算力服务的示意场景如题 47 图所示。"
                    "算力用户 C 向平台申请算力服务，平台通过优化调度各算力中心算力，向 C 授权使用算力中心 $i$ 的算力，$S_i$ 为算力中心 $i$ 的负载均衡服务器，用于接收算力用户的计算任务描述数据文件，并向算力中心 $i$ 内部分派计算任务。\n\n"
                    "为确保可靠传输，假设 C 建立一条 TCP 连接向服务器 $S_i$ 上传一个总长度为 2000 B 的计算任务描述数据文件，拥塞窗口初始阈值为 8 MSS，MSS = 500 B，$S_i$ 对收到的每个 TCP 段进行确认，且确认段不封装数据，接收窗口 `rwnd` 始终为 1000 B，RTT = 5 ms。C 建立连接时选择的初始序号为 1000，$S_i$ 选择的初始序号为 2000，SYN、ACK、FIN 为标志位，`seq` 为序号，`ack_seq` 为确认序号。在整个文件传输过程中未出现任何重传或报文段丢失。\n\n"
                    "请回答下列问题。\n\n"
                    "（1）C 与 $S_i$ 建立 TCP 连接过程需要几次握手？C 收到的 SYN = 1、ACK = 1 的 TCP 段的确认序号（`ack_seq`）是多少？（2 分）\n\n"
                    "（2）当 C 接收到 $S_i$ 发送的“ACK = 1，`seq` = 2001，`ack_seq` = 2001，`rwnd` = 1000”确认段后，C 的拥塞窗口增加到多少？C 的发送窗口设置为多少？（2 分）\n\n"
                    "（3）C 与 $S_i$ 释放 TCP 连接过程需要几次挥手？C 收到的最后一个 TCP 报文段的序号（`seq`）、确认序号（`ack_seq`）、FIN 的值分别是多少？（4 分）\n\n"
                    "（4）若忽略报文段传输时延，且时间从 C 请求建立 TCP 连接时刻算起，则 C 确认 $S_i$ 已成功接收到文件的时间是多少？（1 分）"
                )

            # Format 2009 Q44 flattened PDF mini-table (C1~C4) into a crisp Markdown table
            if year == 2009 and qnum == 44:
                c1_c4_tbl = (
                    "\n\n| 时钟 | 功能 | 有效控制信号 |\n"
                    "| :---: | :--- | :--- |\n"
                    "| **C1** | $\\text{MAR} \\leftarrow (\\text{PC})$ | `PCout`, `MARin` |\n"
                    "| &nbsp; | $\\text{MDR} \\leftarrow \\text{M}(\\text{MAR})$ | `MemR`, `MDRinE` |\n"
                    "| **C2** | $\\text{PC} \\leftarrow (\\text{PC})+1$ | （PC+1） |\n"
                    "| **C3** | $\\text{IR} \\leftarrow (\\text{MDR})$ | `MDRout`, `IRin` |\n"
                    "| **C4** | 指令译码 | 无 |\n\n请按表中描述方式"
                )
                final_stem = re.sub(
                    r"时钟功能有效控制信号\s*C1.*?请按表中描述方式",
                    lambda _m: c1_c4_tbl,
                    final_stem,
                    flags=re.S,
                )

            # Extract diagrams from Master PDF for this question when needed or visual diagram exists
            diagrams = pdf_ext.extract_question_diagrams(year, qnum, MISTAKE_IMG_DIR)
            stats["diagrams"] += len(diagrams)

            # Ensure official solution is non-empty! Check clean 01_报告 BEFORE raw OCR official_solution_text.txt
            final_sol = sol02 or sol03
            if not final_sol:
                for p01 in sorted(folder.glob("01_*.md")):
                    t01 = p01.read_text(encoding="utf-8")
                    pm01 = re.search(rf"###[^#\n]*(?:第\s*0*{qnum}\s*题|Q0*{qnum}\b)[^\n]*\n(.*?)(?=\n### |\n---|\Z)", t01, re.S)
                    if pm01:
                        final_sol = clean_markdown_block(pm01.group(1))
                        break
                    # Check objective or subjective table row in 01_ (2009 / 2025 / 2026)
                    rm01 = re.search(rf"(?m)^\|\s*\*\*0*{qnum}\*\*\s*\|.*$", t01)
                    if rm01:
                        cells01 = _split_md_table_row(rm01.group(0))
                        if qnum <= 40 and len(cells01) >= 7:
                            final_sol = clean_markdown_block(f"**官方标准答案**：{cells01[4]} ｜ {cells01[-1]}" if cells01[4] in ("A", "B", "C", "D") else f"**官方标准答案**：{cells01[2]} ｜ {cells01[-1]}")
                            break
                        elif qnum >= 41 and len(cells01) >= 6:
                            final_sol = clean_markdown_block(f"- **严判评分细则与官方要点（`01_批改报告`）**：{cells01[-1].replace('<br>', chr(10) + '  ')}")
                            break
            elif sol03 and sol02 and year >= 2025 and len(sol02) < 90:
                # Enrich brief "官方参考答案：D" in MCQ with 03_'s mechanistic check
                final_sol = clean_markdown_block(sol02 + "\n\n" + sol03)

            if qa03 and year >= 2025 and "防过拟合" not in diag02:
                diag02 = (diag02 + "\n\n" + qa03).strip() if diag02 else qa03
            if not final_sol and diag02:
                final_sol = diag02
                diag02 = ""
            if not final_sol and (folder / "official_solution_text.txt").exists():
                sol_txt = (folder / "official_solution_text.txt").read_text(encoding="utf-8")
                sm_txt = re.search(rf"(?:^|\n)\s*{qnum}\.\s*(?:解答|解析|【答案】)?[：:]?\s*(.*?)(?=\n\s*\d{{2}}\.\s*(?:解答|解析|【答案】)|\Z)", sol_txt, re.S)
                if sm_txt:
                    final_sol = clean_markdown_block(sm_txt.group(1))

            # Format metadata & status
            ov = ov_tbl.get(qnum, {})
            score_str = ov.get("score_str", "")
            if not score_str:
                sm_hdr = re.search(r"实得\s*(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)\s*分", hdr)
                if sm_hdr:
                    score_str = f"实得 {sm_hdr.group(1)} / {sm_hdr.group(2)} 分"
                elif "扣" in hdr:
                    km = re.search(r"(?:扣|失)\s*(\d+(?:\.\d+)?)\s*分", hdr)
                    score_str = f"扣 {km.group(1)} 分" if km else ""
                elif "平反" in hdr:
                    score_str = "平反满分 · 规范复盘"
                elif "警钟" in hdr:
                    score_str = "满分 · 规范警钟"
                elif "蒙对" in hdr or "防过拟合" in hdr:
                    score_str = "蒙对回炉 · 机理隐患"
                elif 1 <= qnum <= 40:
                    score_str = "实得 0.0 / 2.0 分"

            status_kind = "wrong"
            if any(k in (hdr + score_str) for k in ("平反", "警钟", "蒙对", "防过拟合", "纠偏", "存疑", "隐患", "高亮")):
                status_kind = "alert"
                if "实得 2" in score_str and "隐患" not in score_str and "存疑" not in score_str:
                    tag_lbl = "草稿存疑" if "存疑" in hdr else "草稿隐患"
                    score_str = f"{tag_lbl} · {score_str}"
            elif qnum >= 41 and score_str:
                sm = re.search(r"实得\s*(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", score_str)
                if sm:
                    got, full = float(sm.group(1)), float(sm.group(2))
                    status_kind = "alert" if got >= full else ("wrong" if got == 0 else "partial")
                elif "扣" in score_str:
                    status_kind = "partial"
            elif 1 <= qnum <= 40 and status_kind == "wrong":
                status_kind = "wrong"

            title = make_neutral_title(hdr, qnum, ov.get("topic", ""))
            loss_tag = ov.get("loss_tag", "")
            slug, related = resolve_lecture_slug(year, qnum, title, final_stem, q_to_lecs, fire_to_lecs)

            cid = f"408-{year}-Q{qnum:02d}"
            card = {
                "id": cid,
                "year": year,
                "qnum": qnum,
                "sort_key": (year, qnum),
                "lecture_slug": slug,
                "related_slugs": related,
                "subject": SLUG_TO_SUBJECT.get(slug, "DS"),
                "qtype": "choice" if 1 <= qnum <= 40 else "big",
                "status_kind": status_kind,
                "badge_label": f"{year}·Q{qnum:02d}",
                "title": title,
                "score_str": score_str,
                "loss_tag": loss_tag,
                "stem_md": final_stem,
                "diagrams": diagrams,
                "wrong_trace_md": wrong02,
                "solution_md": final_sol,
                "diagnosis_md": diag02,
                "source_rel": f"{folder.name}/{f02.name}",
            }
            all_cards.append(card)

        if year == 2024:
            # Attach 12.02 review distillations for Q06 and Q47 (OSPF deep-dive) from the end section
            m_q06_1202 = re.search(r"-\s*\*\*Q06 KMP[^*]*\*\*：\s*(.*?)(?=\n-\s*\*\*Q|\n###|\Z)", md02, re.S)
            if m_q06_1202:
                for c in all_cards:
                    if c["id"] == "408-2024-Q06":
                        extra = "##### 5. 💡 12.02 客观复盘核销定论（Q06 KMP 补充）\n" + clean_markdown_block(m_q06_1202.group(1))
                        c["diagnosis_md"] = (c["diagnosis_md"] + "\n\n" + extra).strip() if c["diagnosis_md"] else extra
                        break
            m_ospf_1202 = re.search(r"-\s*\*\*Q47 延伸 · OSPF 核心速查[^*]*\*\*：\s*(.*?)(?=\n---|\n##|\Z)", md02, re.S)
            if m_ospf_1202:
                for c in all_cards:
                    if c["id"] == "408-2024-Q47":
                        extra = "##### 5. 💡 Q47 延伸 · OSPF 核心速查（12.02 专题补全）\n" + clean_markdown_block(m_ospf_1202.group(1))
                        c["diagnosis_md"] = (c["diagnosis_md"] + "\n\n" + extra).strip() if c["diagnosis_md"] else extra
                        break

        elif year == 2025:
            # Attach Section 四 (12.04 deep-dive Q* 延伸 notes) cleanly into corresponding 2025 cards
            ext_sec = re.search(r"## 🧭 四、2026-12-04 深度复盘全量追问沉淀.*$", md02, re.S)
            if ext_sec:
                for hm in re.finditer(r"^(####\s+\d+\.\s+Q([^\n]+)\n.*?)(?=\n####\s+|\n###\s+|\Z)", ext_sec.group(0), re.M | re.S):
                    blk = hm.group(1).strip()
                    hdr_line = hm.group(2)
                    qnums_in_hdr = [int(x) for x in re.findall(r"Q?0*(\d{1,2})\b", "Q" + hdr_line.split("：", 1)[0])]
                    for qx in qnums_in_hdr:
                        tid = f"408-2025-Q{qx:02d}"
                        for c in all_cards:
                            if c["id"] == tid:
                                clean_ext = re.sub(r"^####\s+\d+\.\s+", "##### 💡 12.04 深度追问延伸 · ", blk)
                                c["diagnosis_md"] = (c["diagnosis_md"] + "\n\n" + clean_markdown_block(clean_ext)).strip() if c["diagnosis_md"] else clean_markdown_block(clean_ext)
                                break

        # Year-specific additions where 01_/复盘 recorded an error/纠偏 not given a ### 错题 section
        if year == 2009:
            c09 = extract_2009_q42(folder, pdf_ext)
            slug, related = resolve_lecture_slug(2009, 42, c09["title"], c09["stem_md"], q_to_lecs, fire_to_lecs)
            all_cards.append({
                "id": "408-2009-Q42",
                "year": 2009,
                "qnum": 42,
                "sort_key": (2009, 42),
                "lecture_slug": slug,
                "related_slugs": related,
                "subject": SLUG_TO_SUBJECT.get(slug, "DS"),
                "qtype": "big",
                "badge_label": "2009·Q42",
                **c09,
            })
        elif year == 2022:
            c22 = extract_2022_q05(folder, md02, p03_list, pdf_ext)
            slug, related = resolve_lecture_slug(2022, 5, c22["title"], c22["stem_md"], q_to_lecs, fire_to_lecs)
            all_cards.append({
                "id": "408-2022-Q05",
                "year": 2022,
                "qnum": 5,
                "sort_key": (2022, 5),
                "lecture_slug": slug,
                "related_slugs": related,
                "subject": SLUG_TO_SUBJECT.get(slug, "DS"),
                "qtype": "choice",
                "badge_label": "2022·Q05",
                **c22,
            })

    # Add daily blindspot cards
    all_cards.extend(extract_daily_cards(pdf_ext))

    # Apply manual overrides if any
    for card in all_cards:
        if card["id"] in overrides:
            card.update(overrides[card["id"]])

    # Sort nicely by lecture, then year desc, then qnum asc (most recent traps near top or chronological? Let's keep chronological/year asc or newest first? Chronological matches 09->24, wait descending or ascending? Ascending 2009->2024 puts older classic foundation traps first and 2025/2026 cleanly appended at end!)
    all_cards.sort(key=lambda c: (c["lecture_slug"], c["sort_key"]))

    # Drop internal sort_key before dump
    for c in all_cards:
        c.pop("sort_key", None)

    pending_years = [y for y in (2025, 2026) if y not in years_done]
    payload = {
        "meta": {
            "years_completed": sorted(years_done),
            "pending_years": pending_years,
            "total_cards": len(all_cards),
            "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "extraction_stats": stats,
        },
        "cards": all_cards,
    }
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    out_json = DATA_DIR / "mistakes_408.json"
    out_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Extracted {len(all_cards)} mistake cards across years {sorted(years_done)} -> {out_json}")
    print(f"  Stats: {stats} | Pending years: {pending_years}")
    return payload


if __name__ == "__main__":
    extract_all()
