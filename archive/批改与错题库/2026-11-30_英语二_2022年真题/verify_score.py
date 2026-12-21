# -*- coding: utf-8 -*-
"""
2022 年考研英语二全卷得分自动化核验脚本
功能：自动解析 01_批改报告 中的各题得分与大盘统计，校验分值与算术加和，杜绝口算心算误差。
支持分阶段模考：已批改模块严格断言逐题累加与总分一致；未作答模块显式标记待评状态。
"""

import re
import sys
from pathlib import Path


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

    total_earned = 0.0
    total_possible = 0.0

    # 1. Section I 完形填空 (1~20, 每题 0.5 分, 满分 10.0)
    cloze_items = [m for m in obj_matches if 1 <= int(m[0]) <= 20]
    if cloze_items:
        assert len(cloze_items) == 20, f"完形填空题数异常: 期望 20 题, 实得 {len(cloze_items)} 题"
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
        total_earned += cloze_sum
        total_possible += 10.0
        print(
            f"  - [PASS] 完形填空 (1~20题): {correct_count}对 {wrong_count}错 | 实得 {cloze_sum:.1f} / 10.0 分 ({cloze_sum/10.0*100:.1f}%)"
        )
    else:
        print("  - [WAIT] 完形填空 (1~20题): ⏳ 待作答")

    # 2. Section II Part A 阅读理解 (21~40, 每题 2.0 分, 满分 40.0)
    part_a_ranges = [
        ("Text 1", 21, 25),
        ("Text 2", 26, 30),
        ("Text 3", 31, 35),
        ("Text 4", 36, 40),
    ]
    for label, start_q, end_q in part_a_ranges:
        items = [m for m in obj_matches if start_q <= int(m[0]) <= end_q]
        if items:
            assert len(items) == 5, f"{label} 题数异常: 期望 5 题, 实得 {len(items)} 题"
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
            total_earned += sec_sum
            total_possible += 10.0
            print(
                f"  - [PASS] 阅读 {label} ({start_q}~{end_q}题): {c_cnt}对 {w_cnt}错 | 实得 {sec_sum:.1f} / 10.0 分 ({sec_sum/10.0*100:.1f}%)"
            )
        else:
            print(f"  - [WAIT] 阅读 {label} ({start_q}~{end_q}题): ⏳ 待作答")

    # 3. Section II Part B 新题型 (41~45, 每题 2.0 分, 满分 10.0)
    part_b_items = [m for m in obj_matches if 41 <= int(m[0]) <= 45]
    if part_b_items:
        assert len(part_b_items) == 5, f"Part B 题数异常: 期望 5 题, 实得 {len(part_b_items)} 题"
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
        total_earned += pb_sum
        total_possible += 10.0
        print(
            f"  - [PASS] 新题型 Part B (41~45题): {c_cnt}对 {w_cnt}错 | 实得 {pb_sum:.1f} / 10.0 分 ({pb_sum/10.0*100:.1f}%)"
        )
    else:
        print("  - [WAIT] 新题型 Part B (41~45题): ⏳ 待作答")

    # 4. 主观题 (46 翻译 15.0 / 47 小作文 10.0 / 48 大作文 15.0)
    obj_earned = total_earned
    obj_possible = total_possible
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

    total_earned = obj_earned + subj_earned
    total_possible = obj_possible + subj_possible

    # 5. 校验汇总行与总得分一致性
    obj_rate = (obj_earned / obj_possible * 100) if obj_possible > 0 else 0.0
    rate = (total_earned / total_possible * 100) if total_possible > 0 else 0.0
    print("-" * 64)
    print(f"  - 当前客观已批累计: {obj_earned:.1f} / {obj_possible:.1f} 分 (得分率: {obj_rate:.2f}%)")
    print(f"  - 当前已批改累计: {total_earned:.1f} / {total_possible:.1f} 分 (得分率: {rate:.2f}%)")

    obj_row = re.search(
        r"\*\*【当前客观已批累计】\*\*\s*\|\s*\*{0,2}[^|]+\*{0,2}\s*\|\s*\*{0,2}([\d\.]+)\*{0,2}\s*\|\s*\*{0,2}([\d\.]+)\*{0,2}\s*\|\s*\*{0,2}([\d\.]+)%\*{0,2}",
        content,
    )
    if obj_row:
        assert abs(float(obj_row.group(1)) - obj_possible) < 1e-6, "客观总分分母不一致"
        assert abs(float(obj_row.group(2)) - obj_earned) < 1e-6, "客观总得分不一致"
        assert abs(float(obj_row.group(3)) - obj_rate) < 0.05, "客观得分率不一致"
        print("  - [PASS] 客观已批累计行与逐题加总完全对齐，零误差！")

    total_row = re.search(
        r"\*\*【当前已批改累计总计】\*\*\s*\|\s*\*{0,2}[^|]+\*{0,2}\s*\|\s*\*{0,2}([\d\.]+)\*{0,2}\s*\|\s*\*{0,2}([\d\.]+)\*{0,2}(?:\s*\*\([^)]+\)\*)?\s*\|\s*\*{0,2}([\d\.]+)%\*{0,2}",
        content,
    )
    if total_row:
        rep_possible = float(total_row.group(1))
        rep_earned = float(total_row.group(2))
        rep_rate = float(total_row.group(3))
        assert abs(rep_possible - total_possible) < 1e-6, (
            f"报告总分分母不一致: 报告={rep_possible}, 计算={total_possible}"
        )
        assert abs(rep_earned - total_earned) < 1e-6, (
            f"报告总得分不一致: 报告={rep_earned}, 计算={total_earned}"
        )
        assert abs(rep_rate - rate) < 0.05, (
            f"报告总得分率不一致: 报告={rep_rate}, 计算={rate}"
        )
        print("  - [PASS] 大盘总计行与逐题加总完全对齐，零误差！")
    else:
        full_row = re.search(
            r"\*\*【全卷总分合计】\*\*\s*\|\s*\*{0,2}1 ~ 48\*{0,2}\s*\|\s*\*{0,2}([\d\.]+)\*{0,2}\s*\|\s*\*{0,2}([\d\.]+)\*{0,2}\s*\|",
            content,
        )
        if full_row:
            rep_possible = float(full_row.group(1))
            rep_earned = float(full_row.group(2))
            assert abs(rep_possible - total_possible) < 1e-6
            assert abs(rep_earned - total_earned) < 1e-6
            print("  - [PASS] 全卷总分合计与逐题加总完全对齐，零误差！")

    print("=" * 64)
    print("核验通过：所有已批改题号、标答判定、分项小计与总分加和 100% 精确一致！")
    return True


if __name__ == "__main__":
    report_file = Path(__file__).parent / "01_批改报告_英语二_2022年真题.md"
    success = parse_report(report_file)
    sys.exit(0 if success else 1)
