# -*- coding: utf-8 -*-
"""把「小作文 · 第二段（主体）」功能句卡的场景骨架改成「动作句 + 效果句」。

真源 = tools/small_writing_extra.py 的 FUNC_CARDS[sw_func_p2].skeletons。
日常改动不要重跑 build_small_writing.py（会带回旧写法）；本脚本定点写 JSON。

覆盖 3 套有衔接词的骨架：建议信 / 通知邀请 / 倡议书。
因果链骨架自带 so that / This way 效果；介绍说明是无衔接词的单句式介绍，不动。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from small_writing_extra import FUNC_CARDS  # noqa: E402

OUT = os.path.join(HERE, '..', 'pwa', 'data', 'small_writing.json')
TARGETS = ('建议信', '通知邀请', '倡议书')
FIRST = 'One point worth noting is that'

# 真源骨架按名字索引
src = {s['name']: s for c in FUNC_CARDS if c['id'] == 'sw_func_p2' for s in c['skeletons']}
for name in TARGETS:
    assert name in src, '真源缺骨架: ' + name

with open(OUT, encoding='utf-8') as f:
    data = json.load(f)

card = next(c for c in data['func_cards'] if c['id'] == 'sw_func_p2')
skeletons = card['skeletons']
names = [s['name'] for s in skeletons]
for name in TARGETS:
    assert name in names, 'JSON 缺骨架: ' + name

changed = []
for s in skeletons:
    if s['name'] not in TARGETS:
        continue
    t = src[s['name']]
    if (s.get('en'), s.get('cn'), s.get('def'), s.get('tip')) != (t['en'], t['cn'], t['def'], t.get('tip')):
        s['tip'] = t.get('tip', s.get('tip', ''))
        s['en'] = t['en']
        s['cn'] = t['cn']
        s['def'] = t['def']
        changed.append(s['name'])

# 结构校验：三套骨架都是 3 组「衔接词动作句 + 效果句」= 6 句；单句 ≤22 词；占位符与 def 对齐
for s in skeletons:
    if s['name'] not in TARGETS:
        continue
    parts = [x.strip() for x in s['en'].split('. ') if x.strip()]
    assert len(parts) == 6, (s['name'], '句数', len(parts), parts)
    assert parts[0].startswith(FIRST), (s['name'], '第一衔接词', parts[0])
    assert parts[2].startswith(('Equally importantly,', 'Beyond that,')), (s['name'], '第二衔接词', parts[2])
    assert parts[4].startswith('Finally,'), (s['name'], '第三衔接词', parts[4])
    for p in parts:
        n = len(re.findall(r"[A-Za-z0-9'-]+", p))
        assert n <= 22, (s['name'], '单句超 22 词', n, p)
    en_tokens = set(re.findall(r'\{\{(\w+)\}\}', s['en']))
    cn_tokens = set(re.findall(r'\{\{(\w+)\}\}', s['cn']))
    assert en_tokens == cn_tokens == set(s['def']), (s['name'], en_tokens, cn_tokens, set(s['def']))

text = json.dumps(data, ensure_ascii=False, indent=1)
with open(OUT, 'w', encoding='utf-8', newline='') as f:
    f.write(text.replace('\n', '\r\n') + '\r\n')

print('written:', OUT)
print('changed:', ', '.join(changed) if changed else 'already up to date')
print('checked:', '/'.join(TARGETS), '= 6 句/套 · 单句≤22词 · 占位符与 def 对齐')
