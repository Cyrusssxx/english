# -*- coding: utf-8 -*-
"""押题范文数据生成器（26 篇：大作文 18 + 小作文 8）。

规则（用户 2026-11-20 三次修订后定稿）：
  · 范文内容回退为 ai归来版范文.pdf 的原始英文（1fd2a10 版本），
    不再用模板句池按 tag 硬套——用户反馈机制句「太僵硬、套不进其他作文」。
  · 逐句中文来自 tools/yati_orig_cn.py，英文分句骨架来自 tools/yati_orig_en.json。
  · 「整句可替换」真源 tools/yati_swaps.py：按英文句首前缀定位，注入 sents[].swap，
    供押题页悬停显示「更贴本篇的替换句」。前缀必须唯一命中，否则报错。
  · 保留呈现字段：title / en / notes / img / words 与分组、顺序不变。
  · 前端功能保留：词可点查释义、数字金底、逐句点开中文、整篇中文对照、
    图片不新标签打开——这些都由 yati.js / style.css 负责，不在本文件。

真源：tools/yati_orig_en.json + tools/yati_orig_cn.py + 现有 yati.json 的呈现字段。
数据只由本文件生成为 pwa/data/yati.json，不要手改 JSON。
幂等：重复运行得到相同结果。

用法：python tools/build_yati_template.py
"""
import json, os, io, re, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PWA = os.path.join(ROOT, 'pwa')
YATI = os.path.join(PWA, 'data', 'yati.json')
EN_FILE = os.path.join(ROOT, 'tools', 'yati_orig_en.json')
CN_FILE = os.path.join(ROOT, 'tools', 'yati_orig_cn.py')
SWAP_FILE = os.path.join(ROOT, 'tools', 'yati_swaps.py')

with io.open(EN_FILE, encoding='utf-8') as f:
    ORIG = json.load(f)
_spec = importlib.util.spec_from_file_location('yati_orig_cn', CN_FILE)
CN_MOD = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(CN_MOD)
CN = CN_MOD.CN
_spec2 = importlib.util.spec_from_file_location('yati_swaps', SWAP_FILE)
SW_MOD = importlib.util.module_from_spec(_spec2); _spec2.loader.exec_module(SW_MOD)
SWAPS = SW_MOD.SWAPS
THINK_FILE = os.path.join(ROOT, 'tools', 'yati_thinking.py')
_spec3 = importlib.util.spec_from_file_location('yati_thinking', THINK_FILE)
TH_MOD = importlib.util.module_from_spec(_spec3); _spec3.loader.exec_module(TH_MOD)
THINK, HIDDEN_TOPIC = TH_MOD.THINKING, TH_MOD.HIDDEN_TOPIC

