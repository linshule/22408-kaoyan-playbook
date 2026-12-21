# -*- coding: utf-8 -*-
"""
2025 年考研英语二全卷得分自动化核验脚本
功能：自动解析 01_批改报告 中的各题得分与大盘统计，校验分值、官方标答与算术加和，杜绝口算心算误差。
支持分阶段模考：已批改客观模块严格断言逐题累加与总分一致；前置已批大作文(Q48)同步核验。
"""

import re
import sys
from pathlib import Path

EXPECTED_USER_ANS = "DABBDBCCDAABDDBACCBC" + "BCADA" + "BCCCD" + "ABABD" + "CDADD" + "ECDBA"
EXPECTED_KEY_ANS = "DACBDBACDAABDDBACCBC" + "BCADA" + "BCCBC" + "ABABD" + "CDADD" + "FCGBA"


def parse_report(report_path: Path) -> bool:
    if not report_path.exists():
        print(f"Error: {report_path} does not exist.")
        return False

    content = report_path.read_text(encoding="utf-8")

    print(f"正在核验: {report_path.name}")
    print("=" * 64)

    obj_matches = re.findall(
        r"\|\s*\*{0,2}(\d+)\*{0,2}\s*\|\s*\*{0,2}([A-G]|待作答)\*{0,2}\s*\|\s*\*{0,2}([A-G])\*{0,2}\s*\|\s*(✅ 对|❌ 错|⏳ 待判)\s*\|\s*\*{0,2}([\d\.]+)\*{0,2}\s*\|\s*\*{0,2}([\d\.]+)\*{0,2}\s*\|",
        content,
    )

    assert len(obj_matches) == 45, f"客观题总条数异常: 期望 45 题, 实得 {len(obj_matches)} 题"
    sorted_matches = sorted(obj_matches, key=lambda m: int(m[0]))
    for idx, (qno, user_ans, key_ans, verdict, _, _) in enumerate(sorted_matches):
        assert int(qno) == idx + 1, f"题号不连续: 期望 {idx + 1}, 实得 {qno}"
        assert user_ans == EXPECTED_USER_ANS[idx], f"Q{qno} 考生作答不匹配: {user_ans} vs {EXPECTED_USER_ANS[idx]}"
        assert key_ans == EXPECTED_KEY_ANS[idx], f"Q{qno} 官方标答不匹配: {key_ans} vs {EXPECTED_KEY_ANS[idx]}"

    obj_earned = 0.0
    obj_possible = 0.0

    # 1. Section I 完形填空 (1~20, 每题 0.5 分, 满分 10.0)
    cloze_items = [m for m in sorted_matches if 1 <= int(m[0]) <= 20]
    assert len(cloze_items) == 20
    cloze_sum = 0.0
    for qno, user_ans, key_ans, verdict, full_pts, earned_pts in cloze_items:
        f_pts = float(full_pts)
        e_pts = float(earned_pts)
        assert abs(f_pts - 0.5) < 1e-6, f"Q{qno} 分值应为 0.5, 实为 {f_pts}"
        if verdict == "✅ 对":
            assert user_ans == key_ans, f"Q{qno} 判定为对但答案不一致: {user_ans} vs {key_ans}"
            assert abs(e_pts - 0.5) < 1e-6, f"Q{qno} 实得分应为 0.5"
        else:
            assert user_ans != key_ans, f"Q{qno} 判定为错但答案一致"
            assert abs(e_pts - 0.0) < 1e-6, f"Q{qno} 实得分应为 0.0"
        cloze_sum += e_pts

    correct_count = sum(1 for m in cloze_items if m[3] == "✅ 对")
    wrong_count = sum(1 for m in cloze_items if m[3] == "❌ 错")
    assert correct_count + wrong_count == 20
    assert abs(cloze_sum - correct_count * 0.5) < 1e-6
    obj_earned += cloze_sum
    obj_possible += 10.0
    print(
        f"  - [PASS] 完形填空 (1~20题): {correct_count}对 {wrong_count}错 | 实得 {cloze_sum:.1f} / 10.0 分 ({cloze_sum/10.0*100:.1f}%)"
    )

    # 2. Section II Part A 阅读理解 (21~40, 每题 2.0 分, 满分 40.0)
    part_a_ranges = [
        ("Text 1", 21, 25),
        ("Text 2", 26, 30),
        ("Text 3", 31, 35),
        ("Text 4", 36, 40),
    ]
    for label, start_q, end_q in part_a_ranges:
        items = [m for m in sorted_matches if start_q <= int(m[0]) <= end_q]
        assert len(items) == 5
        sec_sum = 0.0
        for qno, user_ans, key_ans, verdict, full_pts, earned_pts in items:
            f_pts = float(full_pts)
            e_pts = float(earned_pts)
            assert abs(f_pts - 2.0) < 1e-6, f"Q{qno} 分值应为 2.0"
            if verdict == "✅ 对":
                assert user_ans == key_ans
                assert abs(e_pts - 2.0) < 1e-6
            else:
                assert user_ans != key_ans
                assert abs(e_pts - 0.0) < 1e-6
            sec_sum += e_pts
        c_cnt = sum(1 for m in items if m[3] == "✅ 对")
        w_cnt = sum(1 for m in items if m[3] == "❌ 错")
        obj_earned += sec_sum
        obj_possible += 10.0
        print(
            f"  - [PASS] 阅读 {label} ({start_q}~{end_q}题): {c_cnt}对 {w_cnt}错 | 实得 {sec_sum:.1f} / 10.0 分 ({sec_sum/10.0*100:.1f}%)"
        )

    # 3. Section II Part B 新题型 (41~45, 每题 2.0 分, 满分 10.0)
    part_b_items = [m for m in sorted_matches if 41 <= int(m[0]) <= 45]
    assert len(part_b_items) == 5
    pb_sum = 0.0
    for qno, user_ans, key_ans, verdict, full_pts, earned_pts in part_b_items:
        f_pts = float(full_pts)
        e_pts = float(earned_pts)
        assert abs(f_pts - 2.0) < 1e-6
        if verdict == "✅ 对":
            assert user_ans == key_ans
            assert abs(e_pts - 2.0) < 1e-6
        else:
            assert user_ans != key_ans
            assert abs(e_pts - 0.0) < 1e-6
        pb_sum += e_pts
    c_cnt = sum(1 for m in part_b_items if m[3] == "✅ 对")
    w_cnt = sum(1 for m in part_b_items if m[3] == "❌ 错")
    obj_earned += pb_sum
    obj_possible += 10.0
    print(
        f"  - [PASS] 新题型 Part B (41~45题): {c_cnt}对 {w_cnt}错 | 实得 {pb_sum:.1f} / 10.0 分 ({pb_sum/10.0*100:.1f}%)"
    )

    # 4. 主观题 (46 翻译 15.0 / 47 小作文 10.0 / 48 大作文 15.0)
    subj_earned = 0.0
    subj_possible = 0.0
    subj_matches = re.findall(
        r"\|\s*\*{0,2}(46|47|48)\*{0,2}\s*\|\s*([\d\.]+)\s*\|\s*\*{0,2}([\d\.]+)\*{0,2}(?:\s*\*\([^)]+\)\*)?\s*\|",
        content,
    )
    if subj_matches:
        for qno, full_pts, earned_pts in subj_matches:
            f_pts = float(full_pts)
            e_pts = float(earned_pts)
            assert 0.0 <= e_pts <= f_pts, f"Q{qno} 得分越界"
            subj_earned += e_pts
            subj_possible += f_pts
            print(f"  - [PASS] 主观题 第 {qno} 题: 实得 {e_pts:.1f} / {f_pts:.1f} 分")
    else:
        print("  - [WAIT] 主观题 (46 翻译 / 47 小作文 / 48 大作文): ⏳ 待作答")

    # 5. 校验客观汇总与全卷已批汇总
    obj_rate = (obj_earned / obj_possible * 100) if obj_possible > 0 else 0.0
    total_earned = obj_earned + subj_earned
    total_possible = obj_possible + subj_possible
    total_rate = (total_earned / total_possible * 100) if total_possible > 0 else 0.0

    print("-" * 64)
    print(f"  - 当前客观已批累计: {obj_earned:.1f} / {obj_possible:.1f} 分 (得分率: {obj_rate:.2f}%)")
    print(f"  - 全卷已批累计(含写作): {total_earned:.1f} / {total_possible:.1f} 分 (得分率: {total_rate:.2f}%)")

    obj_row = re.search(
        r"\*\*【当前客观已批累计】\*\*\s*\|\s*\*{0,2}[^|]+\*{0,2}\s*\|\s*\*{0,2}([\d\.]+)\*{0,2}\s*\|\s*\*{0,2}([\d\.]+)\*{0,2}\s*\|\s*\*{0,2}([\d\.]+)%\*{0,2}",
        content,
    )
    assert obj_row is not None, "未找到客观已批累计行"
    assert abs(float(obj_row.group(1)) - obj_possible) < 1e-6, "客观总分分母不一致"
    assert abs(float(obj_row.group(2)) - obj_earned) < 1e-6, "客观总得分不一致"
    assert abs(float(obj_row.group(3)) - obj_rate) < 0.05, "客观得分率不一致"
    print("  - [PASS] 客观已批累计行与逐题加总完全对齐，零误差！")

    total_row = re.search(
        r"\*\*【全卷已批累计（含(?:前置)?写作）】\*\*\s*\|\s*\*{0,2}[^|]+\*{0,2}\s*\|\s*\*{0,2}([\d\.]+)\*{0,2}\s*\|\s*\*{0,2}([\d\.]+)\*{0,2}(?:\s*\*\([^)]+\)\*)?\s*\|\s*\*{0,2}([\d\.]+)%\*{0,2}",
        content,
    )
    assert total_row is not None, "未找到全卷已批累计行"
    assert abs(float(total_row.group(1)) - total_possible) < 1e-6, "全卷总分分母不一致"
    assert abs(float(total_row.group(2)) - total_earned) < 1e-6, "全卷总得分不一致"
    assert abs(float(total_row.group(3)) - total_rate) < 0.05, "全卷得分率不一致"
    print("  - [PASS] 全卷已批累计行与逐题加总完全对齐，零误差！")

    print("=" * 64)
    print("核验通过：所有已批改题号、标答判定、分项小计与总分加和 100% 精确一致！")
    return True


if __name__ == "__main__":
    report_file = Path(__file__).parent / "01_批改报告_英语二_2025年真题.md"
    success = parse_report(report_file)
    sys.exit(0 if success else 1)
