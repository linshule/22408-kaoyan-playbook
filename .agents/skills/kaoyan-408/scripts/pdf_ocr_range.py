"""对扫描版 PDF 的指定页码范围进行 OCR 并输出文字（跨平台通用版）。

用法:
  python pdf_ocr_range.py <pdf路径> <起始页> <结束页> [--dpi 200] [--keyword "搜索词"] [--output out.txt]
"""
from __future__ import annotations

import argparse
import os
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


def main() -> None:
    configure_tesseract()
    tmp_dir = Path(tempfile.gettempdir()) / "kaoyan_408_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    parser = argparse.ArgumentParser(description="OCR 扫描版 PDF 指定页码范围")
    parser.add_argument("pdf", help="PDF 文件路径")
    parser.add_argument("start", type=int, help="起始 PDF 页码 (1-based)")
    parser.add_argument("end", type=int, help="结束 PDF 页码 (1-based)")
    parser.add_argument("--dpi", type=int, default=200, help="OCR DPI (默认 200)")
    parser.add_argument("--keyword", help="只输出包含此关键词的页面")
    parser.add_argument("--output", type=Path, default=tmp_dir / "ocr_output.txt", help="输出文本路径")
    args = parser.parse_args()

    if not os.path.exists(args.pdf):
        print(f"错误: {args.pdf} 不存在")
        sys.exit(1)

    print(f"转换 PDF 第 {args.start}-{args.end} 页 (dpi={args.dpi})...")
    imgs = convert_from_path(args.pdf, first_page=args.start, last_page=args.end, dpi=args.dpi)

    results: list[str] = []
    for i, img in enumerate(imgs):
        pn = args.start + i
        img.save(tmp_dir / f"ocr_p{pn}.png")
        text = pytesseract.image_to_string(img, lang="chi_sim+eng")
        header = text.split("\n")[0][:100] if text else "(空)"

        if args.keyword:
            kw = args.keyword.replace(" ", "")
            stripped = text.replace(" ", "").replace("\u3000", "")
            if kw not in stripped:
                print(f"  Page {pn} ({header}): 跳过(不含 '{args.keyword}')")
                continue

        print(f"  Page {pn} ({header}): OCR 完成 ({len(text)} 字符)")
        results.append(f"\n{'=' * 60}\n=== PDF Page {pn} ===\n{'=' * 60}\n{text}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(results), encoding="utf-8")
    print(f"\n[OK] 结果写入: {args.output} (共 {len(results)} 页匹配)")


if __name__ == "__main__":
    main()
