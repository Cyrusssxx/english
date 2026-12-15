# -*- coding: utf-8 -*-
"""清理占比句式残留说明 + marks + 同步年份 json（2026-12-15）"""
import io
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'pwa', 'data')

RULES = [
    ('presents … with item1 accounting for the largest share；', 'presents …；'),
    ('item1 takes the lead at … / 后两项 at … respectively / item4 comes last at …',
     'item1 accounts for … / item2 is chosen by … / item3 makes up … / item4 comes last at …'),
    ('首项 takes the lead at，后两项用 followed by … and … at … respectively 合并，末项 comes last at 收尾；respectively 只跟后两项，别四项一起挂。',
     '四项占比词各异：accounts for / is chosen by / makes up / comes last at；'
     '不要再写 followed by … at … respectively。'),
]

# 1. writing_apply.json 中文说明
fp = os.path.join(DATA, 'writing_apply.json')
txt = io.open(fp, encoding='utf-8').read()
n = 0
for old, new in RULES:
    c = txt.count(old)
    txt = txt.replace(old, new)
    n += c
if n:
    io.open(fp, 'w', encoding='utf-8', newline='').write(txt)
print('OK writing_apply.json 说明 %d 处' % n)

# 2. writing_templates.json：组合骨架 struct 片段 / alts 残留
fp = os.path.join(DATA, 'writing_templates.json')
d = json.load(io.open(fp, encoding='utf-8'))
n = 0

def walk(o):
    global n
    if isinstance(o, dict):
        for k, v in list(o.items()):
            if isinstance(v, str):
                new = v
                for old, rep in RULES:
                    new = new.replace(old, rep)
                if new != v:
                    o[k] = new
                    n += 1
            else:
                walk(v)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            if isinstance(v, str):
                new = v
                for old, rep in RULES:
                    new = new.replace(old, rep)
                if new != v:
                    o[i] = new
                    n += 1
            else:
                walk(v)

walk(d)
# struct 片段：旧 takes/with 片段 -> 新占比词
for s in d['sections']:
    for sk in s.get('skeletons', []):
        st = sk.get('struct', [])
        if len(st) < 2:
            continue
        segs = st[1]
        for i, seg in enumerate(segs):
            if seg[0] == ' takes the lead at ':
                segs[i] = [' accounts for ', 'p']
            if seg[0] == ', followed by ':
                segs[i] = [', ', '']
                segs.insert(i + 2, [' is chosen by ', 'p'])
                # item2 + ', ' + item3 -> 'item2 is chosen by %2, item3 makes up %3'
        # 重建更稳：整句用新结构替换（仅当检测到旧片段特征）
        txt2 = ''.join(x[0] for x in segs)
        if 'accounts for' in txt2 and 'makes up' not in txt2 and '{{percent3}}' in txt2:
            segs[:] = [
                ['To be specific', 'trans'], [', ', ''], ['{{item1}}', 't'], [' accounts for ', 'p'],
                ['{{percent1}}', 'o'], [', ', ''], ['{{item2}}', 't'], [' is chosen by ', 'p'],
                ['{{percent2}}', 'o'], [', ', ''], ['{{item3}}', 't'], [' makes up ', 'p'],
                ['{{percent3}}', 'o'], [', while ', 'trans'], ['{{item4}}', 't'],
                [' comes last at ', 'p'], ['{{percent4}}', 'o'], ['.', ''],
            ]
            n += 1

if n:
    with io.open(fp, 'w', encoding='utf-8', newline='') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')
print('OK writing_templates.json 残留 %d 处' % n)

# 3. writing_apply_marks.json：逐句标注 span 里的旧词
fp = os.path.join(DATA, 'writing_apply_marks.json')
txt = io.open(fp, encoding='utf-8').read()
n = 0
for old, new in [('accounting for the largest share.', 'accounts for the largest share.'),
                 ('with ', ''), ('takes the lead at', 'accounts for')]:
    pass  # marks 需按结构改，单独处理见下
d = json.load(io.open(fp, encoding='utf-8'))
n = 0
def walk_marks(o):
    global n
    if isinstance(o, dict):
        for k, v in list(o.items()):
            if k == 'x' and isinstance(v, str):
                new = v
                if new == 'with ':
                    new = ''
                elif 'accounting for the largest share' in new:
                    new = new.replace('accounting for the largest share', 'accounts for p1')
                elif 'takes the lead at' in new:
                    new = new.replace('takes the lead at', 'accounts for')
                if new != v:
                    o[k] = new
                    n += 1
            else:
                walk_marks(v)
    elif isinstance(o, list):
        for v in o:
            walk_marks(v)
walk_marks(d)
if n:
    with io.open(fp, 'w', encoding='utf-8', newline='') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')
print('OK writing_apply_marks.json %d 处' % n)

# 4. 同步年份 json（真源 = writing_apply.json）
r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'sync_apply.py')],
                   cwd=ROOT, capture_output=True, text=True)
print('sync_apply:', r.stdout.strip()[-300:], r.stderr.strip()[-200:])
print('DONE')
