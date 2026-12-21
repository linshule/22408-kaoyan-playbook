# -*- coding: utf-8 -*-
"""2026 张宇四套卷·卷一（数二）得分校验脚本"""

mcq_scores = [
    5,  # Q1: D == D
    5,  # Q2: C == C
    5,  # Q3: B == B
    0,  # Q4: A != D
    5,  # Q5: A == A
    5,  # Q6: A == A
    5,  # Q7: C == C
    5,  # Q8: B == B
    5,  # Q9: B == B
    5,  # Q10: C == C
]

fill_scores = [
    5,  # Q11: -1/(6e)
    5,  # Q12: 11/9
    5,  # Q13: y=x-1
    0,  # Q14: -x-y != -(x+y) + (f(y)-f(x))/2 (注：含做题本疑似印错备注)
    0,  # Q15: 空白未填
    5,  # Q16: [[1,2,3],[1,2,3],[2,4,6]]
]

essay_scores = [
    10,  # Q17: 10/10
    10,  # Q18: 10/12 (-2: y''(-1)误算为1、缺解y(-1)=0与y^2+1!=0说明)
    4,   # Q19: 4/12  (-2: (1)直接将含x的ξ提出积分号; -6: (2)罗尔预设ξ1!=0错+错把(1)套用到g而非g'且未完)
    8,   # Q20: 8/12  (-4: 配方漏加右边常数致半径错为1而非√2，结果错为13π/4而非7π)
    11,  # Q21: 11/12 (-1: x=1连续性未写左右极限Lim=y(1)，直接写y(1)代入两段)
    1,   # Q22: 1/12  (-11: 未先将非对称二次型矩阵对称化导致Q非正交且(2)未解出)
]

mcq_max = [5] * 10
fill_max = [5] * 6
essay_max = [10, 12, 12, 12, 12, 12]

mcq_sum = sum(mcq_scores)
fill_sum = sum(fill_scores)
obj_sum = mcq_sum + fill_sum
essay_sum = sum(essay_scores)
total = obj_sum + essay_sum

assert len(mcq_scores) == 10
assert len(fill_scores) == 6
assert len(essay_scores) == 6
assert sum(mcq_max) == 50
assert sum(fill_max) == 30
assert sum(essay_max) == 70
assert total == sum(mcq_scores) + sum(fill_scores) + sum(essay_scores)

print(f"选择题：{mcq_scores} => {mcq_sum} / 50 ({mcq_sum/50*100:.2f}%)")
print(f"填空题：{fill_scores} => {fill_sum} / 30 ({fill_sum/30*100:.2f}%)")
print(f"客观小计：{obj_sum} / 80 ({obj_sum/80*100:.2f}%)")
print(f"解答题：{essay_scores} => {essay_sum} / 70 ({essay_sum/70*100:.2f}%)")
print(f"全卷总分：{total} / 150 ({total/150*100:.2f}%)，累计失分 {150 - total} 分")
print("全部校验断言通过！")
