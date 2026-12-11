# -*- coding: utf-8 -*-
"""把 patch_defaults_neutral.py 的真源改动定点同步到 small_writing.json（幂等）。

只改 func_defaults 全表 + func_cards 里命中的句子/def，绝不整体覆盖 func_cards
（hidden 标记 / rank / 去重补丁都在 JSON 里，不在真源，整体覆盖会全丢）。
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'pwa', 'data', 'small_writing.json')
d = json.loads(io.open(P, encoding='utf-8', newline='').read())

# 1) 全局默认词表整表同步（真源已改好，这张表无运行时补丁）
import importlib.util
spec = importlib.util.spec_from_file_location('swe', os.path.join(ROOT, 'tools', 'small_writing_extra.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
d['func_defaults'] = m.FUNC_DEFAULTS

n = 0

# 幂等检测：全局默认已是新值、且骨架里旧串已消失 → 已替换过
all_sents = [s.get('en', '') for c in d.get('func_cards', [])
             for s in c.get('skeletons', []) + c.get('pool', [])]
if d['func_defaults']['topic']['en'] == 'this event' and \
        not any('As {{problem}} becomes increasingly severe' in x for x in all_sents):
    print('已替换过，无需改动')
    raise SystemExit(0)


def walk_cards():
    for c in d.get('func_cards', []):
        for s in c.get('skeletons', []):
            yield c, s, 'skel'
        for s in c.get('pool', []):
            yield c, s, 'pool'


def sub_field(field, old, new, expect=1):
    global n
    got = 0
    for c, s, kind in walk_cards():
        if old in str(s.get(field, '')):
            s[field] = s[field].replace(old, new)
            got += 1
    if got != expect:
        raise SystemExit('字段 %s 命中数不符（期望 %d 实际 %d）: %s' % (field, expect, got, old[:80]))
    n += got


def sub_def(token, old_en, new_en, old_cn, new_cn, expect=1):
    global n
    got = 0
    for c, s, kind in walk_cards():
        df = s.get('def') or {}
        v = df.get(token)
        if v and v.get('en') == old_en and v.get('cn') == old_cn:
            v['en'], v['cn'] = new_en, new_cn
            got += 1
    if got != expect:
        raise SystemExit('def %s 命中数不符（期望 %d 实际 %d）' % (token, expect, got))
    n += got


# 2) 句子与自带 def 定点替换（不碰 hidden/rank）
sub_field('en', 'As {{problem}} becomes increasingly severe', 'As {{social_issue}} becomes increasingly severe')
sub_field('cn', '随着{{problem}}日益严重', '随着{{social_issue}}日益严重')
sub_field('en', 'I am very glad to hear that {{topic}}.', 'I am very glad to hear that you are interested in {{topic}}.')
sub_field('cn', '很高兴得知{{topic}}。', '很高兴得知你对{{topic}}感兴趣。')
sub_field('en', 'majoring in {{topic}}.', 'majoring in {{major}}.')

# 自带 def 写死值（逐句 def 会压过全局，必须一并改）
sub_def('action', 'starting your job search', 'improving your English', '开始求职', '提高你的英语水平', expect=2)
sub_def('result', 'decide where you would like to work', 'make steady progress', '决定想去哪里工作', '稳步进步', expect=1)
sub_def('topic', 'organize a charity sale on campus', 'organize a campus reading event', '在校内组织一场义卖', '在校内组织一场读书活动', expect=1)
# 句池那条 prep/result 也是求职语境，一并改
sub_def('prep', 'learning about different cities in China', 'learning about the basics', '了解中国不同城市', '了解基础知识', expect=1)
sub_def('result', 'you can decide where you would like to work', 'you can make steady progress', '决定想去哪里工作', '稳步进步', expect=1)

# 3) 校验：hidden 数量不许变
hidden = [sum(1 for s in c.get('pool', []) if s.get('hidden')) for c in d['func_cards']]
if hidden != [33, 1, 1]:
    raise SystemExit('hidden 标记被破坏: %s' % hidden)

io.open(P, 'w', encoding='utf-8', newline='').write(
    json.dumps(d, ensure_ascii=False, indent=1).replace('\r\n', '\n').replace('\n', '\r\n'))
print('定点替换 %d 处，hidden 保持 %s' % (n, hidden))
