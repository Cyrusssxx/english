# -*- coding: utf-8 -*-
"""小作文带练补 5 年（2020/2021/2022/2023/2025）。

讲义 PDF《小作文代表性真题带练 V4》只覆盖 7 篇（2010/2013/2014/2017/2018/2019/2024），
这 5 年按同一个五步格式补入：
- 题干 / 中文 / 原稿（pdfEn/pdfCn）：取自 pwa/data/{year}.json 的 Part A 真题与真题范文；
- 第一、二、三、四、五步讲解与模板替换版：按本站《小作文功能句库》骨架重写，
  [[ ]] 内为模板骨架，其余是按题目填的内容，中文逐句对照。
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PWA = os.path.join(ROOT, 'pwa')


def _year(y):
    with io.open(os.path.join(PWA, 'data', '%d.json' % y), encoding='utf-8') as f:
        d = json.load(f)
    return next(a for a in d['articles'] if a.get('type') == 'writing_a')


def sent(en, cn, src):
    return {'en': en, 'cn': cn, 'src': src}


def para(no, sents):
    return {'no': no, 'cn': ''.join(s['cn'] for s in sents), 'sents': sents}


def row2(func, pdf, no, tpl, tplCn):
    return {'func': func, 'pdf': pdf, 'no': no, 'tpl': tpl, 'tplCn': tplCn}


def row5(pdf, cn, where, tpl, tplCn, src):
    return {'pdf': pdf, 'cn': cn, 'where': where, 'tpl': tpl, 'tplCn': tplCn, 'src': src}


def row4(year, typ, level):
    return {'year': year, 'type': typ, 'level': level}


NEW5 = [
    # ══════════════════ 2020 介绍 + 建议（兵马俑） ══════════════════
    {
        'year': 2020, 'type': '介绍 + 建议', 'level': '★★★', 'pages': '—',
        'prompt': {
            'en': 'Suppose you are planning a tour of a historical site for a group of international students. Write them an email to 1) tell them about the site, and 2) give them some tips for the tour. You should write about 100 words on the ANSWER SHEET. Do not use your own name. Use "Li Ming" instead. (10 points)',
            'cn': '假设你正在为一群国际学生策划一次历史遗迹参观。给他们写一封电子邮件：1）介绍该遗迹；2）给出一些参观建议。写约 100 词，署名用「Li Ming」。（10 分）',
        },
        'analysis': '收信人是<b>一群国际学生</b>，你为他们安排一次历史遗迹参观。核心动作是「<b>介绍 + 建议</b>」：先介绍该遗迹（位置、规模、价值），再给出参观建议。',
        'thinking': '第一段说明「受托安排参观 + 介绍古迹并发建议」；第二段介绍兵马俑（位置与规模 → 历史价值）+ 给两条参观建议；第三段祝愿旅途愉快。',
        'thinking2': '介绍位置与规模 → 点明历史价值 → 建议避开公共假日 → 补充租语音导览',
        'thinking3': '祝愿合口味 → 祝大家旅途愉快',
        'step2': {
            'title': '选择第二段核心句式方案（三句话 · 介绍 + 建议）',
            'note': '本题不在讲义 PDF 内。左列原句取自真题范文，右侧是本站《小作文功能句库》的同功能骨架；写的时候只用右边。三句分工：介绍位置与规模 → 点明历史价值 → 给一条具体参观建议。',
            'rows': [
                row2('介绍类（位置 + 规模）',
                     "Located to the east of downtown Xi'an, the Terracotta Army is a massive collection of life-size clay warriors and horses buried in the tomb of China's First Emperor.",
                     '无逐字对应',
                     "[[Located to the east of downtown Xi'an,]] the Terracotta Army [[is a massive collection of]] life-size clay warriors and horses buried in the tomb of China's First Emperor.",
                     '兵马俑位于西安市区东部，是埋葬在中国首位皇帝陵墓中的一大批等身陶俑陶马。'),
                row2('介绍类（点明价值）',
                     "It offers a fascinating glimpse into the country's glorious past.",
                     '模板第1句',
                     "It [[offers a fascinating glimpse into]] the country's glorious past.",
                     '它让人得以一窥这个国家辉煌的过去。'),
                row2('建议类（参观建议）',
                     'To get a better view of these breathtaking sculptures, you may consider avoiding public holidays in China or setting out early if you have to visit the museum on those days.',
                     '模板第2句',
                     '[[In particular, you are advised to]] avoid public holidays [[around]] the date of your visit [[so that you can]] get a better view of these sculptures.',
                     '具体来说，建议你围绕参观日期避开公共假日，这样能更好地欣赏这些雕塑。'),
            ]},
        'step3': {
            'instruction': '真题范文先自己默写一遍，再对照下面的模板替换版。点任意句子看中文。',
            'salutation': 'Dear Friends,',
            'close': 'Yours sincerely,\nLi Ming',
            'paras': [
                para(1, [
                    sent("[[I am deeply honored that you trust me to]] arrange your tour of a historical site.",
                         '非常荣幸你们信任我来安排这次历史遗迹参观。', '第一段 · 首句（回应信任 + 安排）'),
                    sent("[[In this letter, I would like to introduce]] the Terracotta Army in Xi'an to you [[and share some practical tips for the tour.]]",
                         '在这封信里，我想向你们介绍西安的兵马俑，并分享一些参观建议。', '第一段 · 来意句骨架'),
                ]),
                para(2, [
                    sent("[[Located to the east of downtown Xi'an,]] the Terracotta Army [[is a massive collection of]] life-size clay warriors and horses buried in the tomb of China's First Emperor.",
                         '兵马俑位于西安市区东部，是埋葬在中国首位皇帝陵墓中的一大批等身陶俑陶马。', '第二段 · 介绍类 位置 + 规模骨架'),
                    sent("It [[offers a fascinating glimpse into]] the country's glorious past.",
                         '它让人得以一窥这个国家辉煌的过去。', '第二段 · 介绍类 价值句骨架'),
                    sent('[[In particular, you are advised to]] avoid public holidays [[around]] the date of your visit [[so that you can]] get a better view of these sculptures.',
                         '具体来说，建议你围绕参观日期避开公共假日，这样能更好地欣赏这些雕塑。', '第二段 · 建议类 建议句骨架'),
                    sent('[[In addition, it is also advisable to]] rent a multilingual audio guide, [[which will certainly make your trip more informative.]]',
                         '此外，也建议租一个多语言语音导览，这无疑会让你们的参观更有收获。', '第二段 · 建议类 补充句骨架'),
                ]),
                para(3, [
                    sent('[[I sincerely hope that]] this trip [[will suit your taste and that you will all enjoy it.]]',
                         '我衷心希望这次旅行符合你们的喜好，祝你们大家都玩得开心。', '第三段 · 收尾祝愿骨架'),
                ]),
            ],
            'tips': [
                '本题两问 = 「介绍古迹 + 给参观建议」：第二段前两句介绍（位置 / 规模 / 价值），后两句给建议，别只介绍不给建议。',
                '介绍写具体：位置（east of downtown Xi\'an）+ 规模（8,000 life-size clay soldiers）+ 价值（glimpse into the glorious past），比只写 famous 有效。',
                '建议句用 To get a better view..., you may consider... / In addition, it is also advisable to...，一条建议带一个效果就够。',
            ],
        },
        'step4': {
            'rows': [
                row4('2017 英二', '介绍 + 说明', '★★★★'),
                row4('2022 英二', '介绍 + 邀请', '★★★'),
                row4('2024 英二', '介绍 + 征询', '★★★★★'),
            ],
            'note': '同一套骨架：I am deeply honored that you trust me to → In this letter, I would like to introduce → Located ... is a massive collection of → It offers a fascinating glimpse into → In addition, it is also advisable to ...',
        },
        'step5': {
            'title': '补充升级功能句 · 介绍古迹 + 旅行建议',
            'note': '左侧真题范文原句仅作对照，右侧为本站模板替换版。介绍位置用 Located in ...，价值用 It offers a fascinating glimpse into ...，补充建议用 In addition, it is also advisable to ...。',
            'rows': [
                row5("Located to the east of downtown Xi'an, the Terracotta Army is a massive collection of life-size clay warriors and horses buried in the tomb of China's First Emperor.",
                     '兵马俑位于西安市区东部，是埋葬在中国首位皇帝陵墓中的一大批等身陶俑陶马。（介绍位置与规模）', '第二段',
                     "[[Located to the east of downtown Xi'an,]] the Terracotta Army [[is a massive collection of]] life-size clay warriors and horses.",
                     '兵马俑位于西安市区东部，是一大批等身陶俑陶马。', '第二段 · 介绍类 位置 + 规模骨架'),
                row5("It offers a fascinating glimpse into the country's glorious past.",
                     '它让人得以一窥这个国家辉煌的过去。（介绍价值）', '第二段',
                     "[[One point worth noting is that]] it [[offers a fascinating glimpse into]] the country's glorious past.",
                     '值得注意的一点是，它让人得以一窥这个国家辉煌的过去。', '第二段 · 介绍类 价值句骨架'),
                row5('To get a better view of these breathtaking sculptures, you may consider avoiding public holidays in China or setting out early if you have to visit the museum on those days.',
                     '为了更好地欣赏这些雕塑，你可以考虑避开公共假日，或只能假日参观时尽早出发。（参观建议一）', '第二段',
                     '[[In particular, you are advised to]] avoid public holidays [[around]] the date of your visit [[so that you can]] get a better view of these sculptures.',
                     '具体来说，建议你围绕参观日期避开公共假日，这样能更好地欣赏这些雕塑。', '第二段 · 建议类 第二句骨架'),
                row5("In addition, it's also advisable to rent a multilingual audio guide at the ticket office, which will certainly make your trip informative.",
                     '此外，也建议在售票处租一个多语言语音导览，这无疑会让参观更有收获。（参观建议二）', '第二段',
                     '[[In addition, it is also advisable to]] rent a multilingual audio guide at the ticket office, [[which will certainly make your trip more informative.]]',
                     '此外，也建议在售票处租一个多语言语音导览，这无疑会让你们的参观更有收获。', '第二段 · 建议类 补充句骨架'),
                row5('Hope this trip suits your taste and that you all enjoy it.',
                     '希望这次旅行合你们的口味，祝大家玩得开心。（收尾祝愿）', '第三段',
                     '[[I sincerely hope that]] this trip [[will suit your taste and that you will all enjoy it.]]',
                     '我衷心希望这次旅行符合你们的喜好，祝你们大家都玩得开心。', '第三段 · 收尾祝愿骨架'),
            ],
        },
    },

    # ══════════════════ 2021 邀请 + 说明（线上会议） ══════════════════
    {
        'year': 2021, 'type': '邀请 + 说明', 'level': '★★★', 'pages': '—',
        'prompt': {
            'en': 'Suppose you are organizing an online meeting. Write an email to Jack, an international student, to 1) invite him to participate, and 2) tell him the details. You should write about 100 words on the ANSWER SHEET. Do not use your own name. Use "Li Ming" instead. (10 points)',
            'cn': '假设你正在组织一场线上会议。给国际学生 Jack 写一封电子邮件：1）邀请他参加；2）告知他会议细节。写约 100 词，署名用「Li Ming」。（10 分）',
        },
        'analysis': '收信人是<b>国际学生 Jack</b>，你正在组织一场线上会议。核心动作是「<b>邀请 + 说明</b>」：邀请他参会，并交代会议时间、平台与主题。',
        'thinking': '第一段表明「组织者身份 + 邀请参会 + 时间平台」；第二段说明会议主题与意义 + 邀请他分享见解；第三段说明安排见附件 + 期盼接受邀请。',
        'thinking2': '交代会议主题（本国著名作家）→ 说明会议意义（接触多元文化）→ 强调跨文化交流 → 邀请分享中英文学差异',
        'thinking3': '安排见附件 → 期盼接受邀请',
        'step2': {
            'title': '选择第二段核心句式方案（三句话 · 说明主题 + 发出邀请）',
            'note': '本题不在讲义 PDF 内。左列原句取自真题范文，右侧是本站《小作文功能句库》的同功能骨架；写的时候只用右边。三句分工：交代主题与目的 → 说明活动意义 → 邀请他分享见解。',
            'rows': [
                row2('介绍类（主题 + 目的）',
                     'With the theme of A Famous Writer from Your Country, this meeting aims to expose our participants to writers and works from a wide variety of cultures.',
                     '模板第1句',
                     '[[Themed around]] a famous writer from your own country, the meeting [[aims to]] expose participants to writers from diverse cultures.',
                     '本次会议以来自贵国的著名作家为主题，旨在让参与者接触不同文化的作家。'),
                row2('邀请类（活动意义）',
                     'Attendees from diverse cultural backgrounds will gather to engage in cross-cultural exchanges and enhance their understanding of literature.',
                     '模板第3句',
                     '[[Equally importantly,]] attendees from diverse cultural backgrounds [[will gather to]] engage in cross-cultural exchanges.',
                     '同样重要的是，来自不同文化背景的参会者将齐聚一堂，开展跨文化交流。'),
                row2('邀请类（发出邀请 + 收益）',
                     'As a literary enthusiast, you are very welcome to share your insights into the differences between English and Chinese literature.',
                     '模板第1句',
                     '[[In particular, as a literary enthusiast, you are very welcome to]] share your insights into the differences between English and Chinese literature, [[which will surely enrich our discussion.]]',
                     '具体而言，作为文学爱好者，非常欢迎你分享对英汉文学差异的见解，这无疑会丰富我们的讨论。'),
            ]},
        'step3': {
            'instruction': '真题范文先自己默写一遍，再对照下面的模板替换版。点任意句子看中文。',
            'salutation': 'Dear Jack,',
            'close': 'Yours sincerely,\nLi Ming',
            'paras': [
                para(1, [
                    sent('[[I hope this message finds you well.]]',
                         '希望收到此信时你一切安好。', '第一段 · 问候句（模板第 1 句）'),
                    sent('[[As the organizer of our monthly reading session, I would like to]] invite you to our online meeting scheduled for next Friday from 2 p.m. to 4 p.m. via Zoom.',
                         '作为月度读书会的组织者，我想邀请你参加定于下周五下午 2 点至 4 点通过 Zoom 举行的线上会议。', '第一段 · 来意 + 邀请骨架'),
                ]),
                para(2, [
                    sent('[[Themed around]] a famous writer from your own country, the meeting [[aims to]] expose participants to writers from diverse cultures.',
                         '本次会议以来自贵国的著名作家为主题，旨在让参与者接触不同文化的作家。', '第二段 · 介绍类 主题 + 目的骨架'),
                    sent('[[Equally importantly,]] attendees from diverse cultural backgrounds [[will gather to]] engage in cross-cultural exchanges.',
                         '同样重要的是，来自不同文化背景的参会者将齐聚一堂，开展跨文化交流。', '第二段 · 邀请类 活动意义骨架'),
                    sent('[[In particular, as a literary enthusiast, you are very welcome to]] share your insights into the differences between English and Chinese literature, [[which will surely enrich our discussion.]]',
                         '具体而言，作为文学爱好者，非常欢迎你分享对英汉文学差异的见解，这无疑会丰富我们的讨论。', '第二段 · 邀请类 发出邀请骨架'),
                ]),
                para(3, [
                    sent('[[Please find the meeting arrangements attached for your reference.]]',
                         '随信附上会议安排，供你参考。', '第三段 · 告知安排骨架'),
                    sent('[[We would be very pleased if you could]] accept our invitation.',
                         '如果你能接受我们的邀请，我们将非常高兴。', '第三段 · 收尾 / 客套骨架'),
                ]),
            ],
            'tips': [
                '本题两问 = 「邀请参会 + 告知细节」：第二段先交代会议主题（A Famous Writer from Your Country），再讲意义并邀请他分享。',
                '细节要落地：时间（next Friday from 2 p.m. to 4 p.m.）+ 平台（via Zoom）+ 主题，缺一项都算「没说细节」。',
                '收益写具体：share your insights into the differences between English and Chinese literature，比只说 learn a lot 更能拿分。',
            ],
        },
        'step4': {
            'rows': [
                row4('2013 英二', '告知 + 邀请', '★★'),
                row4('2022 英二', '介绍 + 邀请', '★★★'),
                row4('2025 英二', '介绍 + 邀请', '★★★★'),
            ],
            'note': '同一套骨架：As the organizer of ..., I would like to invite you to → Themed around ..., the meeting aims to → Equally importantly, ... with diverse backgrounds will gather to → In particular, you are welcome to ... → We would be very pleased if you could accept our invitation.',
        },
        'step5': {
            'title': '补充升级功能句 · 邀请参会 + 说明细节',
            'note': '左侧真题范文原句仅作对照，右侧为本站模板替换版。邀请句用 It gives me great pleasure to invite you to ...，主题句用 Themed around ...，意义句用 Equally importantly ...，收尾用 I would appreciate it very much if you could ...。',
            'rows': [
                row5('As an organizer of our monthly reading session, I am writing to invite you to our online meeting scheduled for next Friday from 2 p.m. to 4 p.m. via Zoom.',
                     '作为月度读书会的组织者，我写信邀请你参加定于下周五下午 2 点至 4 点通过 Zoom 举行的线上会议。（邀请 + 时间平台）', '第一段',
                     '[[It gives me great pleasure to invite you to]] our online meeting scheduled for next Friday from 2 p.m. to 4 p.m. via Zoom.',
                     '很高兴邀请你参加定于下周五下午 2 点至 4 点通过 Zoom 举行的线上会议。', '第一段 · It gives me great pleasure 骨架'),
                row5('With the theme of A Famous Writer from Your Country, this meeting aims to expose our participants to writers and works from a wide variety of cultures.',
                     '本次会议以「来自贵国的著名作家」为主题，旨在让参会者接触不同文化的作家与作品。（主题 + 目的）', '第二段',
                     '[[Themed around]] a famous writer from your own country, the meeting [[aims to]] expose participants to writers from diverse cultures.',
                     '本次会议以来自贵国的著名作家为主题，旨在让参与者接触不同文化的作家。', '第二段 · 主题句骨架'),
                row5('Attendees from diverse cultural backgrounds will gather to engage in cross-cultural exchanges and enhance their understanding of literature.',
                     '来自不同文化背景的参会者将齐聚一堂，开展跨文化交流，增进对文学的理解。（活动意义）', '第二段',
                     '[[Equally importantly,]] attendees from diverse cultural backgrounds [[will gather to]] engage in cross-cultural exchanges.',
                     '同样重要的是，来自不同文化背景的参会者将齐聚一堂，开展跨文化交流。', '第二段 · 邀请类 第三句骨架'),
                row5('As a literary enthusiast, you are very welcome to share your insights into the differences between English and Chinese literature.',
                     '作为文学爱好者，非常欢迎你分享对英汉文学差异的见解。（邀请分享）', '第二段',
                     '[[In particular, as a literary enthusiast, you are very welcome to]] share your insights into the differences between English and Chinese literature.',
                     '具体而言，作为文学爱好者，非常欢迎你分享对英汉文学差异的见解。', '第二段 · 邀请类 第二句骨架'),
                row5('We will be very pleased if you could accept our invitation.',
                     '如果你能接受我们的邀请，我们将非常高兴。（收尾）', '第三段',
                     '[[I would appreciate it very much if you could]] accept our invitation by next Wednesday.',
                     '如果你能在下周三前接受我们的邀请，我将不胜感激。', '第三段 · 收尾 / 客套 骨架'),
            ],
        },
    },

    # ══════════════════ 2022 介绍 + 邀请（校园美食节） ══════════════════
    {
        'year': 2022, 'type': '介绍 + 邀请', 'level': '★★★', 'pages': '—',
        'prompt': {
            'en': 'Suppose you are planning a campus food festival. Write an email to the international students in your university to 1) introduce the food festival, and 2) invite them to participate. You should write about 100 words on the ANSWER SHEET. Do not use your own name. Use "Li Ming" instead. (10 points)',
            'cn': '假设你正在策划一场校园美食节。给本校国际学生写一封电子邮件：1）介绍美食节；2）邀请他们参加。写约 100 词，署名用「Li Ming」。（10 分）',
        },
        'analysis': '收信人是<b>本校国际学生</b>，你正在策划一场校园美食节。核心动作是「<b>介绍 + 邀请</b>」：介绍美食节的时间地点与活动内容，并邀请他们参加。',
        'thinking': '第一段表明「介绍美食节 + 发出邀请」；第二段介绍美食节（时间地点 → 美食内容 → 邀请参与烹饪 → 现场体验）+ 邀请参加；第三段号召参加、期待参与。',
        'thinking2': '交代时间地点 → 介绍美食内容 → 邀请分组做家乡菜 → 说明现场品尝体验',
        'thinking3': '号召不要错过 → 期待参与',
        'step2': {
            'title': '选择第二段核心句式方案（三句话 · 时间地点 + 活动内容 + 邀请）',
            'note': '本题不在讲义 PDF 内。左列原句取自真题范文，右侧是本站《小作文功能句库》的同功能骨架；写的时候只用右边。三句分工：交代活动时间地点 → 介绍美食内容 → 邀请参加并说明亮点。',
            'rows': [
                row2('通知类（时间 + 地点）',
                     'There will be a multicultural food festival at the Main Dining Hall from 10 a.m. to 3 p.m. on May 27th.',
                     '模板第2句',
                     '[[One point worth noting is that]] the food festival [[will take place at]] the Main Dining Hall [[from 10 a.m. to 3 p.m. on May 27th.]]',
                     '值得注意的一点是，美食节将于 5 月 27 日上午 10 点至下午 3 点在主食堂举行。'),
                row2('介绍类（活动内容）',
                     'The event features a variety of local specialties, ranging from traditional homely delicacies to popular street snacks, all elaborately prepared by our catering staff.',
                     '模板第1句',
                     '[[The event features]] a variety of local specialties, [[ranging from]] traditional homely delicacies [[to]] popular street snacks.',
                     '本次活动主打各类地方特色美食，从传统家常小吃到人气街头小吃。'),
                row2('邀请类（发出邀请 + 亮点）',
                     'If interested, you are also encouraged to cook your hometown dishes in groups with the ingredients provided on site.',
                     '模板第1句',
                     '[[In particular, I would be delighted to invite you to]] cook your hometown dishes in groups with the ingredients provided on site, [[which will definitely be a highlight of the event.]]',
                     '具体而言，我非常高兴邀请你们利用现场提供的食材分组烹饪家乡菜，这绝对会成为活动的一大亮点。'),
            ]},
        'step3': {
            'instruction': '真题范文先自己默写一遍，再对照下面的模板替换版。点任意句子看中文。',
            'salutation': 'Dear international students,',
            'close': 'Yours sincerely,\nLi Ming',
            'paras': [
                para(1, [
                    sent('[[I hope this message finds you well.]]',
                         '希望收到此信时你一切安好。', '第一段 · 问候句（模板第 1 句）'),
                    sent('[[In this letter, I would like to introduce]] our campus food festival to you [[and invite you to join us.]]',
                         '在这封信里，我想向你们介绍我们的校园美食节，并邀请你们参加。', '第一段 · 来意句骨架'),
                ]),
                para(2, [
                    sent('[[One point worth noting is that]] the food festival [[will take place at]] the Main Dining Hall [[from 10 a.m. to 3 p.m. on May 27th.]]',
                         '值得注意的一点是，美食节将于 5 月 27 日上午 10 点至下午 3 点在主食堂举行。', '第二段 · 通知类 时间地点骨架'),
                    sent('[[The event features]] a variety of local specialties, [[ranging from]] traditional homely delicacies [[to]] popular street snacks.',
                         '本次活动主打各类地方特色美食，从传统家常小吃到人气街头小吃。', '第二段 · 介绍类 内容骨架'),
                    sent('[[In particular, I would be delighted to invite you to]] cook your hometown dishes in groups with the ingredients provided on site, [[which will definitely be a highlight of the event.]]',
                         '具体而言，我非常高兴邀请你们利用现场提供的食材分组烹饪家乡菜，这绝对会成为活动的一大亮点。', '第二段 · 邀请类 发出邀请骨架'),
                    sent('[[Equally importantly,]] all participants [[can move along the booths and sample]] these delicious foods with cheerful music.',
                         '同样重要的是，所有参与者可以伴着欢快的音乐挨个摊位品尝这些美食。', '第二段 · 邀请类 补充体验骨架'),
                ]),
                para(3, [
                    sent("[[Don't miss this golden opportunity to]] get a taste of different cultures and experience more joy in life!",
                         '不要错过这个品尝不同文化、体验更多生活乐趣的绝佳机会！', '第三段 · 号召收尾骨架'),
                    sent('[[We keenly look forward to]] your participation.',
                         '我们热切期待你们的参与。', '第三段 · 期待参与骨架'),
                ]),
            ],
            'tips': [
                '本题两问 = 「介绍美食节 + 邀请参加」：第二段先交代时间地点（Main Dining Hall, May 27th），再讲活动内容并发出邀请。',
                '内容写具体：ranging from traditional homely delicacies to popular street snacks，比只写 delicious food 更能拿分。',
                '写给留学生群体用 Dear international students,；收尾用 We keenly look forward to your participation. 比 Thank you 更扣题。',
            ],
        },
        'step4': {
            'rows': [
                row4('2017 英二', '介绍 + 说明', '★★★★'),
                row4('2020 英二', '介绍 + 建议', '★★★'),
                row4('2021 英二', '邀请 + 说明', '★★★'),
            ],
            'note': '同一套骨架：In this letter, I would like to introduce → One point worth noting is that ... will take place at ... → The event features ... → In particular, I would be delighted to invite you to ... → Don\'t miss this golden opportunity to ...',
        },
        'step5': {
            'title': '补充升级功能句 · 介绍美食节 + 邀请参加',
            'note': '左侧真题范文原句仅作对照，右侧为本站模板替换版。活动内容用 The event features ...，亮点用 This will definitely be ...，收尾号召用 Don\'t miss this golden opportunity to ...。',
            'rows': [
                row5('There will be a multicultural food festival at the Main Dining Hall from 10 a.m. to 3 p.m. on May 27th.',
                     '5 月 27 日上午 10 点至下午 3 点，主食堂将举办一场多元文化美食节。（时间地点）', '第二段',
                     '[[One point worth noting is that]] the food festival [[will take place at]] the Main Dining Hall [[from 10 a.m. to 3 p.m. on May 27th.]]',
                     '值得注意的一点是，美食节将于 5 月 27 日上午 10 点至下午 3 点在主食堂举行。', '第二段 · 通知类 时间地点骨架'),
                row5('The event features a variety of local specialties, ranging from traditional homely delicacies to popular street snacks.',
                     '活动主打各类地方特色美食，从传统家常小吃到人气街头小吃。（活动内容）', '第二段',
                     '[[The event features]] a variety of local specialties, [[ranging from]] traditional homely delicacies [[to]] popular street snacks.',
                     '活动主打各类地方特色美食，从传统家常小吃到人气街头小吃。', '第二段 · 介绍类 内容骨架'),
                row5('If interested, you are also encouraged to cook your hometown dishes in groups with the ingredients provided on site.',
                     '如果感兴趣，也鼓励你们利用现场提供的食材分组烹饪家乡菜。（邀请参与）', '第二段',
                     '[[In particular, I would be delighted to invite you to]] cook your hometown dishes in groups with the ingredients provided on site.',
                     '具体而言，我非常高兴邀请你们利用现场提供的食材分组烹饪家乡菜。', '第二段 · 邀请类 第二句骨架'),
                row5('This will definitely be a highlight of the event.',
                     '这绝对会成为活动的一大亮点。（强调亮点）', '第二段',
                     '[[This will definitely be]] a highlight of the event.',
                     '这绝对会成为活动的一大亮点。', '第二段 · 强调句骨架'),
                row5("Don't miss this golden opportunity to get a taste of different cultures and experience more joy in life!",
                     '不要错过这个品尝不同文化、体验更多生活乐趣的绝佳机会！（收尾号召）', '第三段',
                     "[[Don't miss this golden opportunity to]] get a taste of different cultures and experience more joy in life!",
                     '不要错过这个品尝不同文化、体验更多生活乐趣的绝佳机会！', '第三段 · 号召收尾骨架'),
            ],
        },
    },

    # ══════════════════ 2023 建议 + 理由（艺术展 vs 机器人展） ══════════════════
    {
        'year': 2023, 'type': '建议 + 理由', 'level': '★★★', 'pages': '—',
        'prompt': {
            'en': 'An art exhibition and a robot show are to be held on Sunday, and your friend David asks you which one he should go to. Write him an email to 1) make a suggestion, and 2) give your reason(s). Write your answer in about 100 words on the ANSWER SHEET. Do not use your own name in your email; use "Li Ming" instead. (10 points)',
            'cn': '周日将举办一场艺术展和一场机器人展，你的朋友 David 问你应该去看哪一个。给他写一封电子邮件：1）提出建议；2）给出理由。写约 100 词，署名用「Li Ming」。（10 分）',
        },
        'analysis': '收信人是<b>朋友 David</b>，他在艺术展和机器人展之间犹豫。核心动作是「<b>建议 + 理由</b>」：明确建议去看机器人展，并给出两条理由。',
        'thinking': '第一段回应来信、点出对方纠结 + 明确表态；第二段给理由一（看前沿自动化机器 + 互动人形机器人）+ 理由二（接触研究者 + 利于专业发展）；第三段希望建议有用、祝周末愉快。',
        'thinking2': '理由一：展出前沿自动化机器（最期待互动人形机器人）→ 科技迷不容错过 → 理由二：汇集研究者分享见解 → 有助计算机编程专业发展',
        'thinking3': '希望建议有用 → 祝周末愉快',
        'step2': {
            'title': '选择第二段核心句式方案（三句话 · 明确表态 + 两条理由）',
            'note': '本题不在讲义 PDF 内。左列原句取自真题范文，右侧是本站《小作文功能句库》的同功能骨架；写的时候只用右边。「二选一」先明确表态，再给两条理由。',
            'rows': [
                row2('观点类（明确表态）',
                     'It seems to me that the latter is a better choice.',
                     '模板第2句',
                     '[[It seems to me that]] the latter is a better choice.',
                     '依我看，后者是更好的选择。'),
                row2('理由类（理由一）',
                     'For one thing, it is said that a wide range of automated machines equipped with cutting-edge technologies will be on display at this event, among which an interactive humanoid robot is most anticipated.',
                     '模板第1句',
                     '[[For one thing, it is said that]] a wide range of automated machines equipped with cutting-edge technologies [[will be on display at this event, among which]] an interactive humanoid robot is most anticipated.',
                     '一方面，据悉本次展会将展出大量配备前沿技术的自动化机器，其中最受期待的是一款可互动的人形机器人。'),
                row2('理由类（理由二）',
                     'For another, the robot show will bring together researchers and innovators in related fields to share insights.',
                     '模板第1句',
                     '[[For another,]] the robot show [[will bring together]] researchers and innovators in related fields [[to share insights.]]',
                     '另一方面，机器人展将汇集相关领域的研究者和创新者分享见解。'),
            ]},
        'step3': {
            'instruction': '真题范文先自己默写一遍，再对照下面的模板替换版。点任意句子看中文。',
            'salutation': 'Dear David,',
            'close': 'Yours sincerely,\nLi Ming',
            'paras': [
                para(1, [
                    sent('[[I am so delighted to receive your letter.]]',
                         '非常高兴收到你的来信。', '第一段 · 回信首句（模板第 2 句）'),
                    sent('[[You mentioned in your previous email that]] you are torn between an art exhibition and a robot show this Sunday.',
                         '你之前在邮件中提到，这周日在艺术展和机器人展之间难以取舍。', '第一段 · 承接来信骨架'),
                    sent('[[It seems to me that]] the latter is a better choice.',
                         '依我看，后者是更好的选择。', '第一段 · 明确表态骨架'),
                ]),
                para(2, [
                    sent('[[For one thing, it is said that]] a wide range of automated machines equipped with cutting-edge technologies [[will be on display at this event, among which]] an interactive humanoid robot is most anticipated.',
                         '一方面，据悉本次展会将展出大量配备前沿技术的自动化机器，其中最受期待的是一款可互动的人形机器人。', '第二段 · 理由一骨架'),
                    sent('[[Equally importantly, for tech lovers like you, this is an opportunity not to be missed.]]',
                         '同样重要的是，对于像你这样的科技迷来说，这是不容错过的机会。', '第二段 · 理由一评价骨架'),
                    sent('[[For another,]] the robot show [[will bring together]] researchers and innovators in related fields [[to share insights.]]',
                         '另一方面，机器人展将汇集相关领域的研究者和创新者分享见解。', '第二段 · 理由二骨架'),
                    sent('[[Trying to establish contact with them is definitely conducive to]] your professional development in computer programming.',
                         '试着与他们建立联系，肯定对你在计算机编程方面的专业发展有益。', '第二段 · 理由二价值骨架'),
                ]),
                para(3, [
                    sent('[[I sincerely hope that]] my suggestion [[will help you make up your mind. Have a wonderful weekend!]]',
                         '我衷心希望我的建议能帮你拿定主意。周末愉快！', '第三段 · 收尾祝愿骨架'),
                ]),
            ],
            'tips': [
                '「二选一」必须明确表态：the latter is a better choice，不要写 it depends。',
                '理由给两条就够：一条讲现场看前沿机器（automated machines + an interactive humanoid robot），一条讲能接触研究者、利于专业发展。',
                '回信型开头用 I am so delighted to receive your letter.，比 I hope this message finds you well. 更贴场景。',
            ],
        },
        'step4': {
            'rows': [
                row4('2019 英二', '建议 + 告知', '★★★'),
                row4('2011 英二', '建议（祝贺 + 建议）', '★★'),
                row4('2018 英二', '道歉 + 解释 + 建议', '★★'),
            ],
            'note': '同一套骨架：I am so delighted to receive your letter → You mentioned in your previous email that ... → It seems to me that ... → For one thing, it is said that ... → For another, ... will bring together ... → I sincerely hope that ...',
        },
        'step5': {
            'title': '补充升级功能句 · 明确表态 + 两条理由',
            'note': '左侧真题范文原句仅作对照，右侧为本站模板替换版。承接来信用 You mentioned in your previous email that ...，理由用 For one thing / For another，收尾用 I sincerely hope that ...。',
            'rows': [
                row5('I am so glad to hear from you.',
                     '很高兴收到你的来信。（回信首句）', '第一段',
                     '[[I am so delighted to receive your letter.]]',
                     '非常高兴收到你的来信。', '第一段 · 回信首句骨架'),
                row5('You mentioned in your previous email that you are torn between visiting an art exhibition and a robot show this Sunday.',
                     '你之前在邮件里提到，这周日在艺术展和机器人展之间难以取舍。（承接来信）', '第一段',
                     '[[You mentioned in your previous email that]] you are torn between an art exhibition and a robot show this Sunday.',
                     '你之前在邮件中提到，这周日在艺术展和机器人展之间难以取舍。', '第一段 · 承接来信骨架'),
                row5('For one thing, it is said that a wide range of automated machines equipped with cutting-edge technologies will be on display at this event.',
                     '一方面，据悉本次活动将展出大量配备前沿技术的自动化机器。（理由一）', '第二段',
                     '[[For one thing, it is said that]] a wide range of automated machines equipped with cutting-edge technologies [[will be on display at this event.]]',
                     '一方面，据悉本次活动将展出大量配备前沿技术的自动化机器。', '第二段 · 理由一骨架'),
                row5('For another, the robot show will bring together researchers and innovators in related fields to share insights.',
                     '另一方面，机器人展将汇集相关领域的研究者和创新者分享见解。（理由二）', '第二段',
                     '[[For another,]] the robot show [[will bring together]] researchers and innovators in related fields [[to share insights.]]',
                     '另一方面，机器人展将汇集相关领域的研究者和创新者分享见解。', '第二段 · 理由二骨架'),
                row5('I hope my suggestion will help you make up your mind.',
                     '希望我的建议能帮你下定决心。（收尾）', '第三段',
                     '[[I sincerely hope that]] my suggestion [[will help you make up your mind.]]',
                     '我衷心希望我的建议能帮你拿定主意。', '第三段 · 收尾祝愿骨架'),
            ],
        },
    },

    # ══════════════════ 2025 介绍 + 邀请（《三国演义》短剧） ══════════════════
    {
        'year': 2025, 'type': '介绍 + 邀请', 'level': '★★★★', 'pages': '—',
        'prompt': {
            'en': 'Suppose you are planning a short play based on a classic Chinese novel. Write your friend John an email to 1) introduce the play, and 2) invite him to take part in it. Write your answer in about 100 words on the ANSWER SHEET. Do not sign your own name in your email; use "Li Ming" instead. (10 points)',
            'cn': '假设你正在策划一部改编自中国古典小说的短剧。给朋友 John 写一封电子邮件：1）介绍这部短剧；2）邀请他参演。写约 100 词，署名用「Li Ming」。（10 分）',
        },
        'analysis': '收信人是<b>朋友 John</b>，你正在策划一部改编自中国古典小说的短剧。核心动作是「<b>介绍 + 邀请</b>」：介绍这部短剧（来源、内容、价值），并邀请他参演。',
        'thinking': '第一段表明「介绍短剧 + 邀请参演」；第二段介绍短剧（改编来源与开拍时间 → 剧情内容 → 特点与价值）+ 肯定他的演技、发出邀请；第三段期盼加入、期待回复。',
        'thinking2': '改编自《三国演义》→ 12 月 30 日开拍 → 展现谋略 / 忠义 / 英雄气概 → 情节丰富、蕴含智慧 → 请他参演',
        'thinking3': '期盼加入 → 期待早日回复',
        'step2': {
            'title': '选择第二段核心句式方案（三句话 · 介绍短剧 + 发出邀请）',
            'note': '本题不在讲义 PDF 内。左列原句取自真题范文，右侧是本站《小作文功能句库》的同功能骨架；写的时候只用右边。三句分工：介绍来源与开拍时间 → 介绍内容与价值 → 发出参演邀请。',
            'rows': [
                row2('介绍类（来源 + 时间）',
                     'The play is adapted from The Romance of the Three Kingdoms, which will start filming on December 30th.',
                     '模板第2句',
                     'The play [[is adapted from]] The Romance of the Three Kingdoms, [[which will start filming on]] December 30th.',
                     '这部短剧改编自《三国演义》，将于 12 月 30 日开拍。'),
                row2('介绍类（内容 + 价值）',
                     'It will show the great stories of strategy, loyalty and heroism from this classic Chinese novel.',
                     '模板第1句',
                     '[[It will show the great stories of]] strategy, loyalty and heroism [[from this classic Chinese novel.]]',
                     '它将展现这部中国经典小说中关于谋略、忠义与英雄气概的伟大故事。'),
                row2('邀请类（发出邀请 + 理由）',
                     'Considering your love for Chinese culture, I believe your excellent acting skills and passion for the arts will make the plot in the play vivid.',
                     '模板第1句',
                     '[[I would be delighted to invite you to]] take a role in the play, [[since]] your excellent acting skills and passion for the arts [[will make the plot vivid.]]',
                     '我非常高兴邀请你出演这部短剧中的一个角色，因为你出色的演技和对艺术的热情会让剧情生动起来。'),
            ]},
        'step3': {
            'instruction': '真题范文先自己默写一遍，再对照下面的模板替换版。点任意句子看中文。',
            'salutation': 'Dear John,',
            'close': 'Yours sincerely,\nLi Ming',
            'paras': [
                para(1, [
                    sent('[[I hope this message finds you well.]]',
                         '希望收到此信时你一切安好。', '第一段 · 问候句（模板第 1 句）'),
                    sent('[[In this letter, I would like to introduce]] a short play based on a classic Chinese novel to you [[and invite you to take part in it.]]',
                         '在这封信里，我想向你介绍一部改编自中国古典小说的短剧，并邀请你参演。', '第一段 · 来意句骨架'),
                ]),
                para(2, [
                    sent('The play [[is adapted from]] The Romance of the Three Kingdoms, [[which will start filming on]] December 30th.',
                         '这部短剧改编自《三国演义》，将于 12 月 30 日开拍。', '第二段 · 介绍类 来源 + 时间骨架'),
                    sent('[[It will show the great stories of]] strategy, loyalty and heroism [[from this classic Chinese novel.]]',
                         '它将展现这部中国经典小说中关于谋略、忠义与英雄气概的伟大故事。', '第二段 · 介绍类 内容骨架'),
                    sent('It [[not only has]] attractive plots and rich characters, [[but also contains]] profound wisdom.',
                         '它不仅有引人入胜的情节和丰富的人物，还蕴含深刻的智慧。', '第二段 · 介绍类 特点骨架（not only...but also）'),
                    sent('It [[provides a great opportunity to]] explore Chinese culture, [[which will surely deepen your understanding of it.]]',
                         '它提供了探索中国文化的绝佳机会，这无疑会加深你对中国文化的理解。', '第二段 · 介绍类 价值骨架'),
                    sent('[[I would be delighted to invite you to]] take a role in the play, [[since]] your excellent acting skills and passion for the arts [[will make the plot vivid.]]',
                         '我非常高兴邀请你出演这部短剧中的一个角色，因为你出色的演技和对艺术的热情会让剧情生动起来。', '第二段 · 邀请类 发出邀请 + 理由骨架'),
                ]),
                para(3, [
                    sent('[[I would appreciate it if you could]] join us.',
                         '如果你能加入我们，我将不胜感激。', '第三段 · 收尾 / 客套骨架'),
                    sent('[[I look forward to]] your early reply.',
                         '期待你的早日回复。', '第三段 · 期待回复骨架'),
                ]),
            ],
            'tips': [
                '本题两问 = 「介绍短剧 + 邀请参演」：第二段先用四句介绍（来源时间 / 剧情 / 特点 / 价值），再发出邀请。',
                '介绍写具体：改编自 The Romance of the Three Kingdoms + 12 月 30 日开拍 + 谋略、忠义、英雄气概（strategy, loyalty and heroism），都是内容分。',
                '邀请给理由：his excellent acting skills and passion for the arts will make the plot vivid，比只说 please join us 更有说服力。',
            ],
        },
        'step4': {
            'rows': [
                row4('2021 英二', '邀请 + 说明', '★★★'),
                row4('2022 英二', '介绍 + 邀请', '★★★'),
                row4('2020 英二', '介绍 + 建议', '★★★'),
            ],
            'note': '同一套骨架：In this letter, I would like to introduce → From a practical perspective, ... is adapted from ... → It will show the great stories of ... → One point worth noting is that it not only has ..., but also contains ... → I would be delighted to invite you to ...',
        },
        'step5': {
            'title': '补充升级功能句 · 介绍短剧 + 邀请参演',
            'note': '左侧真题范文原句仅作对照，右侧为本站模板替换版。来源句用 The play is adapted from ...，内容句用 It will show ...，递进句用 not only ... but also ...，收尾用 I would appreciate it if you could ...。',
            'rows': [
                row5("I'm currently planning a short play. I'm writing to invite you to act in the play.",
                     '我正在策划一部短剧，写信是想邀请你参演。（来意）', '第一段',
                     '[[In this letter, I would like to introduce]] a short play based on a classic Chinese novel to you [[and invite you to take part in it.]]',
                     '在这封信里，我想向你介绍一部改编自中国古典小说的短剧，并邀请你参演。', '第一段 · 来意句骨架'),
                row5('The play is adapted from The Romance of the Three Kingdoms, which will start filming on December 30th.',
                     '该剧改编自《三国演义》，将于 12 月 30 日开拍。（来源 + 时间）', '第二段',
                     '[[From a practical perspective,]] the play [[is adapted from]] The Romance of the Three Kingdoms, [[which will start filming on]] December 30th.',
                     '从实用的角度看，这部短剧改编自《三国演义》，将于 12 月 30 日开拍。', '第二段 · 介绍类 来源 + 时间骨架'),
                row5('It will show the great stories of strategy, loyalty and heroism from this classic Chinese novel.',
                     '它将展现这部中国经典小说中关于谋略、忠义与英雄气概的伟大故事。（内容）', '第二段',
                     '[[It will show the great stories of]] strategy, loyalty and heroism [[from this classic Chinese novel.]]',
                     '它将展现这部中国经典小说中关于谋略、忠义与英雄气概的伟大故事。', '第二段 · 介绍类 内容骨架'),
                row5('It not only has attractive plots and rich characters, but also contains profound wisdom, and it provides a great opportunity to explore Chinese culture.',
                     '它不仅有吸引人的情节和丰富的人物，还蕴含深刻智慧，是探索中国文化的好机会。（递进价值）', '第二段',
                     '[[One point worth noting is that]] it [[not only has]] attractive plots and rich characters, [[but also contains]] profound wisdom.',
                     '值得注意的一点是，它不仅有引人入胜的情节和丰富的人物，还蕴含深刻的智慧。', '第二段 · not only...but also 骨架'),
                row5('Considering your love for Chinese culture, I believe your excellent acting skills and passion for the arts will make the plot in the play vivid.',
                     '鉴于你对中国文化的热爱，我相信你出色的演技和对艺术的热情会让剧情生动逼真。（邀请理由）', '第二段',
                     '[[Equally importantly,]] your excellent acting skills and passion for the arts [[will make the plot vivid.]]',
                     '同样重要的是，你出色的演技和对艺术的热情会让剧情生动起来。', '第二段 · 评价 + 邀请铺垫骨架'),
                row5('I would appreciate it if you could join us. Look forward to your early reply.',
                     '如果你能加入我们，我将不胜感激。期待你的早日回复。（收尾）', '第三段',
                     '[[I would appreciate it if you could]] join us. [[I look forward to]] your early reply.',
                     '如果你能加入我们，我将不胜感激。期待你的早日回复。', '第三段 · 收尾 + 期待回复骨架'),
            ],
        },
    },
]


def make_papers():
    out = []
    for meta in NEW5:
        y = meta['year']
        art = _year(y)
        st = meta['step3']
        step3 = {
            'no': 3,
            'title': '开始默写（10 分钟）· 用我的模板骨架替换',
            'instruction': st['instruction'],
            'pdfEn': (art.get('sample_en') or '').lstrip('\n/').strip(),
            'pdfCn': (art.get('sample_cn') or '').lstrip('\n/').strip(),
            'salutation': st['salutation'],
            'close': st['close'],
            'paras': st['paras'],
            'tips': st['tips'],
        }
        out.append({
            'year': y,
            'type': meta['type'],
            'level': meta['level'],
            'pages': meta['pages'],
            'prompt': {
                'tag': '%d · 英语二 Part A · %s · 难度 %s' % (y, meta['type'], meta['level']),
                'en': meta['prompt']['en'],
                'cn': meta['prompt']['cn'],
            },
            'steps': [
                {'no': 1, 'title': '审题分析 + 写作思路', 'analysis': meta['analysis'],
                 'thinking': meta['thinking'], 'thinking2': meta['thinking2'], 'thinking3': meta['thinking3']},
                {'no': 2, 'title': meta['step2']['title'], 'note': meta['step2']['note'], 'rows': meta['step2']['rows']},
                step3,
                {'no': 4, 'title': '举一反三（同类信型辐射）', 'rows': meta['step4']['rows'], 'note': meta['step4']['note']},
                {'no': 5, 'title': meta['step5']['title'], 'note': meta['step5']['note'], 'rows': meta['step5']['rows']},
            ],
        })
    return out
