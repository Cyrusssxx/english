# -*- coding: utf-8 -*-
"""固定句式主谓一致 + 中文细节句同步（2026-12-16）"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'pwa', 'data')
TOOLS = os.path.join(ROOT, 'tools')

PLURALS = ['qualifications', 'offline activities', 'other factors', 'other purposes', 'team sports']

EN_FILES = [os.path.join(DATA, 'yati.json'),
            os.path.join(TOOLS, 'yati_orig_en.json'),
            os.path.join(DATA, 'writing_apply.json'),
            os.path.join(DATA, 'writing_apply_marks.json')]

# 英文 comes -> come（复数主语）
for fp in EN_FILES:
    t = io.open(fp, encoding='utf-8').read()
    n = 0
    for subj in PLURALS:
        old = subj + ' comes last, making up'
        new = subj + ' come last, making up'
        c = t.count(old)
        if c:
            t = t.replace(old, new)
            n += c
    if n:
        io.open(fp, 'w', encoding='utf-8', newline='').write(t)
    print('EN %-26s %d' % (os.path.basename(fp), n))

# 中文细节句：占 p1 / 被 p2 选择 / 占 p3 / 以 p4 位居末位 → 以 p1 居首 / 分别被 p2 和 p3 选择 / p4 居末
# 先检查真实中文形态再改
CN = os.path.join(TOOLS, 'yati_orig_cn.py')
t = io.open(CN, encoding='utf-8').read()
print('CN 旧形态计数:', t.count('位居首位'), t.count('分别被'), t.count('位居末位'))

# 模板中文已由主脚本改；yati_orig_cn 的中文细节句是 block[1]（正文第2段），检查其形态
ns = {}
exec(compile(t, CN, 'exec'), ns)
for no in [6, 9, 27, 29, 34, 35, 36, 37, 44]:
    b = ns['CN'].get(no)
    if b and len(b) > 1 and b[1]:
        print(no, b[1][:150])
