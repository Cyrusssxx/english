# -*- coding: utf-8 -*-
"""恢复图表静态图第一段开头句：presents the distribution of X in Y -> clearly illustrates how X is/are distributed.

保留上一轮的占比多样化（accounts for / is chosen by / makes up / comes last at）。
幂等：无 presents the distribution of 命中时直接跳过。
"""
import io, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda p: os.path.join(ROOT, p)

# 精确映射：主语 -> is/are（按语义单复数）
PAIRS = {
    # 模板占位符
    '{{topic}}': 'is',
    # 17 篇套用示范
    'employee dissatisfaction': 'is',
    'Spring Festival spending': 'is',
    'the purposes of travel': 'are',
    'the factors consumers weigh when choosing a restaurant': 'are',
    'the purposes of mobile reading': 'are',
    'the ways residents take exercise': 'are',
    'labour practice course gains': 'are',
    'the leisure activities of the elderly': 'are',
    'the perceived benefits of outdoor activities for children': 'are',
    # 押题静态图
    "residents' everyday environmental habits": 'are',
    'the ways residents deal with unused items at home': 'are',
    'the purposes of continuing education among working adults': 'are',
    'the ways young people deal with stress': 'are',
    "college students' spare time": 'is',
    "young people's exercise habits": 'are',
    # 押题组合图（while 从句）
    'the ways college students use AI in learning': 'are',
    'the ways people learn about traditional culture': 'are',
    # 模板 demo
    "students' gains from a labor practice course": 'are',
    'their purposes of returning': 'are',
}

# 匹配 "presents the distribution of <topic> in <tail>" 其中 tail 到句末（不含句点）
PAT = re.compile(r'presents the distribution of (.+?) in (?:the survey|\{\{year\}\}|\d{4})\.')


def restore_en(s):
    def rep(m):
        topic = m.group(1)
        if topic not in PAIRS:
            raise SystemExit('NO SUBJECT AGREEMENT: ' + topic)
        return 'clearly illustrates how %s %s distributed.' % (topic, PAIRS[topic])
    return PAT.sub(rep, s)


def load(fp):
    with io.open(J(fp), encoding='utf-8') as f:
        return json.load(f)


def save(fp, d):
    with io.open(J(fp), 'w', encoding='utf-8', newline='') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')


def walk_str(o, fn):
    if isinstance(o, dict):
        for k in list(o.keys()):
            v = o[k]
            if isinstance(v, str):
                o[k] = fn(v)
            else:
                walk_str(v, fn)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            if isinstance(v, str):
                o[i] = fn(v)
            else:
                walk_str(v, fn)


# ---- 1. 英文数据：writing_templates / writing_apply / writing_apply_marks / yati / yati_orig_en ----
EN_JSON = [
    'pwa/data/writing_templates.json',
    'pwa/data/writing_apply.json',
    'pwa/data/writing_apply_marks.json',
    'pwa/data/yati.json',
    'tools/yati_orig_en.json',
]
total = 0
for fp in EN_JSON:
    txt = io.open(J(fp), encoding='utf-8').read()
    n = txt.count('presents the distribution of')
    if not n:
        continue
    d = load(fp)
    walk_str(d, restore_en)
    save(fp, d)
    total += n
    print(fp, n)

# ---- 2. 中文数据：yati_orig_cn.py（"呈现了X的分布" -> "清晰地展示了X的分布"） ----
CN_PY = 'tools/yati_orig_cn.py'
txt = io.open(J(CN_PY), encoding='utf-8').read()
n = txt.count('呈现了')
if n:
    # 只改首句里的"呈现了…的分布"，不动其他"呈现"
    txt2 = re.sub(r'呈现了(.{2,60}?)的分布', r'清晰地展示了\1的分布', txt)
    io.open(J(CN_PY), 'w', encoding='utf-8', newline='').write(txt2)
    print(CN_PY, n)

# ---- 3. 年份 json：由 sync_apply.py 统一同步，无需手改 ----
print('TOTAL EN replaced:', total)
