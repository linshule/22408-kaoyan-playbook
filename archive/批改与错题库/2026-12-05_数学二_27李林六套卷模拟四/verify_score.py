# -*- coding: utf-8 -*-
"""27李林六套卷·数学二·第四套 分项与总分核验脚本"""

scores = {
    # 选择题 Q1~Q10 (每题 5 分，满分 50 分)
    "Q1":  (5, 5),
    "Q2":  (5, 5),
    "Q3":  (5, 5),
    "Q4":  (5, 0),
    "Q5":  (5, 5),
    "Q6":  (5, 5),
    "Q7":  (5, 5),
    "Q8":  (5, 5),
    "Q9":  (5, 5),
    "Q10": (5, 5),
    # 填空题 Q11~Q16 (每题 5 分，满分 30 分)
    "Q11": (5, 5),
    "Q12": (5, 5),
    "Q13": (5, 5),
    "Q14": (5, 5),
    "Q15": (5, 5),
    "Q16": (5, 5),
    # 解答题 Q17~Q22 (Q17=10分, Q18~Q22=12分，满分 70 分)
    "Q17": (10, 8),
    "Q18": (12, 7),
    "Q19": (12, 12),
    "Q20": (12, 12),
    "Q21": (12, 11),
    "Q22": (12, 11),
}

mc_keys = [f"Q{i}" for i in range(1, 11)]
fb_keys = [f"Q{i}" for i in range(11, 17)]
fr_keys = [f"Q{i}" for i in range(17, 23)]

mc_max = sum(scores[k][0] for k in mc_keys)
mc_got = sum(scores[k][1] for k in mc_keys)

fb_max = sum(scores[k][0] for k in fb_keys)
fb_got = sum(scores[k][1] for k in fb_keys)

fr_max = sum(scores[k][0] for k in fr_keys)
fr_got = sum(scores[k][1] for k in fr_keys)

obj_max = mc_max + fb_max
obj_got = mc_got + fb_got

tot_max = obj_max + fr_max
tot_got = obj_got + fr_got

assert mc_max == 50 and mc_got == 45
assert fb_max == 30 and fb_got == 30
assert obj_max == 80 and obj_got == 75
assert fr_max == 70 and fr_got == 61
assert tot_max == 150 and tot_got == 136
assert tot_max - tot_got == 14

print(f"选择题: {mc_got}/{mc_max} ({mc_got/mc_max*100:.2f}%)")
print(f"填空题: {fb_got}/{fb_max} ({fb_got/fb_max*100:.2f}%)")
print(f"客观小计: {obj_got}/{obj_max} ({obj_got/obj_max*100:.2f}%)")
print(f"解答题: {fr_got}/{fr_max} ({fr_got/fr_max*100:.2f}%)")
print(f"全卷总分: {tot_got}/{tot_max} ({tot_got/tot_max*100:.2f}%), 累计扣分: {tot_max - tot_got}")
