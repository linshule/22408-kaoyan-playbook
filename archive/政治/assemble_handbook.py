# -*- coding: utf-8 -*-
"""
Assembler Script for 2027 Kaoyan Politics One-Page Sheet Lecture Notes
"""

import os
import sys

sys.path.append(r'.')

import gen_part1_mayuan
import gen_part2_shigang
import gen_part3_xinsixiang_fazhi

def main():
    part1 = gen_part1_mayuan.get_part1_content()
    part2 = gen_part2_shigang.get_part2_content()
    part3 = gen_part3_xinsixiang_fazhi.get_part3_content()

    full_content = part1.strip() + "\n\n" + part2.strip() + "\n\n" + part3.strip() + "\n"

    target_path = r'.\2027考研政治一页纸_全书知识点通俗精讲讲义.md'
    with open(target_path, 'w', encoding='utf-8') as f:
        f.write(full_content)

    print(f"Assembly complete!")
    print(f"Target: {target_path}")
    print(f"File size: {os.path.getsize(target_path)} bytes")
    print(f"Total lines: {len(full_content.splitlines())}")
    print(f"Total characters: {len(full_content)}")

if __name__ == '__main__':
    main()
