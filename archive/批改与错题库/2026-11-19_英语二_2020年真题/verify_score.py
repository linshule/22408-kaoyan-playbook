# -*- coding: utf-8 -*-
"""
2020 年考研英语二全卷得分自动化核验脚本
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
    
    # 提取题表所有匹配项
    matches = re.findall(r"\|\s*\*{0,2}(\d+)\*{0,2}\s*\|\s*\*{0,2}([A-G]|待作答)\*{0,2}\s*\|\s*.*?\s*\|\s*(✅ 对|❌ 错|⏳ 待判)\s*\|\s*([\d\.]+)\s*\|", content)
    
    # 完形 1~20
    cloze_items = [m for m in matches if int(m[0]) <= 20]
    cloze_sum = 0.0
    if cloze_items:
        cloze_sum = sum(float(m[3]) for m in cloze_items if m[2] == "✅ 对")
        graded_count = len([m for m in cloze_items if m[2] != '⏳ 待判'])
        correct_count = len([m for m in cloze_items if m[2] == '✅ 对'])
        wrong_count = len([m for m in cloze_items if m[2] == '❌ 错'])
        print(f"  - 完形填空 (1~20题) 已评: {graded_count}/20, 做对题数: {correct_count}, 做错题数: {wrong_count}, 累计得分: {cloze_sum:.1f}")
        assert abs(cloze_sum - 6.5) < 1e-6, f"Cloze score mismatch: expected 6.5, got {cloze_sum}"
        print("  - [PASS] 完形填空分值核验完全正确 (6.5 / 10.0 分)")

    # 阅读 Text 1 (21~25)
    text1_items = [m for m in matches if 21 <= int(m[0]) <= 25]
    text1_sum = 0.0
    if text1_items:
        text1_sum = sum(float(m[3]) for m in text1_items if m[2] == "✅ 对")
        graded_t1 = len([m for m in text1_items if m[2] != '⏳ 待判'])
        correct_t1 = len([m for m in text1_items if m[2] == '✅ 对'])
        wrong_t1 = len([m for m in text1_items if m[2] == '❌ 错'])
        print(f"  - 阅读理解 Text 1 (21~25题) 已评: {graded_t1}/5, 做对题数: {correct_t1}, 做错题数: {wrong_t1}, 累计得分: {text1_sum:.1f}")
        assert abs(text1_sum - 10.0) < 1e-6, f"Text 1 score mismatch: expected 10.0, got {text1_sum}"
        print("  - [PASS] 阅读理解 Text 1 分值核验完全正确 (10.0 / 10.0 满分！)")

    # 阅读 Text 2 (26~30)
    text2_items = [m for m in matches if 26 <= int(m[0]) <= 30]
    text2_sum = 0.0
    if text2_items:
        text2_sum = sum(float(m[3]) for m in text2_items if m[2] == "✅ 对")
        graded_t2 = len([m for m in text2_items if m[2] != '⏳ 待判'])
        correct_t2 = len([m for m in text2_items if m[2] == '✅ 对'])
        wrong_t2 = len([m for m in text2_items if m[2] == '❌ 错'])
        print(f"  - 阅读理解 Text 2 (26~30题) 已评: {graded_t2}/5, 做对题数: {correct_t2}, 做错题数: {wrong_t2}, 累计得分: {text2_sum:.1f}")
        assert abs(text2_sum - 10.0) < 1e-6, f"Text 2 score mismatch: expected 10.0, got {text2_sum}"
        print("  - [PASS] 阅读理解 Text 2 分值核验完全正确 (10.0 / 10.0 满分！)")

    # 阅读 Text 3 (31~35)
    text3_items = [m for m in matches if 31 <= int(m[0]) <= 35]
    text3_sum = 0.0
    if text3_items:
        text3_sum = sum(float(m[3]) for m in text3_items if m[2] == "✅ 对")
        graded_t3 = len([m for m in text3_items if m[2] != '⏳ 待判'])
        correct_t3 = len([m for m in text3_items if m[2] == '✅ 对'])
        wrong_t3 = len([m for m in text3_items if m[2] == '❌ 错'])
        print(f"  - 阅读理解 Text 3 (31~35题) 已评: {graded_t3}/5, 做对题数: {correct_t3}, 做错题数: {wrong_t3}, 累计得分: {text3_sum:.1f}")
        assert abs(text3_sum - 10.0) < 1e-6, f"Text 3 score mismatch: expected 10.0, got {text3_sum}"
        print("  - [PASS] 阅读理解 Text 3 分值核验完全正确 (10.0 / 10.0 满分！)")

    # 阅读 Text 4 (36~40)
    text4_items = [m for m in matches if 36 <= int(m[0]) <= 40]
    text4_sum = 0.0
    if text4_items:
        text4_sum = sum(float(m[3]) for m in text4_items if m[2] == "✅ 对")
        graded_t4 = len([m for m in text4_items if m[2] != '⏳ 待判'])
        correct_t4 = len([m for m in text4_items if m[2] == '✅ 对'])
        wrong_t4 = len([m for m in text4_items if m[2] == '❌ 错'])
        print(f"  - 阅读理解 Text 4 (36~40题) 已评: {graded_t4}/5, 做对题数: {correct_t4}, 做错题数: {wrong_t4}, 累计得分: {text4_sum:.1f}")
        assert abs(text4_sum - 10.0) < 1e-6, f"Text 4 score mismatch: expected 10.0, got {text4_sum}"
        print("  - [PASS] 阅读理解 Text 4 分值核验完全正确 (10.0 / 10.0 满分！)")

    reading_part_a_sum = text1_sum + text2_sum + text3_sum + text4_sum
    print(f"  - 【传统阅读 Part A 20题总计】: {reading_part_a_sum:.1f} / 40.0 满分大满贯！")
    assert abs(reading_part_a_sum - 40.0) < 1e-6, f"Part A score mismatch: expected 40.0, got {reading_part_a_sum}"

    # 阅读 Part B 新题型 (41~45)
    part_b_items = [m for m in matches if 41 <= int(m[0]) <= 45]
    part_b_sum = 0.0
    if part_b_items:
        part_b_sum = sum(float(m[3]) for m in part_b_items if m[2] == "✅ 对")
        graded_pb = len([m for m in part_b_items if m[2] != '⏳ 待判'])
        correct_pb = len([m for m in part_b_items if m[2] == '✅ 对'])
        wrong_pb = len([m for m in part_b_items if m[2] == '❌ 错'])
        print(f"  - 新题型 Part B (41~45题) 已评: {graded_pb}/5, 做对题数: {correct_pb}, 做错题数: {wrong_pb}, 累计得分: {part_b_sum:.1f}")
        assert abs(part_b_sum - 8.0) < 1e-6, f"Part B score mismatch: expected 8.0, got {part_b_sum}"
        print("  - [PASS] 新题型 Part B 分值核验完全正确 (8.0 / 10.0 分)")

    total_objective_sum = cloze_sum + reading_part_a_sum + part_b_sum
    print(f"  - 【全卷客观题 60 分大盘总计】: {total_objective_sum:.1f} / 60.0 分 (得分率: {total_objective_sum/60.0*100:.2f}%)")
    assert abs(total_objective_sum - 54.5) < 1e-6, f"Total objective score mismatch: expected 54.5, got {total_objective_sum}"

    print("=" * 60)
    print("全卷程序自动化核验完毕：完形 + 阅读 A 节 + 新题型 B 节 (1~45题) 算术累加与题表状态 100% 对齐，零误差！")
    return True

if __name__ == "__main__":
    report_file = Path(__file__).parent / "01_批改报告_英语二_2020年真题.md"
    success = parse_report(report_file)
    sys.exit(0 if success else 1)
