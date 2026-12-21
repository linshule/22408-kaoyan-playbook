# -*- coding: utf-8 -*-
"""
考研数学二技能环境自检脚本（跨平台通用版）
用于检查：
1. Python 运行环境 (>= 3.10，推荐 3.11)
2. 常用数学计算依赖 (SymPy, NumPy)
3. 参考卡 (references/) 完整性
4. 工作区本地考研数学 PDF（可选，通过 KAOYAN_WORKSPACE 环境变量或当前目录自动探测）
"""
from __future__ import annotations

import os
import sys
from pathlib import Path


def check() -> None:
    print("=" * 60)
    print("考研数学二 (kaoyan-math2) 技能环境自检")
    print("=" * 60)

    py_ver = sys.version_info
    print(f"[*] Python 版本: {py_ver.major}.{py_ver.minor}.{py_ver.micro} ({sys.executable})")
    if py_ver.major == 3 and py_ver.minor >= 10:
        print("  [OK] Python 版本符合要求 (>= 3.10)")
    else:
        print("  [WARN] 推荐使用 Python 3.11+")

    print("\n[*] 检查数学计算符号库依赖:")
    for pkg in ["sympy", "numpy"]:
        try:
            mod = __import__(pkg)
            ver = getattr(mod, "__version__", "unknown")
            print(f"  [OK] {pkg} (version: {ver})")
        except ImportError:
            print(f"  [MISSING] 缺少 {pkg}，可通过 `python -m pip install {pkg}` 安装")

    script_dir = Path(__file__).resolve().parent
    ref_dir = script_dir.parent / "references"

    print(f"\n[*] 检查参考卡目录: {ref_dir}")
    required_refs = [
        "advanced-math.md",
        "linear-algebra.md",
        "phase2-am.md",
        "phase2-la.md",
        "math2-traps.md",
    ]

    all_refs_ok = True
    for ref_name in required_refs:
        ref_path = ref_dir / ref_name
        if ref_path.exists():
            size_kb = ref_path.stat().st_size / 1024
            print(f"  [OK] {ref_name} ({size_kb:.1f} KB)")
        else:
            print(f"  [MISSING] 缺失参考卡: {ref_name}")
            all_refs_ok = False

    ws_env = os.environ.get("KAOYAN_WORKSPACE")
    workspace_dirs = [Path(ws_env)] if ws_env else []
    workspace_dirs.append(Path.cwd())
    print("\n[*] 检查本地考研数学教材/教辅（可选）:")
    found_any = False
    for ws in workspace_dirs:
        if ws.exists():
            for pattern in ("*数学*.pdf", "*武忠祥*.pdf"):
                for p in ws.glob(pattern):
                    print(f"  [FOUND] {p.name} ({p.stat().st_size / (1024 * 1024):.1f} MB)")
                    found_any = True
    if not found_any:
        print("  [INFO] 未在当前目录发现额外数学 PDF（内置核心参考卡与 SymPy 符号验算引擎不受影响）")

    print("\n" + "=" * 60)
    if all_refs_ok:
        print(" [ALL OK] 考研数学二技能环境配置完备，可正常启动！")
    else:
        print(" [WARN] 部分参考卡缺失，请检查安装目录！")
    print("=" * 60)


if __name__ == "__main__":
    check()
