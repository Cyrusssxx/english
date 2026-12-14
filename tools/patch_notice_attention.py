# -*- coding: utf-8 -*-
"""通知弹药池补「事项类」呼告开头 + NO48 首句换成受众精准版。
幂等。
- p1s1 / func_cards 加：Attention all students concerned about {{topic}} on campus!
  （concerned about 覆盖纠错/变更/投诉等事项类通知，与 interested in 的活动类分工）
- NO48 首句 The International Student Office is preparing... →
  Attention all international students using the English campus map!
"""
import io, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SW = os.path.join(ROOT, 'pwa', 'data', 'small_writing.json')
EN = os.path.join(ROOT, 'tools', 'yati_orig_en.json')
CN = os.path.join(ROOT, 'tools', 'yati_orig_cn.py')

NEW_EN = 'Attention all students concerned about {{topic}} on campus!'
NEW_CN = '校园里所有关注{{topic}}的同学请注意！'

with io.open(SW, encoding='utf-8', newline='') as f:
    sw = json.load(f)

changed = []
# 1. p1s1 句库
b = next(x for x in sw['banks'] if x['id'] == 'p1s1')
if not any(it['en'] == NEW_EN for it in b['items']):
    b['items'].append({'en': NEW_EN, 'cn': NEW_CN, 'tier': 'ammo',
                       'must': False, 'freq': 2, 'tag': '通知概况'})
    changed.append('p1s1')

# 2. func_cards 第一段 pool
for fc in sw.get('func_cards', []):
    if '第一段' in fc.get('title', ''):
        pool = fc.get('pool', [])
        if not any(isinstance(x, dict) and x.get('en') == NEW_EN for x in pool):
            pool.append({'en': NEW_EN, 'cn': NEW_CN, 'tag': '通知概况',
                         'cat': '通知概况+目的', 'freq': 2, 'hidden': True})
            changed.append('func_cards:' + fc['title'])

with io.open(SW, 'w', encoding='utf-8', newline='') as f:
    json.dump(sw, f, ensure_ascii=False, indent=1)
    f.write('\n')

# 3. NO48 首句（真源 en v + sents，cn v）
OLD48 = 'The International Student Office is preparing a new edition of the English campus map.'
NEW48 = 'Attention all international students using the English campus map!'
OLD48CN = '国际学生办公室正在制作新版英文校园地图。'
NEW48CN = '所有使用英文校园地图的国际学生请注意！'

with io.open(EN, encoding='utf-8', newline='') as f:
    en = f.read()
c = en.count(OLD48)
if c:
    assert c in (1, 2), ('EN48 命中异常', c)
    en = en.replace(OLD48, NEW48)
    with io.open(EN, 'w', encoding='utf-8', newline='') as f:
        f.write(en)
    changed.append('NO48-en')

with io.open(CN, encoding='utf-8', newline='') as f:
    cn = f.read()
c = cn.count(OLD48CN)
if c:
    assert c in (1, 2), ('CN48 命中异常', c)
    cn = cn.replace(OLD48CN, NEW48CN)
    with io.open(CN, 'w', encoding='utf-8', newline='') as f:
        f.write(cn)
    changed.append('NO48-cn')

print('patched:', ', '.join(changed) if changed else 'nothing (already applied)')
