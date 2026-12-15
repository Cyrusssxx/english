# -*- coding: utf-8 -*-
"""占比句主谓一致微调（2026-12-15）
复数主语须 are chosen by / make up。幂等。
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = [
    os.path.join(ROOT, 'pwa', 'data', 'writing_templates.json'),
    os.path.join(ROOT, 'pwa', 'data', 'yati.json'),
    os.path.join(ROOT, 'pwa', 'data', 'writing_apply.json'),
    os.path.join(ROOT, 'tools', 'yati_orig_en.json'),
]
RULES = [
    ('social activities is chosen by', 'social activities are chosen by'),
    ('books and periodicals is chosen by', 'books and periodicals are chosen by'),
    ('personal interests makes up', 'personal interests make up'),
    ('other aims makes up', 'other aims make up'),
    ('those aged 40 or younger is chosen by', 'those aged 40 or younger are chosen by'),
]
total = 0
for fp in FILES:
    txt = io.open(fp, encoding='utf-8').read()
    n = 0
    for old, new in RULES:
        c = txt.count(old)
        if c:
            txt = txt.replace(old, new)
            n += c
    if n:
        io.open(fp, 'w', encoding='utf-8', newline='').write(txt)
        total += n
        print('OK %-34s %d 处' % (os.path.basename(fp), n))
print('TOTAL', total)
