# -*- coding: utf-8 -*-
"""补三套「主动写信」骨架：邀请信 / 推荐信 / 询问信，p1+p2+p3 同名配套。

全部追加在原有骨架之后（前三套顺序不变，旧测试断言零位移）。
真源 = tools/small_writing_extra.py 的 FUNC_CARDS；本脚本同步 JSON。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from small_writing_extra import FUNC_CARDS  # noqa: E402

OUT = os.path.join(HERE, '..', 'pwa', 'data', 'small_writing.json')
OUT = os.path.join(HERE, '..', 'pwa', 'data', 'small_writing.json').replace('\\pwa\\', '\\pwa\\')

NAMES = ['邀请信', '推荐信', '询问信']
# 真源优先：从 FUNC_CARDS 读取后三套，避免脚本与真源两份内容漂移
NEW = {}
for _cid in ('sw_func_p1', 'sw_func_p2', 'sw_func_p3'):
    _card = next(c for c in FUNC_CARDS if c['id'] == _cid)
    _names = [s['name'] for s in _card['skeletons']]
    assert _names[:3] == ['建议信', '通知邀请', '倡议书'], (_cid, _names[:3])
    NEW[_cid] = [x for x in _card['skeletons'] if x['name'] in NAMES]
    assert [x['name'] for x in NEW[_cid]] == NAMES, (_cid, _names)
NAMES = ['邀请信', '推荐信', '询问信']


def wc(s):
    return len(re.findall(r"[A-Za-z0-9'-]+", s))


with open(OUT, encoding='utf-8') as f:
    data = json.load(f)

changed = []
for cid, add in NEW.items():
    card = next(c for c in data['func_cards'] if c['id'] == cid)
    have = {s['name'] for s in card['skeletons']}
    todo = [s for s in add if s['name'] not in have]
    if todo:
        card['skeletons'].extend(todo)
        changed.append(cid + '+' + str(len(todo)))
    # 前三套顺序不变
    names = [s['name'] for s in card['skeletons']]
    assert names[:3] == ['建议信', '通知邀请', '倡议书'], (cid, names[:3])
    assert [n for n in names if n in NAMES] == NAMES, (cid, names)
    # 单句 <= 22 词、中英占位符对齐
    for s in card['skeletons']:
        lines = [x.strip() for x in s['en'].split('\n')]
        prose = [x for x in lines if x and not re.match(r'^(Dear|Notice|Yours|Li Ming|The Student)', x)]
        parts = [x.strip() for x in '. '.join(prose).split('. ') if x.strip()]
        for p in parts:
            assert wc(p) <= 22, (cid, s['name'], wc(p), p)
        toks = set(re.findall(r'\{\{(\w+)\}\}', s['en'])) | set(re.findall(r'\{\{(\w+)\}\}', s['cn']))
        assert toks == set((s.get('def') or {}).keys()), (cid, s['name'], toks ^ set(s.get('def') or {}))

# 三段同名骨架可拼装
p1 = next(c for c in data['func_cards'] if c['id'] == 'sw_func_p1')
p2 = next(c for c in data['func_cards'] if c['id'] == 'sw_func_p2')
p3 = next(c for c in data['func_cards'] if c['id'] == 'sw_func_p3')
for nm in NAMES:
    assert all(any(s['name'] == nm for s in c['skeletons']) for c in (p1, p2, p3)), nm

text = json.dumps(data, ensure_ascii=False, indent=1)
with open(OUT, 'w', encoding='utf-8', newline='') as f:
    f.write(text.replace('\n', '\r\n') + '\r\n')

print('written:', OUT)
print('changed:', ', '.join(changed) if changed else 'already up to date')
print('checked: 三段各 +3 套主动信骨架，前三套零位移，单句≤22词，中英占位符对齐')
