# -*- coding: utf-8 -*-
"""2026-12-11 句池查重收口：隐藏 func pool 内两处近义重复（保留信息量更大的一句）。
- sw_func_p2 「Its popularity reflects the value people place on {{value}}.」
  与 #9 「These customs reflect the value people place on {{value1..3}}.」 同框架同义 → 藏 #11，留三槽位版。
- sw_func_p3 「I hope you will find these suggestions useful / helpful.」
  与 「I hope you find these suggestions practical and easy to follow.」 同义 → 藏斜杠版，留具体版。
幂等；hidden 只过滤检索页，不删句，数字索引不动。"""
import json, io, sys

P = r"D:/ai code/english-reading/pwa/data/small_writing.json"

HIDE = {
    'sw_func_p2': 'Its popularity reflects the value people place on {{value}}.',
    'sw_func_p3': 'I hope you will find these suggestions useful / helpful.',
}
# 同组保留句，断言必须仍然可见
KEEP = {
    'sw_func_p2': 'These customs reflect the value people place on {{value1}}, {{value2}} and {{value3}}.',
    'sw_func_p3': 'I hope you find these suggestions practical and easy to follow.',
}

with io.open(P, encoding='utf-8') as f:
    raw = f.read()
d = json.loads(raw)

changed = []
for c in d['func_cards']:
    for i, it in enumerate(c.get('pool') or []):
        if c['id'] in HIDE and it['en'].strip() == HIDE[c['id']]:
            if not it.get('hidden'):
                it['hidden'] = True
                changed.append((c['id'], i))
for cid, en in KEEP.items():
    card = next(c for c in d['func_cards'] if c['id'] == cid)
    assert any(x['en'].strip() == en and not x.get('hidden') for x in card['pool']), (cid, '保留句丢失或被藏')

if not changed:
    print('IDEMPOTENT: nothing to hide')
    sys.exit(0)

# 1 空格缩进 + CRLF，与既有数据一致
out = json.dumps(d, ensure_ascii=False, indent=1).replace('\n', '\r\n') + '\r\n'
with io.open(P, 'w', encoding='utf-8', newline='') as f:
    f.write(out)
print('HIDDEN:', changed)
