#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""定点修正押题小作文范文格式（2026-12-14）。

依据用户两张讲义截图：
  1) 通知格式：Notice（居中标题）→ 正文 → 署名（右下）→ 日期（右下最末）。
     NO48 / NO25 原把日期放在开头第 2 行，改为署名后。
  2) 公务信函：写给不认识的人（教授 / 机构 / Sir or Madam）必须补一句身份。
     NO39 / NO41 / NO23 / NO45 / NO40 补；NO24 已有身份，不动。
     不重新引入 `I am writing to`（项目已清理）。

只改 pwa/data/yati.json；全断言通过才写盘。改后依次跑：
  sync_yati_orig_from_data.py → build_yati_template.py → DOM 回归 → build_sw.py
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'pwa', 'data', 'yati.json')

ID_EN_1 = 'I am a student in the English Department at our university.'
ID_CN_1 = '我是我校英语系的一名学生。'
ID_EN_2 = 'I am a student at this university.'
ID_CN_2 = '我是本校的一名学生。'
ID_EN_3 = 'I am a student and a regular visitor to the school reading room.'
ID_CN_3 = '我是本校学生，也是自习室的常客。'

with open(DATA, 'rb') as f:
    raw = f.read()
NL = '\r\n' if b'\r\n' in raw else '\n'
with io.open(DATA, encoding='utf-8') as f:
    d = json.load(f)

SMALL = [g for g in d['groups'] if g['name'] == '小作文']
assert len(SMALL) == 1, '小作文分组数异常: %d' % len(SMALL)
BY_NO = {it['no']: it for it in SMALL[0]['items']}


def sent_of(bi, si):
    return BY_NO[_cur_no]['blocks'][bi]['sents'][si]


def replace_s0(no, old_en, new_en, new_cn):
    """替换 b1.sents[0] 的 en/cn，并同步 b1.v 开头。全断言后才改。"""
    global _cur_no
    _cur_no = no
    it = BY_NO[no]
    b = it['blocks'][1]
    s0 = b['sents'][0]
    assert s0['en'] == old_en, 'NO%d s0 不符: %s' % (no, s0['en'][:70])
    assert b['v'].startswith(old_en + ' '), 'NO%d b1.v 前缀不符' % no
    new_v = new_en + ' ' + b['v'][len(old_en) + 1:]
    return it, b, s0, new_v


# ── 先收集所有改动到临时结构，全部断言通过后再写盘 ──
changes = []

# NO39：替换问候句为身份句（swap 前缀在 s1，不动）
it, b, s0, nv = replace_s0(39, 'I hope this message finds you well.', ID_EN_1, ID_CN_1)
changes.append((s0, 'en', ID_EN_1)); changes.append((s0, 'cn', ID_CN_1))
changes.append((b, 'v', nv))

# NO41：在 s0 前插入身份句（swap 前缀在 I am delighted…，插入后仍唯一命中）
it = BY_NO[41]
b = it['blocks'][1]
assert b['sents'][0]['en'].startswith('I am delighted to accept your invitation to give a talk')
assert b['v'].startswith('I am delighted to accept your invitation to give a talk')
b['sents'].insert(0, {'en': ID_EN_1, 'cn': ID_CN_1})
b['v'] = ID_EN_1 + ' ' + b['v']

# NO23：替换 `It is a great pleasure…` 为身份句（非 swap 前缀）
it, b, s0, nv = replace_s0(23, 'It is a great pleasure to hear from you again.', ID_EN_1, ID_CN_1)
changes.append((s0, 'en', ID_EN_1)); changes.append((s0, 'cn', ID_CN_1))
changes.append((b, 'v', nv))

# NO45：替换问候句为身份句（swap 前缀在 s1）
it, b, s0, nv = replace_s0(45, 'I hope this message finds you well.', ID_EN_2, ID_CN_2)
changes.append((s0, 'en', ID_EN_2)); changes.append((s0, 'cn', ID_CN_2))
changes.append((b, 'v', nv))

# NO40：把 `a regular visitor` 句补成明确学生身份（swap 前缀在 s1）
it, b, s0, nv = replace_s0(40, 'I am a regular visitor to the school reading room.', ID_EN_3, ID_CN_3)
changes.append((s0, 'en', ID_EN_3)); changes.append((s0, 'cn', ID_CN_3))
changes.append((b, 'v', nv))

# 应用延迟替换（NO41 已即时改；其余在 changes 里）
for obj, key, val in changes:
    old = obj.get(key)
    obj[key] = val
    assert obj.get(key) == val and old != val, '替换未生效'

# ── 通知块重排：Notice → 正文 → 署名 → 日期 ──
def reorder_notice(no, date_en, sign_en):
    it = BY_NO[no]
    bs = it['blocks']
    assert len(bs) == 6, 'NO%d 块数异常: %d' % (no, len(bs))
    assert bs[0]['v'] == 'Notice', 'NO%d 首块非 Notice' % no
    assert bs[1]['v'] == date_en, 'NO%d 日期块不符: %s' % (no, bs[1]['v'])
    assert bs[-1]['v'] == sign_en, 'NO%d 署名块不符: %s' % (no, bs[-1]['v'])
    new_bs = [bs[0]] + bs[2:-1] + [bs[-1], bs[1]]
    new_bs[0] = dict(new_bs[0]); new_bs[0]['k'] = 'h'      # Notice 居中标题
    new_bs[-2] = dict(new_bs[-2]); new_bs[-2]['k'] = 'sign'  # 署名右下
    new_bs[-1] = dict(new_bs[-1]); new_bs[-1]['k'] = 'sign'  # 日期右下最末
    it['blocks'] = new_bs
    return it


reorder_notice(48, 'December 1, 2026', 'International Student Office')
reorder_notice(25, 'November 20, 2026', 'Cultural and Tourism Association')

# ── 词数软上限 140（build 脚本硬断言）──
for no in (39, 41, 23, 45, 40, 48, 25):
    it = BY_NO[no]
    wc = len(re.findall(r"[A-Za-z][A-Za-z'-]*", ' '.join(b['v'] for b in it['blocks'])))
    print('NO%-3d 词数 %d' % (no, wc))
    assert 85 <= wc <= 140, 'NO%d 词数越界: %d' % (no, wc)

out = json.dumps(d, ensure_ascii=False, indent=1).replace('\n', NL)
with io.open(DATA, 'w', encoding='utf-8', newline='') as f:
    f.write(out)
print('已写盘 %s' % DATA)
