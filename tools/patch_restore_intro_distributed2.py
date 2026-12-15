# -*- coding: utf-8 -*-
"""补漏：按 PAIRS 精确替换无 in X 后缀的静态图首句 + hints/phrases。幂等。"""
import io, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda p: os.path.join(ROOT, p)

PAIRS = {
    '{{topic}}': 'is',
    'employee dissatisfaction': 'is', 'Spring Festival spending': 'is',
    'the purposes of travel': 'are',
    'the factors consumers weigh when choosing a restaurant': 'are',
    'the purposes of mobile reading': 'are',
    'the ways residents take exercise': 'are',
    'labour practice course gains': 'are',
    'the leisure activities of the elderly': 'are',
    'the perceived benefits of outdoor activities for children': 'are',
    "residents' everyday environmental habits": 'are',
    'the ways residents deal with unused items at home': 'are',
    'the purposes of continuing education among working adults': 'are',
    'the ways young people deal with stress': 'are',
    "college students' spare time": 'is',
    "young people's exercise habits": 'are',
    'the ways college students use AI in learning': 'are',
    'the ways people learn about traditional culture': 'are',
    "students' gains from a labor practice course": 'are',
    'their purposes of returning': 'are',
}
TAILS = ['in the survey', 'in {{year}}', 'in 2017', '']

FILES = [
    'pwa/data/writing_templates.json', 'pwa/data/writing_apply.json',
    'pwa/data/writing_apply_marks.json', 'pwa/data/yati.json',
    'tools/yati_orig_en.json',
]
total = 0
for fp in FILES:
    txt = io.open(J(fp), encoding='utf-8').read()
    orig = txt
    for topic, verb in sorted(PAIRS.items(), key=lambda x: -len(x[0])):
        for tail in TAILS:
            old = 'presents the distribution of %s%s.' % (topic, (' ' + tail) if tail else '')
            new = 'clearly illustrates how %s %s distributed.' % (topic, verb)
            txt = txt.replace(old, new)
    if txt != orig:
        with io.open(J(fp), 'w', encoding='utf-8', newline='') as f:
            f.write(txt)
        print(fp, orig.count('presents the distribution') - txt.count('presents the distribution'))
        total += 1

# hints / phrases（模板展示文案）定点替换
fp = 'pwa/data/writing_templates.json'
txt = io.open(J(fp), encoding='utf-8').read()
txt = txt.replace('用 presents the distribution of /', '用 clearly illustrates how … is distributed /')
txt = txt.replace('静态图：presents the distribution of …', '静态图：clearly illustrates how … is distributed …')
txt = txt.replace('"presents the distribution of",', '"clearly illustrates how … is distributed",')
txt = txt.replace('"presents the distribution of": "shows the distribution of / reveals the distribution of"',
                  '"clearly illustrates how … is distributed": "shows how … is distributed / reveals how … is distributed"')
with io.open(J(fp), 'w', encoding='utf-8', newline='') as f:
    f.write(txt)
print('hints/phrases cleaned; files touched:', total)
