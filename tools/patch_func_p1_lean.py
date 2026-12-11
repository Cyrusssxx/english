# -*- coding: utf-8 -*-
"""2026-12-11：第一段弹药池精简（用户拍板：46 句太多，常用信型放前，单词差异做替换，缩减类型）。
- 46 句 → 14 句可见；其余 hidden（不删句、不动数组索引，老高亮零位移）。
- 4 类 → 2 类：先背 · 常用信型 / 备用 · 公务通知。
- 12 条只差一个动词的意图句 → 1 条万能意图句 {{intent}}，点芯片替换（SW_FILL_WORDS.intent）。
- 排序用 rank 字段，前端按 rank 渲染，不改数组顺序。
幂等；断言齐全。"""
import json, io, sys

P = r"D:/ai code/english-reading/pwa/data/small_writing.json"

G1 = '先背 · 常用信型'
G2 = '备用 · 公务通知'

GROUPS = [
    {'name': G1, 'desc': '按考试频率排：建议 → 通知邀请 → 介绍推荐 → 询问 → 回复；点意图芯片可瞬时换词'},
    {'name': G2, 'desc': '公务信补身份，通知补概况+目的；低频信型直接用第一组万能意图句换词'},
]

# 可见句：索引 → (cat, rank, tag 覆盖可选)
VISIBLE = {
    6:  (G1, 2, None),        # 建议信背景+建议
    14: (G1, 3, None),        # 通知邀请
    8:  (G1, 4, None),        # 介绍+邀请
    9:  (G1, 5, None),        # 推荐
    11: (G1, 6, None),        # 询问回信
    12: (G1, 7, None),        # 给机构建议
    10: (G1, 8, None),        # 取消+解释
    15: (G1, 9, None),        # 接受邀请
    16: (G1, 10, None),       # 积极背景
    36: (G2, 11, None),       # 学生身份
    39: (G2, 12, None),       # 学生会身份
    40: (G2, 13, None),       # 通知概况
    43: (G2, 14, None),       # 通知目的
}

MASTER_EN = 'I would like to {{intent}}.'
MASTER_CN = '我想{{intent}}。'

with io.open(P, encoding='utf-8') as f:
    raw = f.read()
d = json.loads(raw)
card = next(c for c in d['func_cards'] if c['id'] == 'sw_func_p1')
pool = card['pool']

# 已有万能句 → 幂等退出（须放在原始结构断言之前）
if any(x['en'].strip() == MASTER_EN for x in pool):
    vis = [x for x in pool if not x.get('hidden')]
    assert len(vis) == 14, len(vis)
    assert [g['name'] for g in card['pool_groups']] == [G1, G2]
    assert sum(1 for x in pool if x.get('hidden')) == 33
    master = next(x for x in pool if x['en'].strip() == MASTER_EN)
    want_def = {'intent': {'en': 'offer some practical suggestions on the project',
                           'cn': '就该项目提出几点实用建议'}}
    if master.get('def') != want_def:
        master['def'] = want_def
        out2 = json.dumps(d, ensure_ascii=False, indent=1).replace('\n', '\r\n') + '\r\n'
        with io.open(P, 'w', encoding='utf-8', newline='') as f:
            f.write(out2)
        print('PATCHED master default intent')
    print('IDEMPOTENT: 14 visible / 2 groups / intent master present')
    sys.exit(0)

assert len(pool) == 46, len(pool)
assert [g['name'] for g in card['pool_groups']] == ['背景提要', '来信意图', '公务身份句', '通知概况+目的']

# 锚点句必须存在，防误改其它数据
for i, prefix in [(6, 'I was delighted to hear'), (14, 'Our university is going to hold'),
                  (8, 'Since you mentioned your interest'), (9, "As you mentioned your interest"),
                  (11, 'In response to your inquiry'), (12, 'I recently came across an announcement'),
                  (10, 'I have been looking forward'), (15, 'Thank you for inviting me'),
                  (16, 'Thanks for your email'), (36, 'I am an undergraduate'),
                  (39, "On behalf of the Students' Union"), (40, 'We are pleased to announce'),
                  (43, 'This notice serves the purpose')]:
    assert pool[i]['en'].startswith(prefix), (i, pool[i]['en'])

# 先全部隐藏，再放可见句（数字索引不动）
for x in pool:
    x['hidden'] = True
for idx, (cat, rank, tag) in VISIBLE.items():
    it = pool[idx]
    it['hidden'] = False
    it['cat'] = cat
    it['rank'] = rank
    if tag:
        it['tag'] = tag

# 追加万能意图句（索引 46，追加不改老索引）
master = {
    'en': 'I would like to {{intent}}.',
    'cn': '我想{{intent}}。',
    'tag': '万能意图',
    'cat': G1,
    'rank': 1,
    'freq': 3,
    'def': {'intent': {'en': 'offer some practical suggestions on the project',
                       'cn': '就该项目提出几点实用建议'}},
}
assert all(x['en'].strip() != master['en'] for x in pool), 'master already exists unexpectedly'
pool.append(master)


card = next(c for c in json.loads(json.dumps(d))['func_cards'] if c['id'] == 'sw_func_p1')
idx = next(i for i, c in enumerate(d['func_cards']) if c['id'] == 'sw_func_p1')
d['func_cards'][idx]['pool_groups'] = GROUPS

# 断言：可见数、分组、rank 唯一、无禁用句
card = d['func_cards'][idx]
vis = [x for x in card['pool'] if not x.get('hidden')]
assert len(vis) == 14, len(vis)
assert len([x for x in vis if x['cat'] == G1]) == 10
assert len([x for x in vis if x['cat'] == G2]) == 4
assert len({x['rank'] for x in vis}) == 14, 'rank 不唯一'
assert all(x['en'].find('{{intent}}') < 0 for x in vis if x['en'].strip() != MASTER_EN)
assert not any('I am writing to' in x['en'] for x in vis)
assert len(card['pool']) == 47
assert sum(1 for x in card['pool'] if x.get('hidden')) == 33
assert len([x for x in vis if '{{intent}}' in x['en']]) == 1

out = json.dumps(d, ensure_ascii=False, indent=1).replace('\n', '\r\n') + '\r\n'
with io.open(P, 'w', encoding='utf-8', newline='') as f:
    f.write(out)
print('POOL: visible=%d hidden=%d groups=%d' % (len(vis), 33, len(GROUPS)))
