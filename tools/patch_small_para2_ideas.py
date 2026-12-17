# -*- coding: utf-8 -*-
"""定点补丁：把第二段主体的分类思路写进 small_writing.json。

不跑 build_small_writing.py（会丢 minutes / 场景决策），只替换
func_cards 中 sw_func_p2 的 idea_groups。幂等：重复运行结果一致。
保持 CRLF 行尾（与现有文件一致）。
"""
import io
import json
import os
from small_para2_ideas import IDEAS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'pwa', 'data', 'small_writing.json')

with io.open(DATA, encoding='utf-8') as f:
    d = json.load(f)

card = next(c for c in d['func_cards'] if c['id'] == 'sw_func_p2')
old = card.get('idea_groups')
card['idea_groups'] = json.loads(json.dumps(IDEAS, ensure_ascii=False))

# 保持 CRLF：先 dump 成 LF，再整体替换为 CRLF
text = json.dumps(d, ensure_ascii=False, indent=1).replace('\n', '\r\n')
with io.open(DATA, 'w', encoding='utf-8', newline='') as f:
    f.write(text)

print('idea_groups: %s -> %d 类 / %d 条链' % (
    '已更新' if old != card['idea_groups'] else '未变',
    len(IDEAS), sum(len(g['lines']) for g in IDEAS)))
