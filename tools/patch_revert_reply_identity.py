#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""撤回 NO41 / NO23 的身份句：二者是回信（接受邀请 / 再次来信），
讲义口径「被动写信（回复信）第一段＝展信佳＋来意」，不补身份。
真实公务信函（主动写给不认识者）NO39 / NO45 / NO40 保留身份句。
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'pwa', 'data', 'yati.json')
ID_EN_1 = 'I am a student in the English Department at our university.'

with open(DATA, 'rb') as f:
    raw = f.read()
NL = '\r\n' if b'\r\n' in raw else '\n'
with io.open(DATA, encoding='utf-8') as f:
    d = json.load(f)
G = [g for g in d['groups'] if g['name'] == '小作文'][0]
BY = {it['no']: it for it in G['items']}

# NO41：删除插入的身份句，b1.v 去掉其前缀
it = BY[41]
b = it['blocks'][1]
assert b['sents'][0]['en'] == ID_EN_1, 'NO41 首句非插入的身份句'
assert b['v'].startswith(ID_EN_1 + ' '), 'NO41 v 前缀不符'
b['sents'].pop(0)
b['v'] = b['v'][len(ID_EN_1) + 1:]

# NO23：身份句还原为「展信佳」
it = BY[23]
b = it['blocks'][1]
s0 = b['sents'][0]
assert s0['en'] == ID_EN_1, 'NO23 首句非身份句'
s0['en'] = 'It is a great pleasure to hear from you again.'
s0['cn'] = '再次收到你的来信，非常高兴。'
assert b['v'].startswith(ID_EN_1 + ' ')
b['v'] = 'It is a great pleasure to hear from you again. ' + b['v'][len(ID_EN_1) + 1:]

for no in (41, 23):
    wc = len(re.findall(r"[A-Za-z][A-Za-z'-]*", ' '.join(x['v'] for x in BY[no]['blocks'])))
    print('NO%-3d 词数 %d' % (no, wc))
    assert 85 <= wc <= 140

out = json.dumps(d, ensure_ascii=False, indent=1).replace('\n', NL)
with io.open(DATA, 'w', encoding='utf-8', newline='') as f:
    f.write(out)
print('已写盘（撤回 NO41 / NO23 身份句）')
