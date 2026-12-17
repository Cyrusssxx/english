# -*- coding: utf-8 -*-
"""定点补丁：把第二段原因的分类思路写进 writing_templates.json。

不跑 rebuild_skeleton.py（会丢 scope 等展示层字段），只替换 para2_why.idea_groups。
幂等：重复运行结果一致。
"""
import io
import json
import os
from para2_ideas import IDEAS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(ROOT, 'pwa', 'data', 'writing_templates.json')

with io.open(TPL, encoding='utf-8') as f:
    d = json.load(f)

sec = next(s for s in d['sections'] if s['id'] == 'para2_why')
old = sec.get('idea_groups')
sec['idea_groups'] = json.loads(json.dumps(IDEAS, ensure_ascii=False))

with io.open(TPL, 'w', encoding='utf-8', newline='') as f:
    json.dump(d, f, ensure_ascii=False, indent=1)

print('idea_groups: %s -> %d 类 / %d 条链' % (
    '已更新' if old != sec['idea_groups'] else '未变',
    len(IDEAS), sum(len(g['lines']) for g in IDEAS)))
