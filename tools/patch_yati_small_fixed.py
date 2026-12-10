# -*- coding: utf-8 -*-
"""小作文首尾段固定模板形态：补短首段/短尾段/统一衔接词（幂等、字节级、--dry 预演）。

用户 2026-12-10 定：首段 = 问候/背景句 + 来意句（2 句）；尾段 = 客套 + 期待（2 句）；
中间段用 One point worth noting is that / Equally importantly / Finally, 三件套。
只补短段，不重写正文主体；已是两句的不动。

真源四处同步：yati_orig_en.json(blocks[].sents + v) / yati_orig_cn.py(CN[no][block][sent])
              yati_swaps.py(涉及首句时 match 前缀) / pwa/data/yati.json(重跑 build_yati_template.py)

用法: python tools/patch_yati_small_fixed.py [--dry]
"""
import json, io, os, sys, re, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN = os.path.join(ROOT, 'tools', 'yati_orig_en.json')
CNF = os.path.join(ROOT, 'tools', 'yati_orig_cn.py')
DRY = '--dry' in sys.argv

with io.open(EN, encoding='utf-8') as f:
    ORIG = json.load(f)
_spec = importlib.util.spec_from_file_location('c', CNF)
CNM = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(CNM)
CN = CNM.CN

# 首句按题型分（用户拍板）：问候/背景句，避免与原第二句来意重复
FIRST = {
    23: ('It is a great pleasure to hear from you again.', '再次收到你的来信，非常高兴。'),
    24: ('I hope this message finds you well.', '希望你一切安好。'),
    39: ('I hope this message finds you well.', '希望你一切安好。'),
    40: ('I am a regular visitor to the school reading room.', '我是学校自习室的常客。'),
    41: ('I hope this message finds you well.', '希望你一切安好。'),
    45: ('I hope this message finds you well.', '希望你一切安好。'),
    49: ('Thank you for your interest in traditional Chinese art.', '感谢你对中国传统艺术的兴趣。'),
    50: ('I hope this message finds you well.', '希望你一切安好。'),
}
# 补尾句（客套 + 期待），插到落款前一段末尾
LAST = {
    42: ('Please let me know if you have any other ideas before we finalize the plan.', '在最终确定计划前，如果你还有其他想法，请告诉我。'),
    45: ('Thank you for taking the time to consider this suggestion.', '感谢你抽出时间考虑这个建议。'),
    46: ('I would be glad to walk you through the steps beforehand if needed.', '如果需要，我很乐意事先带你熟悉一下步骤。'),
    47: ('I would appreciate it if you could let me know what you think of this idea.', '如果你能告诉我对这个想法的看法，我将非常感激。'),
    48: ('We would appreciate it if you could send your corrections before December 20.', '如果你能在 12 月 20 日前发送勘误，我们将非常感激。'),
    49: ('I hope this brief introduction proves useful for your course.', '希望这个简短的介绍对你的课程有所帮助。'),
    50: ('Thank you for sharing your experience with me.', '感谢你与我分享你的经历。'),
}
# 主体段衔接词：no -> (块索引, 句索引, 英文前缀, 中文前缀)
# 叙事/访谈式篇目只补 Beyond that / Finally，不生造 One point worth noting is that
LINK = {
    41: (2, 4, 'Finally, ', ''),                 # 中文原句已有「最后还会」，不加前缀
    45: (2, 2, 'Beyond that, ', '除此之外，'),
    47: (2, 1, 'Beyond that, ', '除此之外，'),
    48: (3, 1, 'Beyond that, ', '除此之外，'),
    50: (2, 2, 'Beyond that, ', '除此之外，'),
}
SMALL_NOS = {19, 20, 21, 22, 23, 24, 25, 26, 32, 39, 40, 41, 42, 45, 46, 47, 48, 49, 50}

HEAD_MARK = re.compile(r'^(Dear |Yours |Best|Li Ming|Notice$|Minutes|Date:|Time:|Location:|Objective:|Attendees:|Recorded by:|November|December|\d{4})')
FOOT_MARK = re.compile(r'^(Yours[ ,\uFF0C]|Best|Li Ming|Cultural|International|Recorded by:)')

