#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
22408 考研全科试卷自动核分校验脚本模板
用途：在批改完一套真题/模拟卷或订正某题分数后，用程序严格核验分项小计、得分率与总分，杜绝心算失误。
用法：
  1. 复制本文件到当次模考归档目录（命名为 verify_score.py）；
  2. 修改下方对应科目的小题得分字典；
  3. 运行 `python verify_score.py --subject math2`（可选：math2 / 408 / english2 / politics）。
"""

from __future__ import annotations

import argparse
import sys


def verify_math2() -> None:
    """现代数学二结构：10 单选(50) + 6 填空(30) + 6 解答(70) = 150"""
    choice = {f"Q{i}": 5 for i in range(1, 11)}          # 每题 0 或 5
    fill = {f"Q{i}": 5 for i in range(11, 17)}           # 每题 0 或 5
    essay_full = {"Q17": 10, "Q18": 12, "Q19": 12, "Q20": 12, "Q21": 12, "Q22": 12}
    essay = {"Q17": 10, "Q18": 12, "Q19": 10, "Q20": 12, "Q21": 8, "Q22": 12}

    assert len(choice) == 10 and len(fill) == 6 and len(essay) == 6
    assert sum(essay_full.values()) == 70
    for q, s in essay.items():
        assert 0 <= s <= essay_full[q], f"{q} 分数越界: {s}"

    s_choice = sum(choice.values())
    s_fill = sum(fill.values())
    s_essay = sum(essay.values())
    total = s_choice + s_fill + s_essay

    print("=== 数学二核分报告 ===")
    print(f"选择题: {s_choice:5.1f} / 50.0  ({s_choice/50*100:.1f}%)")
    print(f"填空题: {s_fill:5.1f} / 30.0  ({s_fill/30*100:.1f}%)")
    print(f"选填合计: {s_choice + s_fill:5.1f} / 80.0")
    print(f"解答题: {s_essay:5.1f} / 70.0  ({s_essay/70*100:.1f}%)")
    print(f"全卷总分: {total:5.1f} / 150.0 ({total/150*100:.2f}%)")


def verify_408() -> None:
    """408 统考结构：40 单选(80) + 7 综合大题(70) = 150"""
    # 示例：按四科录入客观题得分（每题 0 或 2）
    ds_obj = [2] * 11    # Q1~Q11 (22分)
    co_obj = [2] * 11    # Q12~Q22 (22分)
    os_obj = [2] * 10    # Q23~Q32 (20分)
    cn_obj = [2] * 8     # Q33~Q40 (16分)
    # 综合大题满分通常为 DS(15+8=23) + CO(13+10=23) + OS(7+8=15) + CN(9) = 70（按当年试卷调整）
    big_full = {"Q41": 15, "Q42": 8, "Q43": 13, "Q44": 10, "Q45": 7, "Q46": 8, "Q47": 9}
    big_got = {"Q41": 13, "Q42": 8, "Q43": 11, "Q44": 9, "Q45": 7, "Q46": 6, "Q47": 8}

    assert sum(big_full.values()) == 70
    for q, s in big_got.items():
        assert 0 <= s <= big_full[q], f"{q} 分数越界: {s}"

    obj_total = sum(ds_obj) + sum(co_obj) + sum(os_obj) + sum(cn_obj)
    big_total = sum(big_got.values())
    total = obj_total + big_total

    print("=== 408 统考核分报告 ===")
    print(f"单选分科: DS={sum(ds_obj)}/22 | CO={sum(co_obj)}/22 | OS={sum(os_obj)}/20 | CN={sum(cn_obj)}/16")
    print(f"客观合计: {obj_total:5.1f} / 80.0")
    print(f"大题合计: {big_total:5.1f} / 70.0")
    print(f"全卷总分: {total:5.1f} / 150.0 ({total/150*100:.2f}%)")


def verify_english2() -> None:
    """英语二结构：完形(10) + 阅读PartA(40) + 新题型PartB(10) + 翻译(15) + 小作文(10) + 大作文(15) = 100"""
    cloze = 7.5           # 20 × 0.5
    reading = [10, 8, 8, 8]  # Text 1~4，每篇 5 × 2
    part_b = 10.0         # 5 × 2
    translation = 10.0    # / 15
    small_essay = 7.0     # / 10
    big_essay = 11.5      # / 15

    obj = cloze + sum(reading) + part_b
    subj = translation + small_essay + big_essay
    total = obj + subj

    assert 0 <= cloze <= 10 and 0 <= sum(reading) <= 40 and 0 <= part_b <= 10
    assert 0 <= translation <= 15 and 0 <= small_essay <= 10 and 0 <= big_essay <= 15

    print("=== 英语二核分报告 ===")
    print(f"客观题: {obj:5.1f} / 60.0 (完形 {cloze} + 阅读 {sum(reading)} + 新题型 {part_b})")
    print(f"主观题: {subj:5.1f} / 40.0 (翻译 {translation} + 小作文 {small_essay} + 大作文 {big_essay})")
    print(f"全卷总分: {total:5.1f} / 100.0")


def verify_politics() -> None:
    """思想政治客观题结构：单选 16×1=16 + 多选 17×2=34 = 50（加分析题 50 = 100）"""
    single_correct = 13   # 0..16
    multi_correct = 11    # 0..17
    essay = 36.0          # 0..50（估分）

    assert 0 <= single_correct <= 16 and 0 <= multi_correct <= 17 and 0 <= essay <= 50
    obj = single_correct * 1 + multi_correct * 2
    print("=== 思想政治核分报告 ===")
    print(f"单选题: {single_correct:2d} / 16  ({single_correct/16*100:.1f}%)")
    print(f"多选题: {multi_correct*2:2d} / 34  ({multi_correct}/17 题)")
    print(f"选择合计: {obj:4.1f} / 50.0 ({obj/50*100:.1f}%)")
    print(f"预估总分: {obj + essay:4.1f} / 100.0 (含分析题估分 {essay})")


def main() -> None:
    parser = argparse.ArgumentParser(description="22408 考研全科试卷核分校验模板")
    parser.add_argument(
        "--subject",
        choices=["math2", "408", "english2", "politics"],
        default="math2",
        help="选择校验科目（默认 math2）",
    )
    args = parser.parse_args()
    dispatch = {
        "math2": verify_math2,
        "408": verify_408,
        "english2": verify_english2,
        "politics": verify_politics,
    }
    dispatch[args.subject]()


if __name__ == "__main__":
    sys.exit(main() or 0)
