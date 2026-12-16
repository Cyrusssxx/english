# -*- coding: utf-8 -*-
"""骨架①「两条线都在涨」首句去剧透 + 三年真题 demo（幂等）。

改动：
  1) writing_templates.json 骨架① en/cn/struct 首句 during which item1 rose most sharply
     → during which both witnessed a steady upward trend / 两者均呈稳步上升趋势
  2) 骨架① demo → 2017 + 2022 两段真题完整版（含 It is apparent 收尾，两个都放）
  3) 骨架② demo → 2023 真题完整版（补 It is apparent 收尾）
  4) 用骨架①的年份范文首句同步：2010/2017/2022（apply_en + apply_cn + key_phrases[0].en/cn）
     同名同步 writing_apply.json 与 pwa/data/20{2010,2017,2022}.json。
  5) writing_apply_marks / 年份 marks span 若含旧首句片段，原样保留（span 按词定位，首句替换等长不需动）。

不动骨架③「一升一降」（它要点明谁升，rose most sharply 合理）。
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rd(p):
    with io.open(p, encoding='utf-8') as f:
        return f.read()


def wr(p, s):
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(s)


def wrjson(p, obj):
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(json.dumps(obj, ensure_ascii=False, indent=1).replace('\n', '\r\n') + '\r\n')


TPL = os.path.join(ROOT, 'pwa', 'data', 'writing_templates.json')

# ---------- 1-3) 模板骨架 ----------
tpl = json.loads(rd(TPL))
sec = next(x for x in tpl['sections'] if x['id'] == 'chart_dynamic')
sk1 = next(x for x in sec['skeletons'] if x['label'].startswith('① 两条线'))
sk2 = next(x for x in sec['skeletons'] if x['label'].startswith('② 一条线'))

EN_OLD = ', during which {{item1}} rose most sharply.'
EN_NEW = ', during which both witnessed a steady upward trend.'
CN_OLD = '，其中 {{item1}} 的上升最为显著。'
CN_NEW = '，两者均呈稳步上升趋势。'

assert EN_OLD in sk1['en'] or EN_NEW in sk1['en'], sk1['en'][:200]
assert CN_OLD in sk1['cn'] or CN_NEW in sk1['cn'], sk1['cn'][:200]
sk1['en'] = sk1['en'].replace(EN_OLD, EN_NEW, 1)
sk1['cn'] = sk1['cn'].replace(CN_OLD, CN_NEW, 1)

# struct 首句：', during which ' + item1(t) + ' rose most sharply'(p) → both witnessed a steady upward trend(p)
st0 = sk1['struct'][0]
has_old = any(x[0] == '{{item1}}' and x[1] == 't' for x in st0) and any('rose most sharply' in x[0] for x in st0)
has_new = any(x[0] == 'both' for x in st0)
if has_old:
    st0_new = []
    for x in st0:
        if x[0] == '{{item1}}' and x[1] == 't':
            st0_new.append(['both', 't'])
        elif 'rose most sharply' in x[0]:
            st0_new.append([' witnessed a steady upward trend', 'p'])
        else:
            st0_new.append(list(x))
    sk1['struct'][0] = st0_new
elif not has_new:
    raise AssertionError('struct 首句形态未知: %s' % st0)

DEMO1 = (
    '2017 真题：The line chart above clearly illustrates the changes in the number of museums and museum visitors '
    'from 2013 to 2015, during which both witnessed a steady upward trend. To be specific, visitor numbers increased '
    'markedly from 640 million to 780 million. Meanwhile, museum numbers rose modestly from 4,165 to 4,692 during the '
    'same period. It is apparent from the statistics that museum visits have grown much faster than museum numbers.\n'
    '2022 真题：The bar chart above clearly illustrates the changes in express delivery volume from 2018 to 2020, '
    'during which both witnessed a steady upward trend. To be specific, the rural figure increased markedly from '
    '12 billion pieces to 30 billion pieces. Meanwhile, the national total rose modestly from 51 billion pieces to '
    '83 billion pieces during the same period. It is apparent from the statistics that rural express delivery has '
    'become an increasing share of the national total.'
)
DEMO2 = (
    '2023 真题：The line chart above clearly illustrates the changes in the health literacy rate of Chinese residents '
    'from 2012 to 2021, during which it rose steadily. To be specific, the figure climbed gradually from 8.80% to '
    '25.40%, showing an increase of 16.60 percentage points. The rise was modest at first and became marked in the '
    'later years. It is apparent from the statistics that health literacy has improved markedly over the period.'
)
sk1['demo'] = DEMO1
sk2['demo'] = DEMO2
wrjson(TPL, tpl)
print('模板：骨架①en/cn/struct 已改方案A；demo①=2017+2022，demo②=2023')

# ---------- 4) 用骨架①的年份范文同步 ----------
# 每篇首句具体剧透词不同，用统一正则替换「, during which X rose most sharply.」
import re
RE_EN = re.compile(r', during which ([^.]+?) rose most sharply\.')
RE_CN = re.compile(r'，其中([^。]+?)的上升最为显著。')

YEARS = ['2010', '2017', '2022']


def patch_apply_rec(v, year):
    n = 0
    en = v.get('apply_en', '')
    cn = v.get('apply_cn', '')
    new_en, c1 = RE_EN.subn(', during which both witnessed a steady upward trend.', en, count=1)
    new_cn, c2 = RE_CN.subn('，两者均呈稳步上升趋势。', cn, count=1)
    if c1:
        v['apply_en'] = new_en
        n += c1
    if c2:
        v['apply_cn'] = new_cn
        n += c2
    for kp in v.get('key_phrases', []):
        if isinstance(kp.get('en'), str) and 'during which {{item1}} rose most sharply.' in kp['en']:
            kp['en'] = kp['en'].replace('during which {{item1}} rose most sharply.',
                                        'during which both witnessed a steady upward trend.')
            n += 1
        if isinstance(kp.get('cn'), str) and '其中 {{item1}} 的上升最为显著。' in kp['cn']:
            kp['cn'] = kp['cn'].replace('其中 {{item1}} 的上升最为显著。', '两者均呈稳步上升趋势。')
            n += 1
    return n


AP = os.path.join(ROOT, 'pwa', 'data', 'writing_apply.json')
ap = json.loads(rd(AP))
cnt = 0
for y in YEARS:
    cnt += patch_apply_rec(ap[y], y)
wrjson(AP, ap)
print('writing_apply.json 同步 %d 处' % cnt)

for y in YEARS:
    p = os.path.join(ROOT, 'pwa', 'data', y + '.json')
    d = json.loads(rd(p))
    n = 0
    for a in d.get('articles', []):
        if 'apply' in a:
            n += patch_apply_rec(a['apply'], y)
    wrjson(p, d)
    print('%s.json 同步 %d 处' % (y, n))

print('DONE')
