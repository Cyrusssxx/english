# -*- coding: utf-8 -*-
"""把小作文三段式功能句卡的骨架全部按统一标准写进 JSON。

真源 = tools/small_writing_extra.py 的 FUNC_CARDS（三段各 3~5 套骨架）。
统一标准：
  P1 = 称呼/标题 + 固定 2 句正文（问候或背景 + 来意）
  P2 = 3 组「衔接词动作句 + 效果句」= 6 句（含因果链、介绍说明）
  P3 = 固定 2 句正文 + 落款

日常改动不要重跑 build_small_writing.py（会带回旧写法）；本脚本定点写 JSON，幂等。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from small_writing_extra import FUNC_CARDS  # noqa: E402

OUT = os.path.join(HERE, '..', 'pwa', 'data', 'small_writing.json')
FIRST = 'One point worth noting is that'
MIDDLE = ('Equally importantly,', 'Beyond that,')
LAST = 'Finally,'
SKIP_LINE = re.compile(r'^(Dear|Notice$|Yours|The Student Union$|学生会$|Li Ming$)')


def prose_parts(en):
    """去掉称呼/标题/落款行，按 '. ' 切成句子。"""
    lines = [x.strip() for x in en.split('\n')]
    prose = [x for x in lines if x and not SKIP_LINE.match(x)]
    return [x.strip() for x in '. '.join(prose).split('. ') if x.strip()]


def word_count(s):
    return len(re.findall(r"[A-Za-z0-9'-]+", s))


def check(name, sk, n_sent):
    parts = prose_parts(sk['en'])
    assert len(parts) == n_sent, (name, sk['name'], '句数', len(parts), parts)
    assert all(word_count(p) <= 22 for p in parts), (name, sk['name'], '单句超 22 词', parts)
    en_tokens = set(re.findall(r'\{\{(\w+)\}\}', sk['en']))
    cn_tokens = set(re.findall(r'\{\{(\w+)\}\}', sk['cn']))
    assert en_tokens == cn_tokens == set(sk.get('def') or {}), (name, sk['name'], '占位符与 def 不一致')
    if name == 'sw_func_p2':
        assert parts[0].startswith(FIRST), (sk['name'], '第一衔接词', parts[0])
        assert parts[2].startswith(MIDDLE), (sk['name'], '第二衔接词', parts[2])
        assert parts[4].startswith(LAST), (sk['name'], '第三衔接词', parts[4])
    return parts


src_cards = {c['id']: {s['name']: s for s in c.get('skeletons') or []} for c in FUNC_CARDS}
for cid in ('sw_func_p1', 'sw_func_p2', 'sw_func_p3'):
    assert cid in src_cards and src_cards[cid], '真源缺卡: ' + cid

with open(OUT, encoding='utf-8') as f:
    data = json.load(f)

changed = []
for card in data['func_cards']:
    cid = card['id']
    if cid not in src_cards:
        continue
    skeletons = card.get('skeletons') or []
    assert skeletons, 'JSON 缺 skeletons: ' + cid
    n_sent = 6 if cid == 'sw_func_p2' else 2
    for sk in skeletons:
        t = src_cards[cid][sk['name']]
        want = (t.get('tip', ''), t['en'], t['cn'], t.get('def'))
        got = (sk.get('tip', ''), sk['en'], sk['cn'], sk.get('def'))
        if got != want:
            sk['tip'], sk['en'], sk['cn'], sk['def'] = t.get('tip', ''), t['en'], t['cn'], t.get('def')
            changed.append(cid + '/' + sk['name'])
        check(cid, sk, n_sent)

text = json.dumps(data, ensure_ascii=False, indent=1)
with open(OUT, 'w', encoding='utf-8', newline='') as f:
    f.write(text.replace('\n', '\r\n') + '\r\n')

print('written:', OUT)
print('changed:', ', '.join(changed) if changed else 'already up to date')
print('checked: P1 3套×2句 / P2 5套×6句 / P3 3套×2句 · 单句≤22词 · 占位符与 def 对齐')