# ── 分组排版（用户 2026-11-30 最终定：恢复原题型 6 组，组内按真题概率排序）──
# 小作文题号集合：NO32 是大作文之后补的小作文，NO31 是大作文，不能用 no>=19 连续区间判定。
SMALL_NOS = {19, 20, 21, 22, 23, 24, 25, 26, 32, 39, 40, 41, 42, 45, 46, 47, 48, 49, 50}
# 题型分组决定「排在哪组」；下面 LEVEL_ORDER 决定「组内先后」（越前越该先背）。
TYPE_GROUPS = [
    ('t0', '单图表',   [6, 7, 8, 9, 10, 31, 34, 35, 36, 37, 43]),
    ('t1', '小作文',   [19, 20, 21, 22, 23, 24, 25, 26, 32, 39, 40, 41, 42, 45, 46, 47, 48, 49, 50]),
    ('t2', '图画+图表', [11, 12, 13, 27, 29, 30]),
    ('t3', '双图表',   [14, 15, 28, 38, 44]),
    ('t4', '单图画',   [1, 2, 3, 4, 5]),
    ('t5', '双图画',   [16, 17, 18]),
]
# 小作文信函类型（用户 2026-12-10 定）：与 small_writing.json 的 TYPE_ORDER 对齐，
# 供押题页卡片显示类型徽章；冗余字段，由本脚本按题号注入，幂等。
SMALL_LETTER_TYPE = {
    39: ('intro', '介绍信'), 19: ('intro', '介绍信'), 49: ('intro', '介绍信'),
    32: ('advice', '建议信'), 20: ('advice', '建议信'), 21: ('advice', '建议信'),
    45: ('advice', '建议信'), 47: ('advice', '建议信'),
    48: ('notice', '通知'), 25: ('notice', '通知'),
    41: ('invite', '邀请信'), 46: ('invite', '邀请信'),
    42: ('inquire', '询问·征求意见'), 50: ('inquire', '询问·征求意见'),
    23: ('thanks', '感谢信'),
    22: ('apology', '道歉信'),
    40: ('complaint', '投诉信'),
    24: ('application', '申请信'), 26: ('minutes', '会议纪要'),
}
# 按 17 年英一英二真题规律排的优先级，S→A→B→C→X；组内同档保持这里的相对顺序。
LEVEL_ORDER = [
    # 大作文 S/A 档（英二未考热点 + 运动健康持续主线 21/23/26 三考）
    43, 44, 29, 27, 36, 34, 38, 31, 10, 6, 8, 37, 35,
    # 小作文按信函类型优先级（用户 2026-12-10 定，与整信背诵 TYPE_ORDER 一致）：
    # 介绍 → 建议 → 通知 → 邀请 → 询问 → 回复/观点 → 其余低频（感谢/祝贺/道歉/投诉/申请/纪要）。
    # 同类型内保持原 LEVEL_ORDER 相对顺序（越靠前越该先背）。
    39, 19, 49,             # 介绍信：39 英语角、19 朋辈指导、49 介绍京剧
    32, 20, 21, 45, 47,     # 建议信：32 时间管理、20 演讲安排、21 工具推荐、45 食堂菜单、47 采访建议
    48, 25,                 # 通知：48 地图纠错、25 志愿者招募
    41, 46,                 # 邀请信：41 文化节、46 自行车维修演示
    42, 50,                 # 询问/征求意见：42 徒步计划、50 乡村志愿服务
    23,                     # 回复/观点（感谢+邀请）：23 海外学习帮助
    22, 40,                 # 道歉（22）/投诉（40）
    24, 26,                 # 低频补空白：申请信（24）/会议纪要（26）
    # 大作文 B 档（一次性题材撞车）
    7, 9, 30, 14, 28,
    11, 12, 13,             # C：图画+图表，图画句跳过、数据段可套用
    1, 2, 3, 4, 5, 16, 17, 18, # X：英二零图画题型
    15,                     # 冰激凌线上线下：消费零售 2015/18/22 三次考过，一看就不会考
]
_RANK = {n: i for i, n in enumerate(LEVEL_ORDER)}

with io.open(YATI, encoding='utf-8') as f:
    Y = json.load(f)

# ── 按题型+组内优先级重建分组（幂等：每次从同一批 items 重排，不依赖运行前的分组）──
_item_by_no = {it['no']: it for g in Y['groups'] for it in g['items']}
_want_nos = [n for _gid, _nm, nos in TYPE_GROUPS for n in nos]
if (set(_item_by_no) != set(_want_nos) or len(_want_nos) != len(set(_want_nos))
        or set(_want_nos) != set(_RANK)):
    raise SystemExit('题型分组/优先级题号不齐或重复: data=%d want=%d rank=%d'
                     % (len(_item_by_no), len(_want_nos), len(_RANK)))
