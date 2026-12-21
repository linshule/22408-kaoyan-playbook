"""在扫描版 PDF 中定位指定章节的习题和答案页码（跨平台通用版）。

用法:
  python pdf_locate.py <pdf路径> <章节号> [--dpi 200]
示例:
  python pdf_locate.py "./books/408_co.pdf" "5.3"
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

import pytesseract
from pdf2image import convert_from_path


def configure_tesseract() -> None:
    cmd = os.environ.get("TESSERACT_CMD") or shutil.which("tesseract")
    if not cmd:
        for candidate in (
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            "/usr/bin/tesseract",
            "/opt/homebrew/bin/tesseract",
        ):
            if Path(candidate).exists():
                cmd = candidate
                break
    if cmd:
        pytesseract.pytesseract.tesseract_cmd = cmd


TMP = Path(tempfile.gettempdir()) / "kaoyan_408_tmp"


def ocr_page(img) -> str:
    return pytesseract.image_to_string(img, lang="chi_sim+eng")


def find_toc_pages(pdf_path: str, dpi: int = 200) -> dict[str, int] | None:
    """扫描前 15 页找到目录，返回各章节的页码映射。"""
    TMP.mkdir(parents=True, exist_ok=True)
    print(f"正在 OCR 目录页 (dpi={dpi})...")
    for start in [8, 1, 5, 10]:
        try:
            imgs = convert_from_path(pdf_path, first_page=start, last_page=min(start + 5, 15), dpi=dpi)
            for i, img in enumerate(imgs):
                pn = start + i
                img.save(TMP / f"toc_{pn}.png")
                text = ocr_page(img)
                is_toc = ("目录" in text) or (len(text) > 300 and ("第" in text[:300]))
                has_chapter = any(f"第 {ch} 章" in text for ch in ["1", "2", "3", "4", "5"])
                if is_toc and has_chapter:
                    print(f"  目录起始于 PDF 第 {pn} 页 (文字 {len(text)} 字符)")
                    all_text = text
                    for j in range(pn + 1, min(pn + 8, 30)):
                        try:
                            img2 = convert_from_path(pdf_path, first_page=j, last_page=j, dpi=dpi)[0]
                            t2 = ocr_page(img2)
                            if len(t2) < 100:
                                break
                            all_text += "\n" + t2
                        except Exception:
                            break
                    return parse_toc(all_text)
        except Exception as e:
            print(f"  start={start}: {e}")

    if dpi < 300:
        print("  200 DPI 未找到，尝试 300 DPI...")
        return find_toc_pages(pdf_path, dpi=300)
    return None


def parse_toc(toc_text: str) -> dict[str, int]:
    """从目录文字中提取章节页码映射。"""
    mapping: dict[str, int] = {}
    for line in toc_text.split("\n"):
        for ch in ["5.3", "5.4", "5.5", "5.2", "5.1", "4.", "3.", "2.", "6.", "7."]:
            if ch in line and ("习题精选" in line or "答案与解析" in line):
                nums = re.findall(r"\d{2,3}", line)
                if nums:
                    page = int(nums[-1])
                    section = ch.strip(".")
                    label = "ex" if "习题" in line else "ans"
                    mapping[f"{section}_{label}"] = page
                    print(f"  找到: {ch} -> {label} = 书页 {page}")
    return mapping


def main() -> None:
    configure_tesseract()
    parser = argparse.ArgumentParser(description="定位扫描教材 PDF 中的习题和答案页码")
    parser.add_argument("pdf", help="PDF 文件路径")
    parser.add_argument("section", help="章节号，如 5.3")
    parser.add_argument("--dpi", type=int, default=200, help="OCR DPI (默认 200)")
    args = parser.parse_args()

    if not os.path.exists(args.pdf):
        print(f"错误: PDF 文件不存在: {args.pdf}")
        sys.exit(1)

    mapping = find_toc_pages(args.pdf, args.dpi)
    if not mapping:
        print("未找到目录信息，请尝试更高 DPI 或手动查看 PDF")
        sys.exit(1)

    ex_key, ans_key = f"{args.section}_ex", f"{args.section}_ans"
    print(f"\n[习题精选] {args.section}: 书页 {mapping[ex_key]}" if ex_key in mapping else f"\n[WARN] 未找到 {args.section} 习题页码")
    print(f"[答案解析] {args.section}: 书页 {mapping[ans_key]}" if ans_key in mapping else f"[WARN] 未找到 {args.section} 答案页码")


if __name__ == "__main__":
    main()
