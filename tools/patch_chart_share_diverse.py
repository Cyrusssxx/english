# -*- coding: utf-8 -*-
"""静态图占比句多样化（2026-12-15）

定稿表达：
  旧：The chart above presents the distribution of X in Y, with A accounting for the largest share.
      To be specific, A takes the lead at p1, followed by B and C at p2 and p3 respectively,
      while D comes last at p4.
  新：The chart above presents the distribution of X in Y.
      To be specific, A accounts for p1, B is chosen by p2, C makes up p3,
      while D comes last at p4.

范围：writing_templates.json / yati.json / yati_orig_en.json / yati_orig_cn.py /
      writing_apply.json / writing_apply_marks.json / pwa/data/{year}.json（经 sync_apply）
幂等：无命中跳过。
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'pwa', 'data')
TOOLS = os.path.join(ROOT, 'tools')


def load(fp):
    return json.load(io.open(fp, encoding='utf-8'))


def save(fp, obj):
    with io.open(fp, 'w', encoding='utf-8', newline='') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write('\n')


# ---------- 英文改写 ----------
RE_WITH = re.compile(r', with [^.]*? accounting for the largest share\.')
RE_LEAD = re.compile(r'\btakes the lead at\b')
RE_FOLLOW = re.compile(r'followed by (.+?) at ([0-9.]+%) and ([0-9.]+%) respectively')
RE_FOLLOW_ONE = re.compile(r'followed by (.+?) at ([0-9.]+%)(, while |, whereas )')


def split_items(text):
    """把 'A and B' 拆成 (A, B)；复合名词末段含 and 时仍取最外层第一个 and（如
    'bringing reusable bags and saving water and electricity' -> A=bringing reusable bags,
    B=saving water and electricity），但 'A and B' 两项时正常拆。"""
    parts = re.split(r'\s+and\s+', text)
    if len(parts) == 2:
        return parts[0], parts[1]
    if len(parts) > 2:
        # _last two 数字并列对应两组：以最末一个 and 作为组内连接，倒推第一组
        return parts[0], ' and '.join(parts[1:])
    return text, None


def en_rewrite(s):
    if not any(k in s for k in ('accounting for the largest share', 'takes the lead at',
                                'followed by ', 'comes last at')):
        return s, 0
    n = 0
    out, k = RE_WITH.subn('.', s)
    n += k
    out, k = RE_LEAD.subn('accounts for', out)
    n += k

    # 两项 + respectively：B is chosen by p2, C makes up p3
    while True:
        m = RE_FOLLOW.search(out)
        if not m:
            break
        b1, b2 = split_items(m.group(1))
        if b2 is None:
            rep = '%s is chosen by %s' % (b1, m.group(2))
        else:
            rep = '%s is chosen by %s, %s makes up %s' % (b1, m.group(2), b2, m.group(3))
        out = out[:m.start()] + rep + out[m.end():]
        n += 1

    # 只有一项（三项图）：followed by B at p2, while C ... -> B is chosen by p2, while C ...
    while True:
        m = RE_FOLLOW_ONE.search(out)
        if not m:
            break
        rep = '%s is chosen by %s%s' % (m.group(1), m.group(2), m.group(3))
        out = out[:m.start()] + rep + out[m.end():]
        n += 1
    return out, n


RE_CN_WITH = re.compile(r'，其中[^，。]*?占比最高。')
RE_CN_LEAD = re.compile(r'以([0-9.]+%)位居首位')


def cn_rewrite(s):
    if '占比最高' not in s and '位居首位' not in s:
        return s, 0
    n = 0
    out, k = RE_CN_WITH.subn('。', s)
    n += k
    out, k = RE_CN_LEAD.subn(lambda m: '占' + m.group(1), out)
    n += k
    # 「其后是 A 和 B，分别占 p2 和 p3」-> A 被 p2 的人选择，B 占 p3
    out = re.sub(r'其后是([^，。]+?)，分别占([0-9.]+%)和([0-9.]+%)',
                 lambda m: '%s被%s的人选择，%s占%s' % (
                     m.group(1).split('和')[0], m.group(2),
                     '和'.join(m.group(1).split('和')[1:]) or m.group(1), m.group(3)), out)
    # 「其后是 A，占 p2」-> A 被 p2 的人选择
    out = re.sub(r'其后是([^，。]+?)，占([0-9.]+%)', lambda m: '%s被%s的人选择' % (m.group(1), m.group(2)), out)
    return out, n


# ---------- 1. writing_templates.json ----------
WT = os.path.join(DATA, 'writing_templates.json')
wt = load(WT)
sec = next(s for s in wt['sections'] if s['id'] == 'chart_static')

NEW_EN = ('The {{chart}} chart above presents the distribution of {{topic}} in {{year}}. '
          'To be specific, {{item1}} accounts for {{percent1}}, {{item2}} is chosen by {{percent2}}, '
          '{{item3}} makes up {{percent3}}, while {{item4}} comes last at {{percent4}}. '
          'It is apparent from the statistics that {{phenomenon}}.')
NEW_CN = ('上述 {{chart}} 图呈现了 {{year}} 年 {{topic}} 的分布。'
          '具体而言，{{item1}} 占 {{percent1}}，{{item2}} 被 {{percent2}} 的人选择，'
          '{{item3}} 占 {{percent3}}，而 {{item4}} 则以 {{percent4}} 位居末位。'
          '从这些数据可以明显看出，{{phenomenon}}。')

assert 'accounting for the largest share' in sec['en'], 'WT en 已改或结构变化'
sec['en'] = NEW_EN
sec['cn'] = NEW_CN
sec['subtitle'] = ('适用：饼图 / 柱状图的占比分布（只比比例，没有时间变化）；'
                   '总体描述 → 四项占比词各异（accounts for / is chosen by / makes up / comes last at）→ 社会现象')
sec['note'] = ('三句一条线：第一句只说分布，不再用 with 点最大项（与后面细节句重复）→ '
               'To be specific 后四项占比词各异：首项 accounts for、次项 is chosen by、'
               '第三项 makes up、末项 comes last at，避免清一色 at；'
               'It is apparent from the statistics that + 社会现象收束。')

ph = [[k, v] for k, v in sec['phrases']
      if k not in ('accounting for the largest share', 'takes the lead at', 'followed by', 'respectively')]
for k, v in [('accounts for', '占'), ('is chosen by', '被…的人选择'), ('makes up', '占')]:
    if k not in [x[0] for x in ph]:
        ph.append([k, v])
sec['phrases'] = ph

alts = sec['alts']
for k in ('accounting for the largest share', 'takes the lead at', 'followed by', 'respectively'):
    alts.pop(k, None)
alts.setdefault('accounts for', 'constitutes / represents')
alts.setdefault('is chosen by', 'is preferred by / is selected by')
alts.setdefault('makes up', 'constitutes / represents')

NEW_STRUCT = [
    [['The {{chart}} chart above', 't'], [' presents', 'p'],
     [' the distribution of {{topic}} in {{year}}', 'o'], ['.', '']],
    [['To be specific', 'trans'], [', ', ''], ['{{item1}}', 't'], [' accounts for ', 'p'],
     ['{{percent1}}', 'o'], [', ', ''], ['{{item2}}', 't'], [' is chosen by ', 'p'],
     ['{{percent2}}', 'o'], [', ', ''], ['{{item3}}', 't'], [' makes up ', 'p'],
     ['{{percent3}}', 'o'], [', while ', 'trans'], ['{{item4}}', 't'],
     [' comes last at ', 'p'], ['{{percent4}}', 'o'], ['.', '']],
    [['It is apparent from the statistics that ', 'trans'], ['{{phenomenon}}', 'o'], ['.', '']],
]
sec['en_struct'] = NEW_STRUCT
sk = sec['skeletons'][0]
assert 'accounting for the largest share' in sk['en'], 'WT skeleton en 已改'
sk['en'] = NEW_EN
sk['cn'] = NEW_CN
sk['struct'] = NEW_STRUCT
sk['alts'] = dict(alts)

DEMO_OLD = ("The bar chart above presents the distribution of students' gains from a labor practice course, "
            "with acquiring relevant knowledge accounting for the largest share. To be specific, "
            "acquiring relevant knowledge takes the lead at 91.3%, followed by improving practical skills "
            "and feeling comfortable at 84.8% and 54.4% respectively, while enhancing cooperation comes "
            "last at 32.6%. It is apparent from the statistics that acquiring relevant knowledge is what "
            "students value most.")
DEMO_NEW = ("The bar chart above presents the distribution of students' gains from a labor practice course. "
            "To be specific, acquiring relevant knowledge accounts for 91.3%, improving practical skills "
            "is chosen by 84.8%, feeling comfortable makes up 54.4%, while enhancing cooperation comes "
            "last at 32.6%. It is apparent from the statistics that acquiring relevant knowledge is what "
            "students value most.")
assert sec['demo'] == DEMO_OLD, 'WT demo 不匹配'
sec['demo'] = DEMO_NEW
assert sk['demo'] == DEMO_OLD, 'WT skeleton demo 不匹配'
sk['demo'] = DEMO_NEW

for alt in sk.get('sents_alt', []):
    if any(k in alt.get('tips', '') for k in ('takes the lead at', 'respectively')):
        alt['tips'] = ('四项占比词各异：首项 accounts for、次项 is chosen by、第三项 makes up、'
                       '末项 comes last at；不要再写 followed by … at … respectively。')
    for x in alt.get('alts', []):
        x['en'], _ = en_rewrite(x.get('en', ''))

# 组合骨架（漫画 + 图表）也按新口径
for s2 in wt['sections']:
    t = json.dumps(s2, ensure_ascii=False)
    if 'accounting for the largest share' not in t and 'takes the lead at' not in t:
        continue
    for path in ('en', 'cn', 'demo', 'note'):
        if isinstance(s2.get(path), str):
            s2[path], _ = en_rewrite(s2[path])
    for sk2 in s2.get('skeletons', []):
        for path in ('en', 'cn', 'demo'):
            if isinstance(sk2.get(path), str):
                sk2[path], _ = en_rewrite(sk2[path])
        for alt in sk2.get('sents_alt', []):
            for x in alt.get('alts', []):
                x['en'], _ = en_rewrite(x.get('en', ''))

save(WT, wt)
print('OK writing_templates.json')


# ---------- 2. yati 真源与产物 ----------
def rewrite_strings(fp, label, with_cn=False):
    d = load(fp)
    hits = [0]

    def walk(o):
        if isinstance(o, dict):
            for k, v in list(o.items()):
                if isinstance(v, str):
                    new, n = en_rewrite(v)
                    if with_cn and not n:
                        new, n = cn_rewrite(v)
                    if n:
                        o[k] = new
                        hits[0] += n
                else:
                    walk(v)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                if isinstance(v, str):
                    new, n = en_rewrite(v)
                    if with_cn and not n:
                        new, n = cn_rewrite(v)
                    if n:
                        o[i] = new
                        hits[0] += n
                else:
                    walk(v)

    walk(d)
    if hits[0]:
        save(fp, d)
    print('OK %-22s %d 处' % (label, hits[0]))


for fp, label in [(os.path.join(DATA, 'yati.json'), 'yati.json'),
                  (os.path.join(TOOLS, 'yati_orig_en.json'), 'yati_orig_en.json')]:
    rewrite_strings(fp, label)

# yati_orig_cn.py：字符串字面量
CN = os.path.join(TOOLS, 'yati_orig_cn.py')
src = io.open(CN, encoding='utf-8').read()
cn_hits = 0
for m in reversed(list(re.finditer(r'"([^"\\]*(?:\\.[^"\\]*)*)"', src))):
    new, n = cn_rewrite(m.group(1))
    if n:
        src = src[:m.start(1)] + new + src[m.end(1):]
        cn_hits += n
if cn_hits:
    io.open(CN, 'w', encoding='utf-8', newline='').write(src)
print('OK yati_orig_cn.py          %d 处' % cn_hits)


# ---------- 3. writing_apply.json ----------
AP = os.path.join(DATA, 'writing_apply.json')
ap = load(AP)
ap_hits = 0
for y, obj in ap.items():
    if not isinstance(obj, dict):
        continue
    for k in ('apply_en', 'apply_cn', 'tips'):
        v = obj.get(k)
        if not v:
            continue
        if isinstance(v, str):
            new, n = en_rewrite(v) if k != 'apply_cn' else cn_rewrite(v)
            # 中文说明里的英文骨架描述
            if k == 'tips' and not n:
                new = (v.replace('presents … with item1 accounting for the largest share；', 'presents …；')
                        .replace('item1 takes the lead at … / 后两项 at … respectively / item4 comes last at …',
                                 '四项占比词各异：item1 accounts for … / item2 is chosen by … / '
                                 'item3 makes up … / item4 comes last at …'))
                n = 1 if new != v else 0
            if n:
                obj[k] = new
                ap_hits += n
    for k in ('tips', 'slot_phrases', 'key_phrases'):
        arr = obj.get(k)
        if not isinstance(arr, list):
            continue
        for i, item in enumerate(arr):
            if isinstance(item, str):
                new, n = en_rewrite(item)
                if n:
                    arr[i] = new
                    ap_hits += n
            elif isinstance(item, dict):
                for kk, vv in item.items():
                    if isinstance(vv, str):
                        new, n = en_rewrite(vv)
                        if n:
                            item[kk] = new
                            ap_hits += n
if ap_hits:
    save(AP, ap)
print('OK writing_apply.json       %d 处' % ap_hits)

print('DONE')
