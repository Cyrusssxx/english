# -*- coding: utf-8 -*-
"""按 4.27 真题带练 14 篇范文重写 p1 开头 / p3 结尾骨架。

开头（2026-12-18 统一形式）= 称呼 + 「It gives me great pleasure to + 来意」+ 「I would like to + 双动作目的」
6 套全部同形式，固定两句正文，方便一天速成。
结尾 = 情感/请求句 + I am looking forward to hearing from you soon + 落款
不复活 I am writing to；p2 不动。同步真源 small_writing_extra.py + JSON。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NL = chr(10)

P1 = [
    {'name': '建议信', 'tip': '回复朋友 / 学弟学妹 · 身份开头 + 高兴得知 + 双动作目的',
     'en': 'Dear {{name}},' + NL + 'As a student in our department, it gives me great pleasure to learn that you are seeking advice on {{topic}}. I would like to offer some practical suggestions and tell you what has worked for me.',
     'cn': '亲爱的{{name}}：' + NL + '作为我们系的学生，很高兴得知你正就{{topic}}寻求建议。我想提供几条实用建议，并说说我的有效做法。',
     'def': {'name': {'en': 'Jack', 'cn': '杰克'},
             'topic': {'en': 'how to improve your English', 'cn': '如何提高英语'}}},
    {'name': '通知邀请', 'tip': '学生会办活动 · 身份开头 + 高兴通知 + 双动作目的',
     'en': 'Notice' + NL + 'As a student in our department, it gives me great pleasure to inform you that {{activity}} will be held in our university. I would like to explain the arrangements and encourage you to take part.',
     'cn': '通知' + NL + '作为我们系的学生，很高兴通知大家，我校将举办{{activity}}。我想向大家说明安排，并鼓励大家参加。',
     'def': {'activity': {'en': 'the Traditional Culture Week', 'cn': '传统文化周'}}},
    {'name': '倡议书', 'tip': '呼吁低碳 / 节约 · 身份开头 + 高兴分享 + 双动作号召',
     'en': 'Dear fellow students,' + NL + 'As a student in our department, it gives me great pleasure to share my thoughts on {{problem}} with you. I would like to call on everyone to take action and make small changes starting today.',
     'cn': '亲爱的同学们：' + NL + '作为我们系的学生，很高兴和大家分享我对{{problem}}的看法。我想号召大家行动起来，从今天做起。',
     'def': {'problem': {'en': 'environmental pollution', 'cn': '环境污染'}}},
    {'name': '邀请信', 'tip': '主动邀请 · 身份开头 + 高兴邀请 + 双动作目的',
     'en': 'Dear {{name}},' + NL + 'As a student in our department, it gives me great pleasure to invite you to {{activity}}. I would like to share the details with you and explain the arrangements.',
     'cn': '亲爱的{{name}}：' + NL + '作为我们系的学生，很高兴邀请你参加{{activity}}。我想向你说明细节和安排。',
     'def': {'name': {'en': 'Jack', 'cn': '杰克'},
             'activity': {'en': 'an English speech contest', 'cn': '一场英语演讲比赛'}}},
    {'name': '推荐信', 'tip': '主动推荐 · 身份开头 + 高兴推荐 + 双动作目的',
     'en': 'Dear {{name}},' + NL + 'As a student in our department, it gives me great pleasure to recommend {{item}} to you. I would like to explain the reasons and share my personal experience with it.',
     'cn': '亲爱的{{name}}：' + NL + '作为我们系的学生，很高兴向你推荐{{item}}。我想说明推荐理由，并分享我的亲身体验。',
     'def': {'name': {'en': 'Jack', 'cn': '杰克'},
             'item': {'en': 'a useful book', 'cn': '一本有用的书'}}},
    {'name': '询问信', 'tip': '主动询问 · 身份开头 + 高兴来信 + 双动作目的',
     'en': 'Dear {{name}},' + NL + 'As a student in our department, it gives me great pleasure to write to you about {{topic}}. I would like to ask for some information and seek your advice on how to proceed.',
     'cn': '亲爱的{{name}}：' + NL + '作为我们系的学生，很高兴就{{topic}}写信给你。我想询问一些信息，并请教你接下来该怎么做。',
     'def': {'name': {'en': 'Jack', 'cn': '杰克'},
             'topic': {'en': 'the training program', 'cn': '培训项目'}}},
]

P3 = [
    {'name': '建议信', 'tip': '建议有用 + 追问 + 期待回信，固定两句正文',
     'en': 'I hope these suggestions prove practical, and please let me know if you have any questions. I am looking forward to hearing from you soon.' + NL + 'Yours sincerely,' + NL + 'Li Ming',
     'cn': '希望这些建议切实可行，如有问题请告诉我。期待很快收到你的回信。' + NL + '你真诚的，' + NL + '李明'},
    {'name': '通知邀请', 'tip': '恳请接受 + 期待回信，固定两句正文',
     'en': 'We would appreciate it very much if you could accept our invitation. I am looking forward to hearing from you soon.' + NL + 'The Student Union',
     'cn': '如蒙应邀，我们将不胜感激。期待很快收到你的回信。' + NL + '学生会'},
    {'name': '倡议书', 'tip': '呼吁同行 + 共同目标，固定两句正文',
     'en': 'I hope everyone can join us in this meaningful cause. Together, we can build a greener and more sustainable campus.' + NL + 'Yours,' + NL + 'Li Ming',
     'cn': '希望大家都能加入这项有意义的事业。齐心协力，我们就能建设更绿色、更可持续的校园。' + NL + '你的，' + NL + '李明'},
    {'name': '邀请信', 'tip': '期待参加 + 期待回信，固定两句正文',
     'en': 'I would be delighted if you could join us. I am looking forward to hearing from you soon.' + NL + 'Yours sincerely,' + NL + 'Li Ming',
     'cn': '如果你能参加，我会非常高兴。期待很快收到你的回信。' + NL + '你真诚的，' + NL + '李明'},
    {'name': '推荐信', 'tip': '推荐有用 + 期待回信，固定两句正文',
     'en': 'I hope my recommendation will be helpful to you. I am looking forward to hearing from you soon.' + NL + 'Yours sincerely,' + NL + 'Li Ming',
     'cn': '希望我的推荐对你有帮助。期待很快收到你的回信。' + NL + '你真诚的，' + NL + '李明'},
    {'name': '询问信', 'tip': '感谢协助 + 期待回信，固定两句正文',
     'en': 'Thank you in advance for your time and assistance. I am looking forward to hearing from you soon.' + NL + 'Yours sincerely,' + NL + 'Li Ming',
     'cn': '提前感谢你的时间与协助。期待很快收到你的回信。' + NL + '你真诚的，' + NL + '李明'},
]


def wc(s):
    return len(re.findall(r"[A-Za-z0-9'-]+", s))


def check(sks):
    errs = []
    for s in sks:
        lines = [x.strip() for x in s['en'].split(NL)]
        prose = [x for x in lines if x and not re.match(r'^(Dear|Notice|Yours|Li Ming|The Student)', x)]
        parts = [x.strip() for x in '. '.join(prose).split('. ') if x.strip()]
        if len(parts) != 2:
            errs.append(s['name'] + ' 正文句数 ' + str(len(parts)))
        for p in parts:
            if wc(p) > 22:
                errs.append(s['name'] + ' 超22词(' + str(wc(p)) + '):' + p)
        if 'I am writing to' in s['en']:
            errs.append(s['name'] + ' 复活禁用句式')
        toks = set(re.findall(r'\{\{(\w+)\}\}', s['en'])) | set(re.findall(r'\{\{(\w+)\}\}', s['cn']))
        if toks != set((s.get('def') or {}).keys()):
            errs.append(s['name'] + ' 占位符/def 不齐: ' + str(toks ^ set(s.get('def') or {})))
    if errs:
        raise SystemExit('校验失败:\n' + '\n'.join(errs))


check(P1)
check(P3)
assert sum('I am looking forward to hearing from you soon' in s['en'] for s in P3) >= 5

SRC = os.path.join(HERE, 'small_writing_extra.py')
src_lines = open(SRC, encoding='utf-8').read().split(NL)
starts = [i for i, l in enumerate(src_lines) if l.strip() == "'skeletons': ["]
assert len(starts) == 3, starts

def src_block(sks):
    body = json.dumps(sks, ensure_ascii=False, indent=1).split(NL)
    return ['            ' + line for line in body]

for idx, sks in ((2, P3), (0, P1)):  # 从后往前替换，避免前面行号漂移
    st = starts[idx]
    en = next(j for j in range(st + 1, len(src_lines)) if src_lines[j].strip() == '],')
    block = src_block(sks)
    block[0] = block[0].lstrip()
    block[-1] = block[-1] + ','
    src_lines[st:en + 1] = ["        'skeletons': " + block[0]] + block[1:-1] + ['        ],']
open(SRC, 'w', encoding='utf-8', newline='\n').write(NL.join(src_lines))
print('source updated:', SRC)

OUT = os.path.join(HERE, '..', 'pwa', 'data', 'small_writing.json')
data = json.load(open(OUT, encoding='utf-8'))
for cid, sks in (('sw_func_p1', P1), ('sw_func_p3', P3)):
    card = next(c for c in data['func_cards'] if c['id'] == cid)
    card['skeletons'] = sks
text = json.dumps(data, ensure_ascii=False, indent=1)
with open(OUT, 'w', encoding='utf-8', newline='') as f:
    f.write(text.replace(NL, '\r\n') + '\r\n')
print('json updated:', OUT)
print('p1/p3 各 6 套：背景句 + 双动作目的句 / 情感句 + 万能期待回信句，≤22词，禁用句式零命中')