Y['groups'] = [
    {'id': gid, 'name': name, 'type': name,
     'items': [_item_by_no[n] for n in sorted(nos, key=lambda x: _RANK[x])]}
    for gid, name, nos in TYPE_GROUPS
]
# 小作文类型徽章：幂等注入 letterType / letterTypeLabel，供卡片显示与筛选。
_small_nos = set(TYPE_GROUPS[1][2])
if set(SMALL_LETTER_TYPE) != _small_nos:
    raise SystemExit('小作文类型映射题号不齐: %s' % sorted(_small_nos ^ set(SMALL_LETTER_TYPE)))
for _it in Y['groups'][1]['items']:
    _tid, _tname = SMALL_LETTER_TYPE[_it['no']]
    _it['letterType'] = _tid
    _it['letterTypeLabel'] = _tname

# 小作文二/三段思路链 + 隐藏题眼（用户 2026-12-17 定）；大作文只核对图表，不写思路链。
if set(THINK) != SMALL_NOS:
    raise SystemExit('思路链题号与小作文题号不齐: %s' % sorted(set(THINK) ^ SMALL_NOS))
for _g in Y['groups']:
    for _it in _g.get('items') or []:
        _no = _it['no']
        if _no in THINK:
            _it['thinking'] = {'p2': list(THINK[_no]['p2']), 'p3': list(THINK[_no]['p3'])}
        elif 'thinking' in _it:
            _it.pop('thinking', None)
        if _no in HIDDEN_TOPIC:
            _it['hiddenTopic'] = HIDDEN_TOPIC[_no]
            for _n in _it.get('notes') or []:  # 题眼只在数据里，不进「图内文字 · 英文写法」
                _n.pop('en', None)
        elif 'hiddenTopic' in _it:
            _it.pop('hiddenTopic', None)
if isinstance(Y.get('meta'), dict):
    Y['meta']['title'] = '作文押题 %d 篇' % len(_item_by_no)
    Y['meta']['desc'] = '押题精选 %d 道原题 + 配套范文' % len(_item_by_no)

# 题面英文（notes[].en / item.en）沿用 yati.json 的呈现字段，没法在 orig 源里改；
# 同义词统一在这里做一次，保证重跑生成器后仍是「the proportion of」（2026-12-04）。
for _g in Y['groups']:
    for _it in _g.get('items') or []:
        for _n in _it.get('notes') or []:
            if 'en' in _n:
                _n['en'] = _n['en'].replace('the share of', 'the proportion of')
        if 'en' in _it:
            _it['en'] = _it['en'].replace('the share of', 'the proportion of')

# ── 先对齐断言：骨架 / 译文 / 现有条目三方一致 ──────────────
cur = {it['no']: it for g in Y['groups'] for it in g['items']}
if set(cur) != {int(n) for n in ORIG} or set(cur) != set(CN):
    raise SystemExit('题号不齐: yati=%d orig=%d cn=%d' % (len(cur), len(ORIG), len(CN)))

for no_s, e in ORIG.items():
    no = int(no_s)
    cb = CN[no]
    if len(cb) != len(e['blocks']):
        raise SystemExit('NO%d 段数不符 en=%d cn=%d' % (no, len(e['blocks']), len(cb)))
    for bi, (b, csegs) in enumerate(zip(e['blocks'], cb)):
        if len(csegs) != len(b['sents']):
            raise SystemExit('NO%d B%d 句数不符 en=%d cn=%d' % (no, bi, len(b['sents']), len(csegs)))

