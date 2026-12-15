# -*- coding: utf-8 -*-
"""清理固定句式残留 guidance / phrases / alts（2026-12-16）"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'pwa', 'data')

# 1) writing_templates.json：phrases / alts 删旧键
fp = os.path.join(DATA, 'writing_templates.json')
d = json.load(io.open(fp, encoding='utf-8'))
s = next(x for x in d['sections'] if x.get('id') == 'chart_static')
s['phrases'] = [[k, v] for k, v in s['phrases'] if k != 'comes last at']
for key in ('alts',):
    for holder in [s] + s.get('skeletons', []):
        if isinstance(holder.get(key), dict):
            holder[key].pop('comes last at', None)
with io.open(fp, 'w', encoding='utf-8', newline='') as f:
    json.dump(d, f, ensure_ascii=False, indent=1); f.write('\n')
print('WT phrases/alts cleaned')

# 2) writing_apply.json：两类模板残留
fp = os.path.join(DATA, 'writing_apply.json')
t = io.open(fp, encoding='utf-8').read()

OLD_GUIDE = '静态图、占比分布 → 用**静态骨架**：presents …；To be specific 后 item1 accounts for … / 后两项 at … respectively / item4 comes last at …；末句 It is apparent from the statistics that + 社会现象。'
NEW_GUIDE = '静态图、占比分布 → 用**静态骨架**：clearly illustrates how … is distributed；To be specific 后固定为 item1 takes the lead, accounting for … / followed by item2 和 item3 chosen by … respectively / item4 comes last, making up …；末句 It is apparent from the statistics that + 社会现象。'
n1 = t.count(OLD_GUIDE)
t = t.replace(OLD_GUIDE, NEW_GUIDE)

OLD_EX = 'To be specific, {{item1}} accounts for {{percent1}}, followed by {{item2}} and {{item3}} at {{percent2}} and {{item3}} respectively, while {{item4}} comes last at {{percent4}}.'
OLD_EX2 = 'To be specific, {{item1}} accounts for {{percent1}}, followed by {{item2}} and {{item3}} at {{percent2}} and {{percent3}} respectively, while {{item4}} comes last at {{percent4}}.'
NEW_EX = 'To be specific, {{item1}} takes the lead, accounting for {{percent1}}, followed by {{item2}} and {{item3}} chosen by {{percent2}} and {{percent3}} respectively, while {{item4}} comes last, making up {{percent4}}.'
n2 = t.count(OLD_EX) + t.count(OLD_EX2)
t = t.replace(OLD_EX, NEW_EX).replace(OLD_EX2, NEW_EX)

if n1 or n2:
    io.open(fp, 'w', encoding='utf-8', newline='').write(t)
print('AP guide=%d example=%d' % (n1, n2))
