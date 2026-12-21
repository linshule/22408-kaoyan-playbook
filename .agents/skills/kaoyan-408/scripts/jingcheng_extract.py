# -*- coding: utf-8 -*-
"""竟成408真题考点分类做题本 题目提取工具

题本PDF均为文字层（非扫描），可直接用 pypdf 提取。
核心规则（已实测）：题本页号 = PDF页索引(0-based)，无偏移。

用法：
  python jingcheng_extract.py --subject ds --list                 # 列出章节
  python jingcheng_extract.py --subject ds --chapter 5            # 提取第5章全部题目
  python jingcheng_extract.py --subject ds --chapter 5 --year 2013 # 只提取2013年题目
  python jingcheng_extract.py --subject os --chapter 2 --keyword 信号量 # 按关键词过滤
"""
import argparse
import re
import sys

try:
    from pypdf import PdfReader
except ImportError:
    from PyPDF2 import PdfReader

import os
from pathlib import Path

DEFAULT_WS = Path(os.environ.get("KAOYAN_WORKSPACE", os.getcwd()))
BASE = Path(os.environ.get("KAOYAN_408_JC_DIR", DEFAULT_WS / "竟成408 - 真题考点分类做题本" / "题本"))

SUBJECTS = {
    "ds": {
        "name": "数据结构",
        "filename": "竟成408真题考点分类 - 数据结构.pdf",
        "pages": 91,
        "chapters": {
            1: ("绪论", 2), 2: ("线性表", 5), 3: ("栈、队列和数组", 16),
            4: ("树与二叉树", 25), 5: ("图", 41), 6: ("查找", 60), 7: ("排序", 76),
        },
    },
    "co": {
        "name": "计算机组成原理",
        "filename": "竟成408真题考点分类 - 计算机组成原理.pdf",
        "pages": 99,
        "chapters": {
            1: ("计算机系统概述", 2), 2: ("数据的表示和运算", 8), 3: ("存储器层次结构", 21),
            4: ("指令系统", 47), 5: ("中央处理器(CPU)", 60), 6: ("总线和输入输出系统", 82),
        },
    },
    "os": {
        "name": "操作系统",
        "filename": "竟成408真题考点分类 - 操作系统.pdf",
        "pages": 91,
        "chapters": {
            1: ("操作系统概述", 2), 2: ("进程管理", 11), 3: ("内存管理", 44),
            4: ("文件管理", 66), 5: ("输入/输出(I/O)管理", 80),
        },
    },
    "cn": {
        "name": "计算机网络",
        "filename": "竟成408真题考点分类 - 计算机网络.pdf",
        "pages": 64,
        "chapters": {
            1: ("计算机网络概述", 2), 2: ("物理层", 6), 3: ("数据链路层", 13),
            4: ("网络层", 27), 5: ("传输层", 46), 6: ("应用层", 57),
        },
    },
}


def chapter_range(subj, chapter):
    """返回该章覆盖的 PDF 页索引范围 [start, end)（0-based）。"""
    starts = subj["chapters"]
    start = starts[chapter][1]
    end = min((v[1] for k, v in starts.items() if v[1] > start), default=subj["pages"])
    return start, end


def extract_text(subj, chapter, base_dir: Path = BASE):
    pdf_path = base_dir / subj["filename"]
    if not pdf_path.exists():
        raise FileNotFoundError(
            f"未找到题本 PDF: {pdf_path}（请通过 --base-dir 或 KAOYAN_408_JC_DIR 指定本地正版题本目录）"
        )
    reader = PdfReader(str(pdf_path))
    start, end = chapter_range(subj, chapter)
    parts = []
    for i in range(start, end):
        parts.append(f"\n<<< 题本页 {i} >>>\n" + (reader.pages[i].extract_text() or ""))
    return "".join(parts)


def split_questions(text):
    """按题目编号切分：'(1)【年份】' 或 '1.【年份】' 的一问。

    兼容题号内嵌在章节标题行的情况（如 '5.2图的基本存储及基本操作(1)【2013】'），
    因此不再要求题号必须位于行首。
    """
    marker = re.compile(r"(?:\(\d{1,2}\)|\d{1,2}\.)\s*【(20\d{2})】")
    matches = list(marker.finditer(text))
    if not matches:
        return []
    questions = []
    for idx, m in enumerate(matches):
        body_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        body = text[m.end():body_end].strip()
        label = m.group(0).split('【', 1)[0].strip()
        questions.append((label, m.group(1), body))
    return questions


def main():
    ap = argparse.ArgumentParser(description="竟成408题本题目提取")
    ap.add_argument("--subject", choices=list(SUBJECTS), help="科目: ds/co/os/cn")
    ap.add_argument("--chapter", type=int, help="章号(1-7)")
    ap.add_argument("--list", action="store_true", help="列出全部科目章节映射")
    ap.add_argument("--year", help="按【年份】过滤，如 2013")
    ap.add_argument("--keyword", help="按关键词过滤题干")
    ap.add_argument("--base-dir", type=Path, default=BASE, help="本地竟成题本目录路径")
    args = ap.parse_args()

    if args.list:
        for subj_name, subj in SUBJECTS.items():
            print(f"{subj['name']}题本（共{subj['pages']}页，题本页号=PDF页索引0-based）")
            for ch, (name, page) in subj["chapters"].items():
                print(f"  第{ch}章 {name}: 题本页 {page}")
        return

    if not args.subject:
        ap.error("--list 之外必须提供 --subject")

    subj = SUBJECTS[args.subject]
    if not args.chapter or args.chapter not in subj["chapters"]:
        print(f"错误: 章号需为 {sorted(subj['chapters'])}", file=sys.stderr)
        sys.exit(1)

    ch_name, ch_page = subj["chapters"][args.chapter]
    text = extract_text(subj, args.chapter, args.base_dir)
    questions = split_questions(text)
    if not questions:
        print(f"第{args.chapter}章 {ch_name}: 未识别到题目标记，输出原始文本：")
        print(text)
        return

    print(f"=== 竟成408·{subj['name']}·第{args.chapter}章 {ch_name}（题本页 {ch_page} 起，共{len(questions)}题）===")
    n = 0
    for num, year, body in questions:
        if args.year and year != args.year:
            continue
        if args.keyword and args.keyword not in body:
            continue
        n += 1
        print(f"\n[{num}]【{year}】 {body}")
    print(f"\n=== 匹配 {n} 题 ===")


if __name__ == "__main__":
    main()