changes = []
for no_s, e in ORIG.items():
    no = int(no_s)
    if no not in FIRST and no not in LAST:
        continue
    bs = e['blocks']
    body0 = 1
    while body0 < len(bs) and HEAD_MARK.match(bs[body0]['v'].strip()):
        body0 += 1
    if body0 >= len(bs):
        continue
    if no in FIRST and len(bs[body0]['sents']) == 1:
        changes.append(('FIRST', no, body0))
    if no in LAST:
        bi = len(bs) - 1
        while bi >= 0 and FOOT_MARK.match(bs[bi]['v'].strip()):
            bi -= 1
        if bi >= 0 and LAST[no][0] not in bs[bi]['v']:
            changes.append(('LAST', no, bi))

print('DRY-RUN' if DRY else 'APPLY', '变更数', len(changes))
for kind, no, bi in changes:
    en = FIRST[no][0] if kind == 'FIRST' else LAST[no][0]
    print(' ', kind, 'NO%d B%d' % (no, bi), en[:70])
if DRY:
    sys.exit(0)

# ── 落地：英文 + 中文内存同步 ──
for kind, no, bi in changes:
    b = ORIG[str(no)]['blocks'][bi]
    if kind == 'FIRST':
        b['sents'].insert(0, FIRST[no][0])
        CN[no][bi].insert(0, FIRST[no][1])
    else:
        b['sents'].append(LAST[no][0])
        CN[no][bi].append(LAST[no][1])

for no, (bi, si, prefix, cnpfx) in LINK.items():
    b = ORIG[str(no)]['blocks'][bi]
    if prefix in b['sents'][si]:
        continue
    b['sents'][si] = prefix + b['sents'][si][0].lower() + b['sents'][si][1:]
    if cnpfx and cnpfx not in CN[no][bi][si]:
        CN[no][bi][si] = cnpfx + CN[no][bi][si]

for e in ORIG.values():
    for b in e['blocks']:
        b['v'] = ' '.join(b['sents'])

# ── 断言：三方块数/句数一致，小作文词数 110–140 ──
def words(s):
    return [w for w in re.sub(r'[.,;:!?]', ' ', s).split() if w]

for no_s, e in ORIG.items():
    no = int(no_s)
    if len(CN[no]) != len(e['blocks']):
        raise SystemExit('NO%d 段数不符 en=%d cn=%d' % (no, len(e['blocks']), len(CN[no])))
    for bi, b in enumerate(e['blocks']):
        if len(CN[no][bi]) != len(b['sents']):
            raise SystemExit('NO%d B%d 句数不符 en=%d cn=%d' % (no, bi, len(b['sents']), len(CN[no][bi])))
    if no in SMALL_NOS:
        n = len(words(' '.join(b['v'] for b in e['blocks'])))
        if not (110 <= n <= 140):
            raise SystemExit('NO%d 词数越界 %d' % (no, n))

# ── 写盘 ──
with io.open(EN, 'w', encoding='utf-8', newline='\n') as f:
    f.write(json.dumps(ORIG, ensure_ascii=False, indent=1) + '\n')

with io.open(CNF, 'w', encoding='utf-8', newline='\n') as f:
    f.write('# -*- coding: utf-8 -*-\n')
    f.write('"""押题范文逐句中文译文（真源之一）。\n\n')
    f.write('对应 tools/yati_orig_en.json 的分句骨架：CN[no][block_idx][sent_idx] = 中文。\n')
    f.write('逐句中文供「点句看译文 / 整篇中文对照」使用。\n')
    f.write('中文要求：准确、完整、自然，不夹英文，不残留占位符。\n"""\n\n')
    f.write('CN = {\n')
    for no in sorted(CN):
        f.write(' %d: [\n' % no)
        for b in CN[no]:
            f.write('  [\n')
            for sent in b:
                f.write('   %s,\n' % json.dumps(sent, ensure_ascii=False))
            f.write('  ],\n')
        f.write(' ],\n')
    f.write('}\n')

print('OK 真源已写盘：%d 处首尾补句 + %d 处衔接词' % (len(changes), len(LINK)))
