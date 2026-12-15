# -*- coding: utf-8 -*-
"""最后清理：marks 骨架句 + writing_templates alts 残留键（2026-12-15）"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'pwa', 'data')

# 1. marks 整句 en 字段
fp = os.path.join(DATA, 'writing_apply_marks.json')
d = json.load(io.open(fp, encoding='utf-8'))
RULES = {
    'The {{chart}} chart above presents the distribution of {{topic}} in {{year}}, with {{item1}} accounting for the largest share.':
        'The {{chart}} chart above presents the distribution of {{topic}} in {{year}}.',
    'To be specific, {{item1}} takes the lead at {{percent1}}, followed by {{item2}} and {{item3}} at {{percent2}} and {{percent3}} respectively, while {{item4}} comes last at {{percent4}}.':
        'To be specific, {{item1}} accounts for {{percent1}}, {{item2}} is chosen by {{percent2}}, {{item3}} makes up {{percent3}}, while {{item4}} comes last at {{percent4}}.',
}
n = 0
def walk(o):
    global n
    if isinstance(o, dict):
        for k, v in list(o.items()):
            if isinstance(v, str) and v in RULES:
                o[k] = RULES[v]
                n += 1
            else:
                walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)
walk(d)
if n:
    with io.open(fp, 'w', encoding='utf-8', newline='') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')
print('OK marks %d 处' % n)

# 2. writing_templates alts 残留键（组合骨架的 alts 未清）
fp = os.path.join(DATA, 'writing_templates.json')
d = json.load(io.open(fp, encoding='utf-8'))
n = 0
def clean_alts(o):
    global n
    if isinstance(o, dict):
        for k in list(o.keys()):
            if k in ('accounting for the largest share', 'takes the lead at', 'followed by', 'respectively'):
                del o[k]
                n += 1
            else:
                clean_alts(o[k])
    elif isinstance(o, list):
        for v in o:
            clean_alts(v)
clean_alts(d)
if n:
    with io.open(fp, 'w', encoding='utf-8', newline='') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')
print('OK alts 残留键 %d 处' % n)
print('DONE')
