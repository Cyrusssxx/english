# -*- coding: utf-8 -*-
"""把 p1 三套骨架的意图部分换成 {{intent}} 芯片，前后文字连成完整一句。

真源 = tools/small_writing_extra.py 的 FUNC_CARDS[sw_func_p1].skeletons。
只同步 skeletons，不动 pool / pool_groups / letters / banks / types。
不重跑 build_small_writing.py。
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
SKIP = re.compile(r'^(Dear|Notice)')


def wc(s):
    return len(re.findall(r"[A-Za-z0-9'-]+", s))


with open(OUT, encoding='utf-8') as f:
    data = json.load(f)
card = next(c for c in data['func_cards'] if c['id'] == 'sw_func_p1')

changed = []
if card.get('skeletons') != src['skeletons']:
    changed.append('skeletons')
    card['skeletons'] = src['skeletons']

errs = []
sks = card['skeletons']
if len(sks) != 3:
    errs.append('骨架数 ' + str(len(sks)))
for s in sks:
    # 中英两句都必须带 intent 芯片，且芯片前后都有文字（不是单独一句）
    for lang in ('en', 'cn'):
        text = s[lang]
        if '{{intent}}' not in text:
            errs.append(s['name'] + ' ' + lang + ' 缺 intent 芯片')
        else:
            m = re.search(r'(.+?)\{\{intent\}\}(.+)', text)
            if not m or not m.group(1).strip() or not m.group(2).strip():
                errs.append(s['name'] + ' ' + lang + ' 芯片前后未接上')
    # 单句 <= 22 词（按模板 token 计）
    lines = [x.strip() for x in s['en'].split('\n')]
    body = [x for x in lines if not SKIP.match(x)]
    parts = [x.strip() for x in '. '.join(body).split('. ') if x.strip()]
    if len(parts) != 2:
        errs.append(s['name'] + ' 正文句数 ' + str(len(parts)))
    for p in parts:
        if wc(p) > 22:
            errs.append(s['name'] + ' 单句超22词 ' + str(wc(p)))
    toks = set(re.findall(r'\{\{(\w+)\}\}', s['en'])) | set(re.findall(r'\{\{(\w+)\}\}', s['cn']))
    if toks != set(s.get('def') or {}):
        errs.append(s['name'] + ' 占位符与 def 不齐: ' + str(toks ^ set(s.get('def') or {})))
    if 'intent' not in (s.get('def') or {}):
        errs.append(s['name'] + ' 缺 intent 默认词')
if errs:
    raise SystemExit('校验失败:\n' + '\n'.join(errs))

text = json.dumps(data, ensure_ascii=False, indent=1)
with open(OUT, 'w', encoding='utf-8', newline='') as f:
    f.write(text.replace('\n', '\r\n') + '\r\n')

print('written:', OUT)
print('changed:', ', '.join(changed) if changed else 'already up to date')
print('checked: 3 套骨架 intent 芯片前后接句 · 各 2 句≤22词 · 占位符 def 齐')