# ── 替换 blocks：英文原句 + 逐句中文；保留 v（段落原文）与呈现字段 ──
EN_ALL = {}          # no -> [(bi, si, en)]，供 swap 定位
wc_bad, swap_bad = [], []
for g in Y['groups']:
    for it in g['items']:
        no = it['no']
        e = ORIG[str(no)]
        cb = CN[no]
        blocks, flat = [], []
        for bi, (b, csegs) in enumerate(zip(e['blocks'], cb)):
            sents = []
            for si, (en, cn) in enumerate(zip(b['sents'], csegs)):
                flat.append((bi, si, en))
                sents.append({'en': en, 'cn': cn})
            blocks.append({'k': b['k'], 'v': b['v'], 'sents': sents})
        EN_ALL[no] = flat
        it['blocks'] = blocks
        words = len(re.findall(r"[A-Za-z][A-Za-z'-]*", ' '.join(b['v'] for b in it['blocks'])))
        it['words'] = words
        is_small = it['no'] in SMALL_NOS
        # 小作文上限 140（2026-12-10）：首尾段补成固定两句形态（问候+来意 / 客套+期待），
        # 与讲义口径一致；词数为软限制，不删正文。
        lo, hi = (85, 140) if is_small else (130, 200)
        if not (lo <= words <= hi):
            wc_bad.append((no, words, '小' if is_small else '大'))

# ── 注入「整句可替换」：swap 按英文前缀定位，必须唯一命中 ──
BY_NO = {it['no']: it for g in Y['groups'] for it in g['items']}
for no, rows in SWAPS.items():
    it = BY_NO.get(no)
    if not it:
        swap_bad.append('NO%d 不在押题数据里' % no)
        continue
    flat = EN_ALL[no]
    for row in rows:
        m = row['match']
        hit = [x for x in flat if x[2].startswith(m)]
        if len(hit) != 1:
            swap_bad.append('NO%d 「%s」命中 %d 条（应为 1）' % (no, m[:36], len(hit)))
            continue
        bi, si, _en = hit[0]
        alts = row.get('alts') or []
        if not alts:
            swap_bad.append('NO%d 「%s」无替换句' % (no, m[:30]))
            continue
        for a in alts:
            if not a.get('en') or not a.get('cn'):
                swap_bad.append('NO%d 「%s」替换句缺 en/cn' % (no, m[:24]))
        it['blocks'][bi]['sents'][si]['swap'] = {
            'tag': row.get('tag', '可替换'), 'tips': row.get('tips', ''),
            'alts': [{'en': a['en'], 'cn': a['cn']} for a in alts],
        }

with io.open(YATI, 'w', encoding='utf-8') as f:
    json.dump(Y, f, ensure_ascii=False, indent=1)

# ── 校验 ────────────────────────────────────────────────────
CJK = re.compile(r'[\u4e00-\u9fff]')
err = []
sent_n = 0
for g in Y['groups']:
    for it in g['items']:
        for b in it['blocks']:
            if not b.get('sents'):
                err.append('%d 缺 sents' % it['no'])
            for s in b.get('sents', []):
                sent_n += 1
                if not s.get('en') or not s.get('cn'):
                    err.append('%d 空 en/cn' % it['no'])
                    continue
                if '{{' in s['en'] or '{{' in s['cn'] or '}}' in s['en']:
                    err.append('%d 残留占位符 %s' % (it['no'], s['en']))
                if not CJK.search(s['cn']):
                    err.append('%d 中文缺失 %s' % (it['no'], s['cn'][:40]))
                if len(re.findall(r"[A-Za-z][A-Za-z'-]*", s['cn'])) >= 4:
                    err.append('%d 中文夹杂英文 %s' % (it['no'], s['cn'][:50]))

print('生成 %d 篇，逐句 %d 条' % (len(cur), sent_n))
swap_n = sum(1 for g in Y['groups'] for it in g['items'] for b in it['blocks']
             for s in b.get('sents', []) if s.get('swap'))
alt_n = sum(len(s['swap']['alts']) for g in Y['groups'] for it in g['items']
            for b in it['blocks'] for s in b.get('sents', []) if s.get('swap'))
print('可替换句 %d 条 / 替换句 %d 条' % (swap_n, alt_n))
print('结构/译文错误:', err[:12] if err else '无')
print('替换句错误:', swap_bad[:12] if swap_bad else '无')
print('词数越界:', wc_bad if wc_bad else '无')
if err or wc_bad or swap_bad:
    raise SystemExit(1)
