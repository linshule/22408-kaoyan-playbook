"""检查 kaoyan-408 技能运行环境是否就绪（跨平台通用版）。

除 Python 依赖与 Tesseract OCR 外，还会按 KAOYAN_WORKSPACE 环境变量（或当前目录）
自动检测本地可选的 408 正版 PDF 资料及竟成索引。

用法:
  python scripts/check_env.py [--workspace /path/to/your-22408]
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SKILL_DIR = BASE_DIR.parent
REFERENCES_DIR = SKILL_DIR / "references"
INDEX_FILE = REFERENCES_DIR / "jc_answer_index.json"


def resolve_tesseract() -> str | None:
    env_cmd = os.environ.get("TESSERACT_CMD")
    if env_cmd and Path(env_cmd).exists():
        return env_cmd
    found = shutil.which("tesseract")
    if found:
        return found
    for candidate in (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        "/usr/bin/tesseract",
        "/opt/homebrew/bin/tesseract",
    ):
        if Path(candidate).exists():
            return candidate
    return None


def check_pip(pkg: str) -> tuple[bool, str]:
    try:
        __import__(pkg.replace("-", "_"))
        return True, "已安装"
    except Exception:
        return False, "未安装"


def check_tesseract() -> tuple[bool, str]:
    cmd = resolve_tesseract()
    if not cmd:
        return False, "未检测到 Tesseract（仅扫描版 PDF OCR 需要，可安装后加入 PATH 或设 TESSERACT_CMD）"
    r = subprocess.run([cmd, "--list-langs"], capture_output=True, text=True)
    langs = [l for l in ["chi_sim", "eng"] if l in r.stdout]
    return True, f"Tesseract OK ({cmd}, 语言: {langs})"


def check_resources(workspace: Path) -> list[tuple[str, Path]]:
    candidates = [
        ("数据结构·王道PDF", workspace / "数据结构" / "2027数据结构_高清带书签版.pdf"),
        ("计组·王道PDF", workspace / "计算机组成原理" / "2027计算机组成原理_高清带书签版.pdf"),
        ("操作系统·王道PDF", workspace / "操作系统" / "王道2027操作系统-高清带书签.pdf"),
        ("计网·王道PDF", workspace / "计算机网络" / "2027计算机网络_高清带书签版.pdf"),
        ("竟成·题本目录", workspace / "竟成408 - 真题考点分类做题本" / "题本"),
    ]
    return [(name, p) for name, p in candidates if not p.exists()]


def check_index() -> tuple[bool, str]:
    if not INDEX_FILE.exists():
        return False, f"竟成索引不存在: {INDEX_FILE}"
    try:
        idx = json.loads(INDEX_FILE.read_text(encoding="utf-8"))
        subs = idx.get("subjects", {})
        if not subs:
            return False, "竟成索引为空"
        return True, f"竟成索引 OK（{len(subs)} 科，{sum(len(chs) for chs in subs.values())} 章）"
    except Exception as e:
        return False, f"竟成索引解析失败: {e}"


def main() -> int:
    parser = argparse.ArgumentParser(description="检查 kaoyan-408 技能运行环境")
    parser.add_argument(
        "--workspace",
        type=Path,
        default=Path(os.environ.get("KAOYAN_WORKSPACE", os.getcwd())),
        help="本地备考工作区路径（默认读取 KAOYAN_WORKSPACE 或当前目录）",
    )
    args = parser.parse_args()

    all_ok = True
    checks = [
        ("pypdf (题本提取)", check_pip("pypdf")),
        ("PyMuPDF/fitz (PDF渲染与索引)", check_pip("fitz")),
        ("pytesseract (可选OCR)", check_pip("pytesseract")),
        ("pdf2image (可选OCR)", check_pip("pdf2image")),
        ("Pillow", check_pip("PIL")),
    ]
    print(f"=== Python 解释器 ===\n  [OK] {sys.executable} ({sys.version.split()[0]})")

    print("\n=== Python 包 ===")
    for name, (ok, msg) in checks:
        status = "[OK]" if ok else "[WARN]"
        print(f"  {status} {name}: {msg}")
        if not ok and "可选" not in name:
            all_ok = False

    print("\n=== Tesseract OCR（可选）===")
    ok, msg = check_tesseract()
    print(f"  {'[OK]' if ok else '[INFO]'} {msg}")

    print("\n=== 临时目录 ===")
    tmp = Path(tempfile.gettempdir()) / "kaoyan_408_tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    print(f"  [OK] {tmp} 已就绪")

    print(f"\n=== 本地可选 408 资料 ({args.workspace}) ===")
    missing = check_resources(args.workspace)
    if missing:
        print(f"  [INFO] 未检测到 {len(missing)} 项本地商业 PDF（不影响 408 知识卡、勘误核对与在线核题）")
    else:
        print("  [OK] 本地 408 资料齐全")

    print("\n=== 竟成解析索引 ===")
    ok, msg = check_index()
    print(f"  {'[OK]' if ok else '[WARN]'} {msg}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
