# -*- coding: utf-8 -*-
"""按固定句式重建 writing_apply_marks 细节句 spans（2026-12-16）

从 apply_en 提取 To be specific 句，按连接词切成 spans；保留原句拼接完全一致。
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'pwa', 'data')
AP = os.path.join(DATA, 'writing_apply.json')
MK = os.path.join(DATA, 'writing_apply_marks.json')

ap = json.load(io.open(AP, encoding='utf-8'))
mk = json.load(io.open(MK, encoding='utf-8'))

FIXED_KP = ('To be specific, {{item1}} takes the lead, accounting for {{percent1}}, '
            'followed by {{item2}} and {{item3}} chosen by {{percent2}} and {{percent3}} respectively, '
            'while {{item4}} comes last, making up {{percent4}}.')

# span 切分：按固定句式的语义块
RE_SPLIT = re.compile(
    r'(To be specific, )'
    r'(.+?)( takes the lead, accounting for )'
    r'([\d.]+%, )'
    r'(followed by )'
    r'(.+?)( chosen by )'
    r'([\d.]+%)( and [\d.]+% respectively, while |, while )'
    r'(.+?)( comes? last, making up )'
    r'([\d.]+%\.)'
)

hits = 0
for y, obj in mk.items():
    if y not in ap or not isinstance(obj, dict):
        continue
    en = ap[y].get('apply_en', '')
    # 小数含点，不能用 [^.]*?；用 tempered dot 或锚定 making up
    m = re.search(r'To be specific,(?:(?!\.\s).)*?making up [\d.]+%\.', en.replace('\n', ' '))
    if not m:
        continue
    detail = m.group(0)
    # key_phrases 固定
    for kp in obj.get('key_phrases', []):
        if isinstance(kp, dict) and 'en' in kp and kp['en'].startswith('To be specific'):
            kp['en'] = FIXED_KP
    # 找 para0 sents 中对应句
    for para in obj.get('paras', []):
        for sent in para.get('sents', []):
            joined = ''.join(sp.get('x', '') for sp in sent.get('spans', []))
            if 'To be specific' not in joined:
                continue
            # 从 apply_en 取完整句（含末尾句号），重建 spans
            r = RE_SPLIT.match(detail)
            if r:
                sent['spans'] = [{'x': g, 'k': None} for g in r.groups()]
                assert ''.join(sp['x'] for sp in sent['spans']) == detail, (y, '拼接不一致')
            else:
                # 三项图 / 其它变体：按关键词粗切，保证拼接一致
                parts = re.split(r'(To be specific, | takes the lead, accounting for |, followed by | chosen by |, while | comes? last, making up )', detail)
                parts = [p for p in parts if p]
                sent['spans'] = [{'x': p, 'k': None} for p in parts]
                assert ''.join(sp['x'] for sp in sent['spans']) == detail, (y, '拼接不一致-粗切')
            hits += 1

with io.open(MK, 'w', encoding='utf-8', newline='') as f:
    json.dump(mk, f, ensure_ascii=False, indent=1)
    f.write('\n')
print('marks rebuilt:', hits)
for y in ['2015', '2012']:
    print(y, ''.join(sp.get('x', '') for sp in mk[y]['paras'][0]['sents'][1]['spans'])[:200])
