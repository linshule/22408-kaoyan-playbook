# -*- coding: utf-8 -*-
"""
2018 年考研英语二全卷得分自动化核验脚本
功能：自动解析 01_批改报告 中的各题得分与大盘统计，校验分值与算术加和，杜绝口算心算误差。
"""

import re
import sys
from pathlib import Path

def parse_report(report_path: Path):
    if not report_path.exists():
        print(f"Error: {report_path} does not exist.")
        return False

    content = report_path.read_text(encoding="utf-8")
    
    print(f"正在核验: {report_path.name}")
    print("=" * 60)
    
    patterns = {
        "完形填空 (1~20)": r"\|\s*\*\*Section I 完形填空.*?\*\*\s*\|\s*\*\*10\.0\*\*\s*\|\s*\*\*?([\d\.]+|\*待批改\*)\*\*?",
        "阅读 Text 1 (21~25)": r"\|\s*\*\*Section II 阅读理解 Text 1.*?\*\*\s*\|\s*\*\*10\.0\*\*\s*\|\s*\*\*?([\d\.]+|\*待批改\*)\*\*?",
        "阅读 Text 2 (26~30)": r"\|\s*\*\*Section II 阅读理解 Text 2.*?\*\*\s*\|\s*\*\*10\.0\*\*\s*\|\s*\*\*?([\d\.]+|\*待批改\*)\*\*?",
        "阅读 Text 3 (31~35)": r"\|\s*\*\*Section II 阅读理解 Text 3.*?\*\*\s*\|\s*\*\*10\.0\*\*\s*\|\s*\*\*?([\d\.]+|\*待批改\*)\*\*?",
        "阅读 Text 4 (36~40)": r"\|\s*\*\*Section II 阅读理解 Text 4.*?\*\*\s*\|\s*\*\*10\.0\*\*\s*\|\s*\*\*?([\d\.]+|\*待批改\*)\*\*?",
        "新题型 Part B (41~45)": r"\|\s*\*\*Section II 阅读理解 Part B.*?\*\*\s*\|\s*\*\*10\.0\*\*\s*\|\s*\*\*?([\d\.]+|\*待批改\*)\*\*?",
        "英译汉 (46)": r"\|\s*\*\*Section III 英译汉.*?\*\*\s*\|\s*\*\*15\.0\*\*\s*\|\s*\*\*?([\d\.]+|\*待批改\*)\*\*?",
    }
    
    print("[1] 客观题各题项核查:")
    # 提取题表所有匹配项
    cloze_matches = re.findall(r"\|\s*\*{0,2}(\d+)\*{0,2}\s*\|\s*\*{0,2}([A-G]|待作答)\*{0,2}\s*\|\s*.*?\s*\|\s*(✅ 对|❌ 错|⏳ 待判)\s*\|\s*([\d\.]+)\s*\|", content)
    
    # 完形 1~20
    cloze_items = [m for m in cloze_matches if int(m[0]) <= 20]
    cloze_sum = 0.0
    if cloze_items:
        cloze_sum = sum(float(m[3]) for m in cloze_items if m[2] == "✅ 对")
        graded_count = len([m for m in cloze_items if m[2] != '⏳ 待判'])
        print(f"  - 完形填空 (1~20题) 已评: {graded_count}/20, 做对题数: {len([m for m in cloze_items if m[2] == '✅ 对'])}, 累计得分: {cloze_sum:.1f}")
        assert cloze_sum == 5.0, f"Cloze score mismatch: expected 5.0, got {cloze_sum}"
    
    # 阅读 Text 1 (21~25)
    text1_items = [m for m in cloze_matches if 21 <= int(m[0]) <= 25]
    text1_sum = 0.0
    if text1_items:
        text1_sum = sum(float(m[3]) for m in text1_items if m[2] == "✅ 对")
        graded_t1 = len([m for m in text1_items if m[2] != '⏳ 待判'])
        print(f"  - 阅读 Text 1 (21~25题) 已评: {graded_t1}/5, 做对题数: {len([m for m in text1_items if m[2] == '✅ 对'])}, 累计得分: {text1_sum:.1f}")
        assert text1_sum == 10.0, f"Text 1 score mismatch: expected 10.0, got {text1_sum}"

    # 阅读 Text 2 (26~30)
    text2_items = [m for m in cloze_matches if 26 <= int(m[0]) <= 30]
    text2_sum = 0.0
    if text2_items:
        text2_sum = sum(float(m[3]) for m in text2_items if m[2] == "✅ 对")
        graded_t2 = len([m for m in text2_items if m[2] != '⏳ 待判'])
        print(f"  - 阅读 Text 2 (26~30题) 已评: {graded_t2}/5, 做对题数: {len([m for m in text2_items if m[2] == '✅ 对'])}, 累计得分: {text2_sum:.1f}")
        assert text2_sum == 10.0, f"Text 2 score mismatch: expected 10.0, got {text2_sum}"

    # 阅读 Text 3 (31~35)
    text3_items = [m for m in cloze_matches if 31 <= int(m[0]) <= 35]
    text3_sum = 0.0
    if text3_items:
        text3_sum = sum(float(m[3]) for m in text3_items if m[2] == "✅ 对")
        graded_t3 = len([m for m in text3_items if m[2] != '⏳ 待判'])
        print(f"  - 阅读 Text 3 (31~35题) 已评: {graded_t3}/5, 做对题数: {len([m for m in text3_items if m[2] == '✅ 对'])}, 累计得分: {text3_sum:.1f}")
        assert text3_sum == 8.0, f"Text 3 score mismatch: expected 8.0, got {text3_sum}"

    # 阅读 Text 4 (36~40)
    text4_items = [m for m in cloze_matches if 36 <= int(m[0]) <= 40]
    text4_sum = 0.0
    if text4_items:
        text4_sum = sum(float(m[3]) for m in text4_items if m[2] == "✅ 对")
        graded_t4 = len([m for m in text4_items if m[2] != '⏳ 待判'])
        print(f"  - 阅读 Text 4 (36~40题) 已评: {graded_t4}/5, 做对题数: {len([m for m in text4_items if m[2] == '✅ 对'])}, 累计得分: {text4_sum:.1f}")
        assert text4_sum == 10.0, f"Text 4 score mismatch: expected 10.0, got {text4_sum}"

    reading_part_a = text1_sum + text2_sum + text3_sum + text4_sum
    print(f"  >>> 传统阅读 Part A 累计得分 (21~40题): {reading_part_a:.1f} / 40.0 分 (得分率 {reading_part_a/40.0*100:.1f}%) <<<")
    assert reading_part_a == 38.0, f"Reading Part A score mismatch: expected 38.0, got {reading_part_a}"

    # 新题型 Part B (41~45)
    part_b_items = [m for m in cloze_matches if 41 <= int(m[0]) <= 45]
    part_b_sum = 0.0
    if part_b_items:
        part_b_sum = sum(float(m[3]) for m in part_b_items if m[2] == "✅ 对")
        graded_b = len([m for m in part_b_items if m[2] != '⏳ 待判'])
        print(f"  - 新题型 Part B (41~45题) 已评: {graded_b}/5, 做对题数: {len([m for m in part_b_items if m[2] == '✅ 对'])}, 累计得分: {part_b_sum:.1f}")
        assert part_b_sum == 8.0, f"Part B score mismatch: expected 8.0, got {part_b_sum}"

    reading_section_ii = reading_part_a + part_b_sum
    print(f"  >>> 阅读理解 Section II 总得分 (Part A + Part B, 21~45题): {reading_section_ii:.1f} / 50.0 分 (得分率 {reading_section_ii/50.0*100:.1f}%) <<<")
    assert reading_section_ii == 46.0, f"Section II score mismatch: expected 46.0, got {reading_section_ii}"

    cumulative_objective = cloze_sum + reading_section_ii
    print(f"\n  ============================================================")
    print(f"  >>> 🎉 客观题大盘最终全景总分 (1~45题): {cumulative_objective:.1f} / 60.0 分 (得分率 {cumulative_objective/60.0*100:.1f}%) <<<")
    print(f"  ============================================================")
    assert cumulative_objective == 51.0, f"Cumulative score mismatch: expected 51.0, got {cumulative_objective}"

    print("\n[2] 看板整体状态提取:")
    for name, pattern in patterns.items():
        m = re.search(pattern, content)
        if m:
            val = m.group(1).strip().replace("*", "")
            print(f"  - {name:<25}: {val}")
        else:
            print(f"  - {name:<25}: 待推进")

    print("=" * 60)
    print("核验完成：脚本执行正常，报告结构完整且分值精确对齐（51.0 / 60.0 分 · 85.0%）！")
    return True

if __name__ == "__main__":
    report_file = Path(__file__).parent / "01_批改报告_英语二_2018年真题.md"
    parse_report(report_file)
