# -*- coding: utf-8 -*-
"""【2026-12-11 已废弃，勿重跑】用户随后明确要保留 invite/notice 的
"As for the planned event, the main arrangements are as follows."，真源已恢复此句；
重跑本脚本会把这句再次替换掉。保留文件仅作历史记录。

整信第二段过渡句去空泛：把「如下/值得注意」式引出换成带具体信息的句子（幂等）。

2026-12-11 用户反馈：
  invite/notice 的 p2s1 = "As for the planned event, the main arrangements are as follows."
  紧接 "One point worth noting is that..."，两句都在引出下文，冗余。
  其余 8 型虽带具体对象，但 congrats/intro 的 "several aspects of this matter" 仍空泛。
改法：保留 8 句位与三衔接词，只换 p2s1 的 en/cn；句子自带信息，不再空喊「如下」。
真源：tools/letter_skeleton.py 的 SKELETON_LETTERS（场景范文 SKELETON_VARIANTS 不动）。

定位用整行 [src, en, cn] 精确匹配：同文 en 在场景范文也出现，靠 cn/src 区分，避免误伤。
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(ROOT, 'tools', 'letter_skeleton.py')

# src -> (旧 en, 新 en, 旧 cn, 新 cn)
REPL = {
    'advice|p2s1#1': (
        "To put these ideas into concrete terms, the proposed measures are outlined below.",
        "Many students find these steps easy to follow once they get started.",
        "为将这些想法落到实处，具体举措列述如下。",
        "很多同学一旦开始就会发现这几步很容易上手。"),
    'invite|p2s1#2': (
        "As for the planned event, the main arrangements are as follows.",
        "The contest is open to all students and promises to be both lively and rewarding.",
        "至于本次活动，具体安排如下。",
        "比赛面向全体学生，必将热闹而有益。"),
    'thanks|p2s1#0': (
        "To be more specific, several aspects of your kindness warrant my particular appreciation.",
        "Your support made every difference during those busy weeks.",
        "具体而言，你的多方面善意格外值得我由衷感激。",
        "那些忙碌的日子里，你的支持至关重要。"),
    'congrats|p2s1#0': (
        "To be more specific, several aspects of this matter warrant your attention.",
        "Word of your success spread quickly among all of us.",
        "具体而言，此事有几个方面值得你关注。",
        "你成功的消息很快在我们中间传开。"),
    'apology|p2s1#0': (
        "To provide you with a candid account, the circumstances are detailed as follows.",
        "I know how much you were counting on me that day.",
        "为向你如实说明情况，具体缘由详陈如下。",
        "我知道那天你对我寄予了多大期望。"),
    'complaint|p2s1#0': (
        "To present the matter clearly, the relevant details are outlined below.",
        "I have tried to resolve this on my own, but to no avail.",
        "为清楚陈述此事，相关细节列述如下。",
        "我曾试图自己解决，但没有结果。"),
    'intro|p2s1#0': (
        "To be more specific, several aspects of this matter warrant your attention.",
        "It brings together traditional skills that are rarely seen today.",
        "具体而言，此事有几个方面值得你关注。",
        "它汇集了如今已不多见的传统技艺。"),
    'notice|p2s1#2': (
        "As for the planned event, the main arrangements are as follows.",
        "The contest is open to every student, and all are welcome to take part.",
        "现将本次活动的具体安排通知如下。",
        "请提前十分钟到达，以便一切准时开始。"),
    'inquire|p2s1#0': (
        "To be more specific, I would be genuinely grateful for your valuable insight regarding the following points.",
        "I am writing at a friend's suggestion, as you know this area far better than I do.",
        "具体而言，对于以下几点，若能得到您的宝贵指点我将不胜感激。",
        "我经朋友建议写信，你的建议对我意义重大。"),
    'opinion|p2s1#0': (
        "From my perspective, several distinct dimensions of your work resonate particularly strongly with me.",
        "Your story stayed with me long after I finished reading it.",
        "在我看来，你的作品中有几个鲜明维度引起了我强烈的共鸣。",
        "读完之后，你的故事仍久久萦绕在我心头。"),
}

s = io.open(SK, encoding='utf-8').read()
lines = s.split('\n')
orig_lines = list(lines)
# 幂等检测：所有新串已在且旧串全无 → 已替换过
if all(new_en in s for (_, new_en, _, _) in REPL.values()):
    print('已替换过，无需改动')
    raise SystemExit(0)
n = 0
# 信型块边界：SKELETON_LETTERS 内 'xxx': { 起，到下一个 'xxx': { 或 LETTER_TOPIC_DEFS 止
TYPE_KEYS = ['advice', 'invite', 'thanks', 'congrats', 'apology', 'complaint',
             'intro', 'notice', 'inquire', 'opinion']


def block_range(tid):
    # 段边界：只在 SKELETON_LETTERS = { ... } 内找，排除 SKELETON_VARIANTS 的同名键
    sidx = next(i for i, l in enumerate(lines) if l.startswith('SKELETON_LETTERS = {'))
    eidx = next(i for i, l in enumerate(lines) if l.startswith('LETTER_TOPIC_DEFS'))
    starts = [i for i, l in enumerate(lines[sidx:eidx], sidx)
              if l.strip().startswith("'%s':" % tid)]
    if len(starts) != 1:
        raise SystemExit('信型 %s 块起点 %d 个' % (tid, len(starts)))
    a = starts[0]
    later = []
    for t in TYPE_KEYS:
        later += [i for i, l in enumerate(lines[a + 1:eidx], a + 1)
                  if l.strip().startswith("'%s':" % t)]
    return (a, min(later) if later else eidx)


for key, (old_en, new_en, old_cn, new_cn) in REPL.items():
    tid, src = key.split('|')
    a, b = block_range(tid)
    hits = [i for i in range(a, b) if lines[i].strip().startswith("['%s'" % src)
            and old_en in lines[i] and old_cn in lines[i]]
    if len(hits) != 1:
        raise SystemExit('%s 命中 %d 行，应为 1（块 %d:%d）' % (key, len(hits), a, b))
    i = hits[0]
    lines[i] = lines[i].replace(old_en, new_en).replace(old_cn, new_cn)
    n += 1

if lines != orig_lines:
    io.open(SK, 'w', encoding='utf-8', newline='').write('\n'.join(lines))
print('过渡句替换 %d 型（只动整信 rows，场景范文未碰）' % n)
