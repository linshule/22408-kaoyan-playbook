# -*- coding: utf-8 -*-
"""
Verification Script for 2027 Kaoyan Politics One-Page Sheet Lecture Notes
"""

import re
import os

target_path = r'.\2027考研政治一页纸_全书知识点通俗精讲讲义.md'

with open(target_path, 'r', encoding='utf-8') as f:
    text = f.read()

print("File size:", len(text), "chars,", os.path.getsize(target_path), "bytes")
print("Total lines:", len(text.splitlines()))

# 1. Check all 100 Knowledge Points
kp_matches = re.findall(r'知识点\s*(\d+)', text)
found_nums = sorted(list(set(int(x) for x in kp_matches)))
missing_kps = [i for i in range(1, 101) if i not in found_nums]
print(f"Total KP tags matched: {len(kp_matches)}")
print(f"Distinct KPs found: {len(found_nums)} (Min: {found_nums[0]}, Max: {found_nums[-1]})")
print("Missing KPs:", missing_kps if missing_kps else "None! All 100 KPs present!")

# 2. Check Math Formulas
math_inlines = re.findall(r'\$([^\$\n]+)\$', text)
print(f"Total inline math occurrences: {len(math_inlines)}")
for m in math_inlines:
    if '\\\\' in m:
        print("Warning double backslash in math:", m)

# 3. Check Headings Hierarchy
headings = [line for line in text.splitlines() if line.startswith('#')]
print(f"Total Headings: {len(headings)}")
h1_count = len([h for h in headings if h.startswith('# ')])
h2_count = len([h for h in headings if h.startswith('## ')])
h3_count = len([h for h in headings if h.startswith('### ')])
print(f"H1: {h1_count}, H2: {h2_count}, H3: {h3_count}")

# 4. Check Key Mnemonics
mnemonics = [
    "牢二枢纽剩余基", "科命", "2必", "德法两转变", "马恩第一家族",
    "德历史", "公共", "工资", "法国巴黎", "哥够香", "全面反杜林", "实践费",
    "策雇股民", "借生商", "金铲铲", "焚诀", "甲流",
    "徐四睁眼见阎王喂海狮，郑观应是公主", "Fa男鸡弯腚鼓", "尊师重教",
    "米帝死期", "进香转城", "打扫屋子倒炉灶", "工农小民",
    "十字路口像个字", "十全十美好开端", "康熙底线心存贞洁",
    "必须选国情，可能选矛盾", "六六结合七大飞跃，五六结合改革飞跃",
    "战斗党", "武弟弟", "是群主",
    "一大党二大二反", "科比公主爱打农药", "店内神仙本子多",
    "李倩只管四种手机", "高中前辈用医保买了药膳和煎包",
    "县里行司，前要管后", "事事为"
]

missing_mnemonics = []
for mn in mnemonics:
    if mn not in text:
        missing_mnemonics.append(mn)

if missing_mnemonics:
    print("Missing Mnemonics:", missing_mnemonics)
else:
    print("ALL 38+ KEY MNEMONICS VERIFIED IN TEXT!")
