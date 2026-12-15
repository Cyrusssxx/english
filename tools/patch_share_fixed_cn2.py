# -*- coding: utf-8 -*-
"""中文细节句对齐固定句式（2026-12-16）"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'pwa', 'data')
TOOLS = os.path.join(ROOT, 'tools')

# 1) yati_orig_cn.py：NO37 特例（运动占56%，被44%的人选择，朋友倾诉和娱乐占38%）
CN = os.path.join(TOOLS, 'yati_orig_cn.py')
src = io.open(CN, encoding='utf-8').read()
old37 = '具体而言，运动占56%，被44%的人选择，朋友倾诉和娱乐占38%，而独处则以20%位居末位。'
new37 = '具体而言，运动以56%位居首位，其后是朋友倾诉和娱乐，分别被44%和38%的人选择，而独处则以20%位居末位。'
n37 = src.count(old37)
if n37:
    src = src.replace(old37, new37)
    io.open(CN, 'w', encoding='utf-8', newline='').write(src)
print('yati_orig_cn NO37:', n37)

# 2) writing_apply.json apply_cn：三种形态
AP = os.path.join(DATA, 'writing_apply.json')
d = json.load(io.open(AP, encoding='utf-8'))

RE4 = re.compile(r'(.+?)占 ([\d.]+%)，(.+?)被 ([\d.]+%) 的人选择，(.+?)占 ([\d.]+%)，而(.+?)则以 ([\d.]+%) 位居末位。')
RE3 = re.compile(r'(.+?)占 ([\d.]+%)，(.+?)被 ([\d.]+%) 的人选择，而(.+?)则以 ([\d.]+%) 位居末位。')
RE4B = re.compile(r'(.+?)占 ([\d.]+%)，(.+?)被 ([\d.]+%) 的人选择，而(.+?)占 ([\d.]+%)，而(.+?)则以 ([\d.]+%) 位居末位。')

def c4(m):
    a, p1, b, p2, c, p3, e, p4 = m.groups()
    return '%s以 %s 位居首位，其后是%s和%s，分别被 %s 和 %s 的人选择，而%s则以 %s 位居末位。' % (a, p1, b, c, p2, p3, e, p4)

def c3(m):
    a, p1, b, p2, e, p3 = m.groups()
    return '%s以 %s 位居首位，其后是%s，被 %s 的人选择，而%s则以 %s 位居末位。' % (a, p1, b, p2, e, p3)

hits = 0
for y, obj in d.items():
    cn = obj.get('apply_cn', '')
    if not cn:
        continue
    out, n = RE4.subn(c4, cn)
    if not n:
        out, n = RE3.subn(c3, cn)
    if n:
        obj['apply_cn'] = out
        hits += n
        print(y, 'ok')
if hits:
    with io.open(AP, 'w', encoding='utf-8', newline='') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')
print('apply_cn:', hits)
