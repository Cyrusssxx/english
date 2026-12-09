# -*- coding: utf-8 -*-
"""
清除小作文模板库 / 押题范文 / 真题示范文里的低阶开头 I am writing to。
用模板库已有的高级来意句替换，并从押题小作文挑好句补进 func_cards pool。

字节级定点替换，不整篇重跑构建链（重跑会丢场景决策/高亮键）。
幂等：替换后重跑 --dry 应为 0 处。

用法：python tools/clean_iwt.py [--dry]
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRY = '--dry' in sys.argv


def P(old, new):
    return (old, new)


# ── 模板库真源 + 产物通用替换 ─────────────────────────────
COMMON = [
    # 说明文字
    P('（I am writing to…）', '（This letter concerns... / I would like to...）'),
    P('统一 I am writing to...', '统一 This letter concerns... / I would like to...'),
    P('来意句用 <b>I am writing to you regarding the matter of {{topic}}.</b>（万能）',
      '来意句用 <b>This letter concerns {{topic}}, and I would appreciate your thoughts on it.</b>（万能）'),
    P("'I am writing to you regarding the matter of {{topic}}.': 'I am writing to you about {{topic}} / This letter is intended to discuss {{topic}}.'",
      "'This letter concerns {{topic}}, and I would appreciate your thoughts on it.': 'This letter is intended to discuss {{topic}} / I would like to discuss {{topic}}.'"),
    P('I am writing to ...（单一型：invite you to / make a complaint about ...；结合型：introduce {{topic}} and invite you to {{join}} it）',
      'I would like to ... / This letter concerns ...（单一型：invite you to / lodge a complaint about ...；结合型：introduce {{topic}} and invite you to {{join}} it）'),
    # banks 来意句
    P('I am writing to share with you several reflective thoughts on {{topic}}.',
      'I would like to share with you several reflective thoughts on {{topic}}.'),
    P('I am writing to express my profound gratitude for the generous assistance you have extended to me.',
      'Please allow me to express my profound gratitude for the generous assistance you have extended to me.'),
    P("On behalf of the Students' Union, I am writing to invite you to {{join}} {{topic}}.",
      "On behalf of the Students' Union, I would like to invite you to {{join}} {{topic}}."),
    P("On behalf of the Students' Union, I am writing to inform you of the details of {{topic}}.",
      "On behalf of the Students' Union, I would like to inform you of the details of {{topic}}."),
    P('I am writing to introduce {{topic}} and invite you to {{join}} it.',
      'I would like to introduce {{topic}} and invite you to {{join}} it.'),
    P('I hope this message finds you well. I am writing to {{purpose}} about {{topic}}.',
      'I hope this message finds you well. I would like to {{purpose}} about {{topic}}.'),
    P('I am writing to offer you some practical suggestions on {{topic}}.',
      'I would like to offer you some practical suggestions on {{topic}}.'),
    P('I am writing to share several practical suggestions on {{topic}}.',
      'I would like to share several practical suggestions on {{topic}}.'),
    P('To help you {{goal}}, I am writing to share several practical suggestions.',
      'To help you {{goal}}, I would like to share several practical suggestions.'),
    # banks[1]/items[0] 超长例句中嵌
    P('I am writing to you regarding the matter of my sincere thanks for your warm reception during my stay in the United States and my invitation for you to visit China in due course.',
      'This letter concerns my sincere thanks for your warm reception during my stay in the United States and my invitation for you to visit China in due course.'),
    P('I am writing to invite you to take part in our upcoming online meeting about study and campus life at our university.',
      'It gives me great pleasure to invite you to take part in our upcoming online meeting about study and campus life at our university.'),
    # 中文译文同步
    # marks 里填槽句被拆成多段，前半单独成 span
    P('I am writing to share with you several reflective thoughts on ',
      'I would like to share with you several reflective thoughts on '),
    P('借此信，我想就{{topic}}与你交流几点思考。', '我想就{{topic}}与你交流几点思考。'),
    P('我写此信，旨在对你给予我的无私帮助表达由衷的谢意。', '请允许我对你给予我的无私帮助表达由衷的谢意。'),
    P('我写信想就{{topic}}分享几条实用建议。', '我想就{{topic}}分享几条实用建议。'),
    P('很高兴得知你计划{{task}}。为了帮你{{goal}}，我写信分享几条实用建议。',
      '很高兴得知你计划{{task}}。为了帮你{{goal}}，我想分享几条实用建议。'),
    P('我代表学生会写信邀请你参加{{topic}}。', '我代表学生会邀请你参加{{topic}}。'),
    P('我代表学生会写信通知你{{topic}}的具体安排。', '我代表学生会通知你{{topic}}的具体安排。'),
    P('我写信是想向你介绍{{topic}}，并邀请你参加。', '我想向你介绍{{topic}}，并邀请你参加。'),
    P('展信好。我写信是想就{{topic}}{{purpose}}。', '展信好。我想就{{topic}}{{purpose}}。'),
    P('亲爱的{{name}}：\n我写信是想', '亲爱的{{name}}：\n我想'),
    P('我想和你分享我对{{topic}}的几点看法。', '我想就{{topic}}分享几点看法。'),
]

# ── 仅真源（注释行）─────────────────────────────────────
SRC_ONLY = [
    P('# （⚠ 反面教材：I am writing to ... 是中国考生最泛滥的低阶开头，阅卷老师看腻了——',
      '# （⚠ 反面教材已清除：I am writing to ... 是中国考生最泛滥的低阶开头，阅卷老师看腻了——'),
]

# ── 押题范文：英文 + 中文 ─────────────────────────────────
YATI = [
    P('I am writing to offer some advice on managing your time at university.',
      'I would like to offer some advice on managing your time at university.'),
    P('I am writing to offer some suggestions.', 'I would like to offer some suggestions.'),
    P('I am writing to recommend ChatGPT to you.', 'I would like to recommend ChatGPT to you.'),
    P('I am writing to introduce our campus English Corner and invite you to join us.',
      'I would like to introduce our campus English Corner and invite you to join us.'),
    P('I am writing to tell you more about our peer mentoring program for new students.',
      'I would like to tell you more about our peer mentoring program for new students.'),
    P('I am writing to express my gratitude for your kind assistance during my summer study program abroad.',
      'Please allow me to express my gratitude for your kind assistance during my summer study program abroad.'),
    P('I am writing to apologize for being unable to pick you up at the airport this Saturday.',
      'It is with great regret that I write to apologize for being unable to pick you up at the airport this Saturday.'),
    P('I am writing to complain about the seat occupation in the reading room.',
      'It is with great regret that I write to lodge a formal complaint about the seat occupation in the reading room.'),
    P('I am writing to apply for a volunteer position at the Center for Cultural Interchange.',
      'I would like to apply for a volunteer position at the Center for Cultural Interchange.'),
    # 中文
    P('我写信是想就如何管理大学时间给你一些建议。', '我想就如何管理大学时间给你一些建议。'),
    P('我写信是想提几点建议。', '我想提几点建议。'),
    P('得知你在寻找人工智能学习工具，我写信向你推荐ChatGPT。', '得知你在寻找人工智能学习工具，我想向你推荐ChatGPT。'),
    P('我写信是想介绍我们的校园英语角，并邀请您参加。', '我想介绍我们的校园英语角，并邀请您参加。'),
    P('我写信是想更多介绍我们为新生设立的朋辈指导项目。', '我想多介绍一些我们为新生设立的朋辈指导项目。'),
    P('我写信是为了感谢您在我海外暑期学习项目期间给予的热情帮助。',
      '请允许我感谢您在我海外暑期学习项目期间给予的热情帮助。'),
    P('我写信是想为这周六没能去机场接你道歉。', '很遗憾，这周六我无法去机场接你，特此致歉。'),
    P('我写信是想投诉阅览室的占座现象。', '很遗憾，我要就阅览室的占座现象提出正式投诉。'),
    # 替换句备选（yati_swaps）
    P('Since you are looking for AI learning tools, I am writing to recommend ChatGPT.',
      'Since you are looking for AI learning tools, I would like to recommend ChatGPT.'),
    P('You mentioned that you need an AI learning tool, so I am writing to suggest ChatGPT.',
      'You mentioned that you need an AI learning tool, so I would like to suggest ChatGPT.'),
    P('I am writing to say how sorry I am that I cannot meet you at the airport this Saturday.',
      'It is with great regret that I write to say how sorry I am that I cannot meet you at the airport this Saturday.'),
    P('I am writing to thank you for your generous help during my summer program abroad.',
      'Please allow me to thank you for your generous help during my summer program abroad.'),
    P('I am writing to tell you about our campus English Corner and invite you to take part.',
      'I would like to tell you about our campus English Corner and invite you to take part.'),
    P('I am writing to draw your attention to the occupied seats in the reading room.',
      'It is with great regret that I write to draw your attention to the occupied seats in the reading room.'),
    P('既然你在寻找AI学习工具，我写信向你推荐ChatGPT。', '既然你在寻找AI学习工具，我想向你推荐ChatGPT。'),
    P('你提到需要一款AI学习工具，因此我写信推荐ChatGPT。', '你提到需要一款AI学习工具，因此我想推荐ChatGPT。'),
    P('作为一名英语专业的大学生，我写信申请文化交流中心的志愿者岗位。',
      '作为一名英语专业的大学生，我想申请文化交流中心的志愿者岗位。'),
]

# ── 真题示范文 ───────────────────────────────────────────
APPLY = [
    P('I am writing to express my profound gratitude for the generous assistance you have extended to me.',
      'Please allow me to express my profound gratitude for the generous assistance you have extended to me.'),
    P('I am writing to share with you several reflective thoughts on {{topic}}.',
      'I would like to share with you several reflective thoughts on {{topic}}.'),
    P('I am writing to share with you several reflective thoughts on your travel video',
      'I would like to share with you several reflective thoughts on your travel video'),
]

TARGETS = [
    ('tools/build_small_writing.py', COMMON),
    ('tools/small_writing_extra.py', COMMON + SRC_ONLY),
    ('pwa/data/small_writing.json', COMMON),
    ('tools/yati_orig_en.json', YATI),
    ('tools/yati_orig_cn.py', YATI),
    ('pwa/data/small_apply.json', APPLY),
    ('pwa/data/small_apply_marks.json', APPLY),
    ('tools/yati_swaps.py', YATI),
]


def main():
    total = 0
    for rel, pairs in TARGETS:
        fp = os.path.join(ROOT, rel)
        s = io.open(fp, encoding='utf-8').read()
        n = 0
        for old, new in pairs:
            c = s.count(old)
            if c:
                if not DRY:
                    s = s.replace(old, new)
                n += c
        if n:
            print('%-42s %d' % (rel, n))
            if not DRY:
                io.open(fp, 'w', encoding='utf-8', newline='').write(s)
        total += n
    print('总计：%d 处%s' % (total, '（dry）' if DRY else ''))


if __name__ == '__main__':
    main()
