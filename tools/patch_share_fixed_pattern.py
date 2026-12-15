# -*- coding: utf-8 -*-
"""静态图细节句：固定为 takes the lead, accounting for / followed by ... chosen by ... respectively / 末项 comes last, making up（2026-12-16）

用户定稿（骨架0，四项）：
  The {{chart}} chart above clearly illustrates how {{topic}} is distributed.
  To be specific, {{item1}} takes the lead, accounting for {{percent1}}, followed by
  {{item2}} and {{item3}} chosen by {{percent2}} and {{percent3}} respectively,
  while {{item4}} comes last, making up {{percent4}}.
  It is apparent from the statistics that {{phenomenon}}.

范围：仅 chart_static 细节句；首句/总结句不动；其他骨架（chart_dynamic/cartoon/para*）不动。
项数：3 项图去掉 followed by 组，保留 takes the lead, accounting for / comes last, making up；
      5 项图 max5 保留 item4 段 + 追加 item5，末项仍 comes last, making up。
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


# 当前拆分式 -> 固定句式（英文句子级）
# 4 项：A accounts for p1, B is chosen by p2, C makes up p3, while D comes last at p4
RE4A = re.compile(
    r'\b(.+?) account(?:s)? for ([\d.]+%), (.+?) (?:is|are) chosen by ([\d.]+%), '
    r'(.+?) makes? up ([\d.]+%), while (.+?) come(?:s)? last at ([\d.]+%)\.'
)
# 4 项变体：D 段为 account for（NO9 5 项题）→ 交由 RE5
RE5 = re.compile(
    r'\b(.+?) account(?:s)? for ([\d.]+%), (.+?) (?:is|are) chosen by ([\d.]+%), '
    r'(.+?) makes? up ([\d.]+%), while (.+?) account(?:s)? for ([\d.]+%), '
    r'and (.+?) come(?:s)? last at ([\d.]+%)\.'
)
# 3 项：A accounts for p1, B is chosen by p2, while C comes last at p3
RE3 = re.compile(
    r'\b(.+?) account(?:s)? for ([\d.]+%), (.+?) (?:is|are) chosen by ([\d.]+%), '
    r'while (.+?) come(?:s)? last at ([\d.]+%)\.'
)
# 3 项变体：A accounts for p1, followed by B at p2, while C comes last at p3（历史残留）
RE3B = re.compile(
    r'\b(.+?) account(?:s)? for ([\d.]+%), followed by (.+?) at ([\d.]+%), '
    r'while (.+?) come(?:s)? last at ([\d.]+%)\.'
)
# 末项 comes last at -> comes last, making up（过渡，供上面正则后处理）
RE_LAST = re.compile(r'\bcome(?:s)? last at ([\d.]+%)\.')


def verb(subject, s, p):
    """按主语单复数选动词。复数判据：已知复数词 / 以 s 结尾且非 ss/us/is。"""
    words = re.findall(r"[A-Za-z']+", subject.lower())
    last = words[-1] if words else ''
    plural = last.endswith('s') and not last.endswith(('ss', 'us', 'is')) or last in ('people', 'children')
    return p if plural else s


def en_rewrite(text):
    if not any(k in text for k in ('account', 'is chosen by', 'are chosen by', 'makes up', 'make up')):
        return text, 0
    n = 0
    out = text

    def r5(m):
        a, p1, b, p2, c, p3, d, p4, e, p5 = m.groups()
        return ('%s %s, accounting for %s, followed by %s and %s chosen by %s and %s respectively, '
                'while %s makes up %s, and %s comes last, making up %s.' %
                (a, verb(a, 'takes the lead', 'take the lead'), p1, b, c, p2, p3, d, p4, e, p5))

    out, k = RE5.subn(r5, out)
    n += k

    def r4(m):
        a, p1, b, p2, c, p3, d, p4 = m.groups()
        return ('%s %s, accounting for %s, followed by %s and %s chosen by %s and %s respectively, '
                'while %s comes last, making up %s.' %
                (a, verb(a, 'takes the lead', 'take the lead'), p1, b, c, p2, p3,
                 d, p4))

    out, k = RE4A.subn(r4, out)
    n += k

    def r3(m):
        a, p1, b, p2, c, p3 = m.groups()
        return ('%s %s, accounting for %s, followed by %s chosen by %s, '
                'while %s comes last, making up %s.' %
                (a, verb(a, 'takes the lead', 'take the lead'), p1, b, p2, c, p3))

    out, k = RE3.subn(r3, out)
    n += k
    out, k = RE3B.subn(r3, out)
    n += k
    return out, n


# 中文：当前「占 / 被…选择 / 占 / 以…位居末位」-> 固定口径（首项以…居首 / 后两项分别被…选择 / 末项占…居末）
RE_CN4 = re.compile(
    r'(.+?)占([\d.]+%)，(.+?)被([\d.]+%)的人选择，(.+?)占([\d.]+%)，而(.+?)则以([\d.]+%)位居末位。'
)
RE_CN4B = re.compile(
    r'(.+?)以([\d.]+%)位居首位，其后是(.+?)，分别占([\d.]+%)和([\d.]+%)，而(.+?)则以([\d.]+%)位居末位。'
)
RE_CN3 = re.compile(
    r'(.+?)占([\d.]+%)，(.+?)被([\d.]+%)的人选择，而(.+?)则以([\d.]+%)位居末位。'
)


def cn_rewrite(text):
    if '位居末位' not in text:
        return text, 0
    n = 0
    out = text

    def c4(m):
        a, p1, b, p2, c, p3, d, p4 = m.groups()
        return '%s以%s位居首位，其后是%s和%s，分别被%s和%s的人选择，而%s则以%s位居末位。' % (a, p1, b, c, p2, p3, d, p4)

    out, k = RE_CN4.subn(c4, out)
    n += k
    out, k = RE_CN4B.subn(lambda m: c4(m), out)
    n += k

    def c3(m):
        a, p1, b, p2, c, p3 = m.groups()
        return '%s以%s位居首位，其后是%s，被%s的人选择，而%s则以%s位居末位。' % (a, p1, b, p2, c, p3)

    out, k = RE_CN3.subn(c3, out)
    n += k
    return out, n


# ---------- 1. writing_templates.json ----------
WT = os.path.join(DATA, 'writing_templates.json')
wt = load(WT)
sec = next(s for s in wt['sections'] if s.get('id') == 'chart_static')

FIXED_EN = ('The {{chart}} chart above clearly illustrates how {{topic}} is distributed. '
            'To be specific, {{item1}} takes the lead, accounting for {{percent1}}, '
            'followed by {{item2}} and {{item3}} chosen by {{percent2}} and {{percent3}} respectively, '
            'while {{item4}} comes last, making up {{percent4}}. '
            'It is apparent from the statistics that {{phenomenon}}.')

# 首句 struct 遗留 presents -> clearly illustrates（en 已是新句）
def fix_intro_struct(struct):
    for sent in struct:
        for seg in sent:
            if seg[0] == ' presents':
                seg[0] = ' clearly illustrates how'
            elif seg[0] == ' the distribution of {{topic}} in {{year}}':
                seg[0] = ' {{topic}} is distributed'


for struct in [sec.get('en_struct'), sec['skeletons'][0].get('struct'), sec['skeletons'][1].get('struct')]:
    if struct:
        fix_intro_struct(struct)

# 细节句 struct：拆分式 -> 固定式（仅 chart_static 的 3 处）
def fix_detail_struct(struct):
    for sent in struct:
        if not sent or sent[0][0] != 'To be specific':
            continue
        # 找各项位置
        x = {seg[0]: seg for seg in sent}
        if '{{item1}}' not in x:
            continue
        # 判定项数
        has3 = '{{item3}}' in x
        has4 = '{{item4}}' in x
        if has4 and has3:
            new = [
                ['To be specific', 'trans'], [', ', ''], ['{{item1}}', 't'],
                [' takes the lead, accounting for ', 'p'], ['{{percent1}}', 'o'],
                [', followed by ', 'trans'], ['{{item2}}', 't'], [' and ', ''], ['{{item3}}', 't'],
                [' chosen by ', 'p'], ['{{percent2}}', 'o'], [' and ', ''], ['{{percent3}}', 'o'],
                [' respectively', 'trans'], [', while ', 'trans'], ['{{item4}}', 't'],
                [' comes last, making up ', 'p'], ['{{percent4}}', 'o'], ['.', ''],
            ]
        elif has4 and not has3:
            new = [
                ['To be specific', 'trans'], [', ', ''], ['{{item1}}', 't'],
                [' takes the lead, accounting for ', 'p'], ['{{percent1}}', 'o'],
                [', followed by ', 'trans'], ['{{item2}}', 't'],
                [' chosen by ', 'p'], ['{{percent2}}', 'o'],
                [', while ', 'trans'], ['{{item4}}', 't'],
                [' comes last, making up ', 'p'], ['{{percent4}}', 'o'], ['.', ''],
            ]
        else:
            continue
        sent[:] = new
        return 1
    return 0


struct_hits = 0
for struct in [sec.get('en_struct'), sec['skeletons'][0].get('struct'), sec['skeletons'][1].get('struct')]:
    if struct:
        struct_hits += fix_detail_struct(struct)

# en / skeleton[0].en 完全固定；skeleton[1] 仅细节句改（首句漫画不动）
sec['en'] = FIXED_EN
sec['skeletons'][0]['en'] = FIXED_EN

def sk1_detail(s):
    idx = s.find('To be specific')
    if idx < 0:
        return s
    tail_start = s.find(' It is apparent', idx)
    tail = s[tail_start:] if tail_start >= 0 else ''
    return (s[:idx] +
            'To be specific, {{item1}} takes the lead, accounting for {{percent1}}, '
            'followed by {{item2}} and {{item3}} chosen by {{percent2}} and {{percent3}} respectively, '
            'while {{item4}} comes last, making up {{percent4}}.' + tail)


s1en = sec['skeletons'][1]['en']
if 'accounts for {{percent1}}' in s1en:
    sec['skeletons'][1]['en'] = sk1_detail(s1en)

# demo（两处相同细节句）
def demo_rewrite(s):
    out, n = en_rewrite(s)
    return out


for obj in (sec, sec['skeletons'][0], sec['skeletons'][1]):
    for k in ('demo',):
        if isinstance(obj.get(k), str):
            obj[k] = demo_rewrite(obj[k])

# 中文：模板 cn / note / subtitle / skeleton cn
CURRENT_CN = ('该 {{chart}} 图清晰地展示了 {{topic}} 的分布情况。具体而言，{{item1}} 占 {{percent1}}，'
              '{{item2}} 被 {{percent2}} 的人选择，{{item3}} 占 {{percent3}}，'
              '而 {{item4}} 则以 {{percent4}} 位居末位。从这些数据可以明显看出，{{phenomenon}}。')
FIXED_CN = ('该 {{chart}} 图清晰地展示了 {{topic}} 的分布情况。具体而言，{{item1}} 以 {{percent1}} 位居首位，'
            '其后是 {{item2}} 和 {{item3}}，分别被 {{percent2}} 和 {{percent3}} 的人选择，'
            '而 {{item4}} 则以 {{percent4}} 位居末位。从这些数据可以明显看出，{{phenomenon}}。')
if sec.get('cn') == CURRENT_CN:
    sec['cn'] = FIXED_CN
if sec['skeletons'][0].get('cn') == CURRENT_CN:
    sec['skeletons'][0]['cn'] = FIXED_CN
# skeleton1 中文
s1cn = sec['skeletons'][1].get('cn', '')
if '占 {{percent1}}' in s1cn:
    sec['skeletons'][1]['cn'] = ('漫画描绘了 {{scene}}，下方的 {{chart}} 图则呈现了 {{year}} 年 {{topic}} 的分布。'
                                 '具体而言，{{item1}} 以 {{percent1}} 位居首位，其后是 {{item2}} 和 {{item3}}，'
                                 '分别被 {{percent2}} 和 {{percent3}} 的人选择，而 {{item4}} 则以 {{percent4}} 位居末位。'
                                 '从这些数据可以明显看出，{{phenomenon}}。')

sec['subtitle'] = ('适用：饼图 / 柱状图的占比分布（只比比例，没有时间变化）；首句 clearly illustrates how … is distributed '
                   '→ 细节句 takes the lead, accounting for / followed by … chosen by … respectively / comes last, making up → 社会现象')
sec['note'] = ('三句一条线：第一句用 clearly illustrates how … is distributed 只说分布 → '
               'To be specific 后固定为 takes the lead, accounting for 起首、followed by … chosen by … respectively 承接、'
               'comes last, making up 收尾；不再把四项拆成 accounts for / is chosen by / makes up 并列；'
               'It is apparent from the statistics that + 社会现象收束。')

# phrases / alts：补回固定表达
ph = sec['phrases']
for k, v in [('takes the lead, accounting for', '以…位居首位，占'),
             ('followed by … chosen by … respectively', '其后是…，分别被…选择'),
             ('comes last, making up', '位居末位，占')]:
    if k not in [x[0] for x in ph]:
        ph.append([k, v])
alts = sec['alts']
alts.setdefault('takes the lead, accounting for', 'ranks first, accounting for / tops the list, accounting for')
alts.setdefault('comes last, making up', 'comes last, accounting for / ranks lowest, making up')

# sents_alt tips
for sk in sec['skeletons']:
    for alt in sk.get('sents_alt', []):
        if '占比词' in alt.get('tips', ''):
            alt['tips'] = ('固定句式：takes the lead, accounting for / followed by … chosen by … respectively / '
                           'comes last, making up；不要再拆成 accounts for / is chosen by / makes up 并列。')
        for x in alt.get('alts', []):
            if 'en' in x:
                x['en'], _ = en_rewrite(x['en'])

save(WT, wt)
print('OK writing_templates.json  struct=%d' % struct_hits)


# ---------- 2. 范文（en + cn） ----------
def rewrite_file(fp, label, with_cn=False):
    d = load(fp)
    hits = [0]

    def walk(o):
        if isinstance(o, dict):
            for k, v in list(o.items()):
                if isinstance(v, str):
                    new, nn = en_rewrite(v)
                    if with_cn and not nn:
                        new, nn = cn_rewrite(v)
                    if nn:
                        o[k] = new
                        hits[0] += 1
                else:
                    walk(v)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                if isinstance(v, str):
                    new, nn = en_rewrite(v)
                    if with_cn and not nn:
                        new, nn = cn_rewrite(v)
                    if nn:
                        o[i] = new
                        hits[0] += 1
                else:
                    walk(v)

    walk(d)
    if hits[0]:
        save(fp, d)
    print('OK %-24s %d 处' % (label, hits[0]))


for fp, label in [(os.path.join(DATA, 'yati.json'), 'yati.json'),
                  (os.path.join(TOOLS, 'yati_orig_en.json'), 'yati_orig_en.json'),
                  (os.path.join(DATA, 'writing_apply.json'), 'writing_apply.json')]:
    rewrite_file(fp, label)

# yati_orig_cn.py 字符串字面量
CN = os.path.join(TOOLS, 'yati_orig_cn.py')
src = io.open(CN, encoding='utf-8').read()
cn_hits = 0
for m in reversed(list(re.finditer(r'"([^"\\]*(?:\\.[^"\\]*)*)"', src))):
    new, nn = cn_rewrite(m.group(1))
    if nn:
        src = src[:m.start(1)] + new + src[m.end(1):]
        cn_hits += 1
if cn_hits:
    io.open(CN, 'w', encoding='utf-8', newline='').write(src)
print('OK yati_orig_cn.py          %d 处' % cn_hits)

# writing_apply.json 的 apply_cn / tips 单独走中文改写
AP = os.path.join(DATA, 'writing_apply.json')
ap = load(AP)
cn2 = 0
for y, obj in ap.items():
    if not isinstance(obj, dict):
        continue
    for k in ('apply_cn', 'tips'):
        v = obj.get(k)
        if not isinstance(v, str):
            continue
        new, nn = cn_rewrite(v)
        if nn:
            obj[k] = new
            cn2 += 1
if cn2:
    save(AP, ap)
print('OK writing_apply cn/tips    %d 处' % cn2)

print('DONE')
