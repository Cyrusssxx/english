# -*- coding: utf-8 -*-
"""把讲义 50 句的通用表达精准嵌入押题小作文范文（3 处）。
只改能一一对应、不跑题、词数 ≤140 的位置；中英真源同步。幂等。
"""
import io, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN = os.path.join(ROOT, 'tools', 'yati_orig_en.json')
CN = os.path.join(ROOT, 'tools', 'yati_orig_cn.py')

# (no, 英文 old, 英文 new, 中文 old, 中文 new)
PAIRS = [
    (32,
     'you should make a simple daily plan and put the hardest task first',
     'it is advisable to make a simple daily plan, which can help you put the hardest task first',
     '你应制定简单的每日计划，把最难的任务放在首位',
     '建议你制定简单的每日计划，这能帮助你把最难的任务放在首位'),
    (20,
     'I would highly recommend Chinese tea culture for its rich history.',
     'I would highly recommend Chinese tea culture for its rich history and cultural value.',
     '我强烈推荐中国茶文化，因为它历史悠久。',
     '我强烈推荐中国茶文化，因为它历史悠久且富有文化价值。'),
    (40,
     'Clear rules posted near the entrance would help.',
     'We could have more chances to share the room fairly if clear rules were posted.',
     '在入口附近张贴明确规定会有帮助。',
     '如果张贴明确规定，我们就能有更多机会公平使用自习室。'),
]

# ---- EN ----
with io.open(EN, encoding='utf-8', newline='') as f:
    en_s = f.read()
en_hits = []
for no, eo, en_, co, cn_ in PAIRS:
    c = en_s.count(eo)
    if c == 0:
        continue
    # v 与 sents 各存一份，命中 2 次属正常；>2 才是异常
    assert c in (1, 2), ('EN 命中异常', no, c, eo)
    en_s = en_s.replace(eo, en_)
    en_hits.append(no)
with io.open(EN, 'w', encoding='utf-8', newline='') as f:
    f.write(en_s)

# ---- CN ----
with io.open(CN, encoding='utf-8', newline='') as f:
    cn_s = f.read()
cn_hits = []
for no, eo, en_, co, cn_ in PAIRS:
    c = cn_s.count(co)
    if c == 0:
        continue
    assert c in (1, 2), ('CN 命中异常', no, c, co)
    cn_s = cn_s.replace(co, cn_)
    cn_hits.append(no)
with io.open(CN, 'w', encoding='utf-8', newline='') as f:
    f.write(cn_s)

assert en_hits == cn_hits, ('EN/CN 命中不一致', en_hits, cn_hits)
print('embedded 50-sentence wording into NO' + '/NO'.join(map(str, en_hits)) or 'nothing to embed')
