#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
开源备考仓库发布前自动化自检工具 (Privacy, Copyright & Broken-Link Audit)
用法：
  python sanitize_check.py <repo_root> [--extra-pattern "你的姓名|你的学校"]
"""

from __future__ import annotations

import argparse
import os
import pathlib
import re
import sys
import urllib.parse

TEXT_EXTS = {".md", ".html", ".json", ".py", ".ps1", ".ts", ".tsx", ".js", ".css", ".txt", ".yaml", ".yml"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", "katex"}

DEFAULT_PATTERNS = {
    "windows_user_path": re.compile(r"C:[\\/]Users[\\/](?!xxx\b|张三|<)[^\\/\s\"'`<>]+", re.I),
    "file_uri": re.compile(r"file:///[^\s\"'<>)\]`]+", re.I),
    "cn_phone": re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"),
    "secret_token": re.compile(r"sk-[a-zA-Z0-9]{16,}|ghp_[a-zA-Z0-9]{20,}|SESSDATA|BDUSS", re.I),
}

DISALLOWED_EXTS = {".pdf", ".docx", ".pptx", ".xmind", ".zip", ".rar", ".7z", ".mp4"}


def strip_code_and_math(md_text: str) -> str:
    """Remove fenced code blocks, inline code, and LaTeX math spans before link checking."""
    t = re.sub(r"```[\s\S]*?```", "", md_text)
    t = re.sub(r"`[^`\n]+`", "", t)
    t = re.sub(r"\$\$[\s\S]*?\$\$", "", t)
    t = re.sub(r"(?<!\\)\$[^$\n]+?(?<!\\)\$", "", t)
    return t


def audit_repo(repo_root: pathlib.Path, extra_pattern: str | None = None, max_file_mb: float = 5.0) -> int:
    issues: list[str] = []
    patterns = dict(DEFAULT_PATTERNS)
    if extra_pattern:
        patterns["custom_sensitive"] = re.compile(extra_pattern, re.I)

    self_path = pathlib.Path(__file__).resolve()
    total_files = 0
    total_bytes = 0
    broken_links = 0

    for dp, dn, fn in os.walk(repo_root):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            fp = pathlib.Path(dp) / f
            rel = fp.relative_to(repo_root).as_posix()
            sz = fp.stat().st_size
            total_files += 1
            total_bytes += sz

            ext = fp.suffix.lower()
            if ext in DISALLOWED_EXTS:
                issues.append(f"[DISALLOWED_EXT] {rel} ({sz/1024/1024:.2f} MB)")
            if sz > max_file_mb * 1024 * 1024:
                issues.append(f"[LARGE_FILE] {rel} ({sz/1024/1024:.2f} MB > {max_file_mb} MB)")

            if ext not in TEXT_EXTS or f.endswith((".min.js", ".min.css")) or f == "package-lock.json":
                continue

            txt = fp.read_text(encoding="utf-8", errors="ignore")

            # Skip self-scanning regex definition file for built-in pattern literals
            if fp.resolve() != self_path:
                for name, pat in patterns.items():
                    if name == "cn_phone" and ext == ".html":
                        continue
                    m = pat.findall(txt)
                    if m:
                        issues.append(f"[PATTERN:{name}] {rel} -> {m[:3]}")

            # Check relative markdown links
            if ext == ".md":
                clean_md = strip_code_and_math(txt)
                for m in re.finditer(r"!?\[[^\]]*\]\(([^)]+)\)", clean_md):
                    href = m.group(1).strip().split()[0]
                    if href.startswith(("http://", "https://", "mailto:", "#", "data:")):
                        continue
                    target_part = urllib.parse.unquote(href.split("#", 1)[0])
                    if not target_part:
                        continue
                    resolved = (fp.parent / target_part).resolve()
                    if not resolved.exists():
                        broken_links += 1
                        if broken_links <= 30:
                            issues.append(f"[BROKEN_LINK] {rel} -> {href}")

    print(f"Scanned {total_files} files ({total_bytes/1024/1024:.2f} MB) in {repo_root}")
    if broken_links > 30:
        issues.append(f"... and {broken_links - 30} more broken markdown links")

    if issues:
        print(f"\nFound {len(issues)} issue(s):")
        for it in issues[:60]:
            print(" ", it)
        return 1

    print("ALL CHECKS PASSED: 0 sensitive hits, 0 disallowed files, 0 broken links.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="开源备考仓库发布前隐私与死链自检")
    parser.add_argument("repo", type=pathlib.Path, help="待检仓库根目录")
    parser.add_argument("--extra-pattern", help="自定义敏感词正则（如 '张三|某大学'）")
    parser.add_argument("--max-file-mb", type=float, default=5.0, help="单文件体积告警阈值 MB（默认 5.0）")
    args = parser.parse_args()
    return audit_repo(args.repo.resolve(), args.extra_pattern, args.max_file_mb)


if __name__ == "__main__":
    sys.exit(main())
