# -*- coding: utf-8 -*-
"""把 2.27 讲义第一段（背景提要 + 来信意图 + 公务身份 + 通知概况目的）定点写进 JSON。

真源 = tools/small_writing_extra.py 的 FUNC_CARDS[sw_func_p1]。
覆盖：三套场景骨架 + pool_groups 四类 + pool 全部条目（原 16 句保留，按 cat 重分组）。
不动 letters / banks / types / func_cards 其他卡；不重跑 build_small_writing.py。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from small_writing_extra import FUNC_CARDS  # noqa: E402

OUT = os.path.join(HERE, '..', 'pwa', 'data', 'small_writing.json')
src = next(c for c in FUNC_CARDS if c['id'] == 'sw_func_p1')
GROUPS = [g['name'] for g in src['pool_groups']]
assert GROUPS == ['背景提要', '来信意图', '公务身份句', '通知概况+目的'], GROUPS
assert len(src['pool']) >= 35, len(src['pool'])

with open(OUT, encoding='utf-8') as f:
    data = json.load(f)
card = next(c for c in data['func_cards'] if c['id'] == 'sw_func_p1')

changed = []
for key in ('subtitle', 'skeletons', 'pool_groups', 'pool'):
    if card.get(key) != src[key]:
        changed.append(key)
        card[key] = src[key]

# 校验：骨架三套两句（去称呼后按 . 切）、单句≤22词；弹药四类齐全、无 I am writing to / 旧衔接词
errs = []
SKIP = re.compile(r'^(Dear|Notice)')
def wc(s):
    return len(re.findall(r"[A-Za-z0-9'-]+", s))
if len(card['skeletons']) != 3:
    errs.append('场景骨架数 ' + str(len(card['skeletons'])))
for s in card['skeletons']:
    lines = [x.strip() for x in s['en'].split('\n')]
    body = [x for x in lines if not SKIP.match(x)]
    parts = [x.strip() for x in '. '.join(body).split('. ') if x.strip()]
    if len(parts) != 2:
        errs.append(s['name'] + ' 正文句数 ' + str(len(parts)))
    for p in parts:
        if wc(p) > 22:
            errs.append(s['name'] + ' 单句超22词 ' + str(wc(p)) + ' ' + p)
    toks = set(re.findall(r'\{\{(\w+)\}\}', s['en'])) | set(re.findall(r'\{\{(\w+)\}\}', s['cn']))
    if toks != set(s.get('def') or {}):
        errs.append(s['name'] + ' 骨架 def 不齐')
for it in card['pool']:
    if 'I am writing to' in it['en']:
        errs.append('弹药复活 I am writing to: ' + it['en'])
    if re.search(r'\b(First|To start with|To begin with)\b', it['en']):
        errs.append('弹药旧衔接词: ' + it['en'])
    if it['cat'] not in GROUPS:
        errs.append('弹药分组未知: ' + it['cat'])
if errs:
    raise SystemExit('校验失败:\n' + '\n'.join(errs))

text = json.dumps(data, ensure_ascii=False, indent=1)
with open(OUT, 'w', encoding='utf-8', newline='') as f:
    f.write(text.replace('\n', '\r\n') + '\r\n')

print('written:', OUT)
print('changed:', ', '.join(changed) if changed else 'already up to date')
print('checked: 骨架 3 套×2句≤22词 · 弹药 %d 句 / %d 类 · 无 I am writing to / 旧衔接词'
      % (len(card['pool']), len(GROUPS)))
