# -*- coding: utf-8 -*-
"""小作文带练数据真源：讲义 PDF 英语二 7 篇 + 本站补 5 年（2020/2021/2022/2023/2025），共 12 篇。
第三、五步句子按本站小作文模板句池骨架重写；[[ ]] 内为模板骨架，外面是按题目填的内容。
输出 pwa/data/small_drill.json（1 空格缩进 + LF，与项目 JSON 惯例一致）。"""
import io
import json
import os
import re

OUT = 'pwa/data/small_drill.json'

META = {
    'title': '英语二小作文带练 · 12 篇',
    'kicker': 'AI 归来《小作文代表性真题带练 V4》+ 本站补 5 年 · 英语二 2010–2025',
    'desc': '顶部切年份，一篇五步走完：审题 → 选句 → 默写 → 辐射 → 升级。第三、五步已按本站《小作文功能句库》骨架重写：蓝色是模板原句照抄，黄色是按题目填的内容。',
    'sourceNote': '题目原文取自本站各年英语二 Part A；带练步骤出自讲义 PDF 第 22–36 页（其中 2020–2023、2025 按同格式由本站真题数据与模板库补齐）；模板句出自本站小作文功能句库。',
}

# ── 通用短句（避免重复手打） ─────────────────────────────
def sent(en, cn, src):
    return {'en': en, 'cn': cn, 'src': src}


def row2(func, pdf, no, tpl, tplCn):
    return {'func': func, 'pdf': pdf, 'no': no, 'tpl': tpl, 'tplCn': tplCn}


def row5(pdf, cn, where, tpl, tplCn, src):
    return {'pdf': pdf, 'cn': cn, 'where': where, 'tpl': tpl, 'tplCn': tplCn, 'src': src}


PAPERS = []

# ══════════════════════ 2010 感谢 + 邀请 ══════════════════════
PAPERS.append({
    'year': 2010, 'type': '感谢 + 邀请', 'level': '★★', 'pages': '22–23',
    'prompt': {
        'tag': '2010 · 英语二 Part A · 感谢 + 邀请 · 难度 ★★',
        'en': 'You have just come back from the U.S. as a member of a Sino-American cultural exchange program. Write a letter to your American colleague to 1) express your thanks for his/her warm reception; 2) welcome him/her to visit China in due course. You should write about 100 words on ANSWER SHEET 2. Do not sign your own name at the end of the letter. Use "Zhang Wei" instead. Do not write your address. (10 points)',
        'cn': '你作为中美文化交流项目的一员刚从美国回来。给你的美国同事写一封信：1）对他的热情款待表示感谢；2）欢迎他适时来中国访问。写约 100 词，署名用「Zhang Wei」，不要写地址。（10 分）',
    },
    'steps': [
        {'no': 1, 'title': '审题分析 + 写作思路',
         'analysis': '收信人是<b>美国同事</b>。核心动作是「<b>感谢 + 邀请</b>」：先感谢对方在美期间的接待，再欢迎他适时访问中国，两个要点都要覆盖。',
         'thinking': '第一段表达感谢；第二段说明对方的接待让你收获了什么 + 邀请他来访中国（可回报）；第三段再次致谢、代问家人好、期盼见面。',
         'thinking2': '感谢热情款待 → 收获美国文化知识 → 邀请来中国体验传统文化 → 回报这份情谊',
         'thinking3': '请告知行程 → 代问家人好 → 期盼见面'},
        {'no': 2, 'title': '选择第二段核心句式方案（三句话 · 定位 50 句）',
         'note': '左列是讲义原句与序号；右列是本站模板库里的对应骨架。背的时候两套对照，写的时候只用右边。',
         'rows': [
             row2('通用型', "Due to your enthusiasm and patience, it's possible...", '第 42 句',
                  '[[By doing so, you can]] acquire a great deal of knowledge of American culture.',
                  '这样你就能获得大量美国文化的知识。'),
             row2('感谢和道歉', 'I am extremely grateful to you for your unselfish assistance...', '第 34 句',
                  '[[Please allow me to express my gratitude for]] your generous assistance during the program.',
                  '请允许我对项目期间你的慷慨帮助表示感谢。'),
             row2('通用型', 'I wonder if you can visit my country...', '第 43 句',
                  '[[I would like to]] invite you to visit China in due course so that you can experience the charm of traditional Chinese culture.',
                  '我想邀请你适时访问中国，体验中国传统文化的魅力。'),
         ]},
        {'no': 3, 'title': '开始默写（10 分钟）· 用我的模板骨架替换',
         'instruction': '讲义原稿先自己默写一遍，再对照下面的模板替换版。点任意句子看中文。',
         'pdfEn': 'Dear Mr. Lee,\nI hope this letter finds you well and it is my honor to participate in the Sino-American cultural exchange program. I am writing this letter in order to appreciate your warm reception.\nDue to your enthusiasm and patience, it\'s possible for me to acquire a great deal of knowledge of American culture. I am extremely grateful to you for your generous assistance during the program. I wonder if you can visit my country in due course so that you can experience the charm of traditional Chinese culture.\nPlease give my best regards to your family. I am looking forward to hearing from you soon.\nYours sincerely,\nZhang Wei',
         'pdfCn': '尊敬的 Lee 先生：\n展信佳，很荣幸参加中美文化交流项目。我写这封信是为了感谢您的热情接待。\n正是您的热情与耐心，才让我得以获得大量美国文化的知识。我非常感谢您在项目期间给我的无私帮助。我想知道您是否能在适当的时候访问我的国家，体验中国传统文化的魅力。\n请代我向您的家人问好。期待很快收到您的回信。\n谨启，\n张伟',
         'salutation': 'Dear Mr. Lee,',
         'close': 'Yours sincerely,\nZhang Wei',
         'paras': [
             {'no': 1, 'cn': '希望收到此信时你一切安好。请允许我对中美文化交流项目期间你的热情款待表示感谢。',
              'sents': [
                  sent('[[I hope this message finds you well.]]', '希望收到此信时你一切安好。', '第一段 · 问候句（模板句）'),
                  sent('[[Please allow me to express my gratitude for]] your warm reception during the Sino-American cultural exchange program.', '请允许我对交流项目期间你的热情款待表示感谢。', '第一段 · 感谢来意骨架'),
              ]},
             {'no': 2, 'cn': '正是这份热情与耐心，让我得以了解美国文化。你的耐心指导让我这次停留宾至如归。我想邀请你适时访问中国，体验中国传统文化的魅力。',
              'sents': [
                  sent('[[By doing so, you can]] acquire a great deal of knowledge of American culture.', '这样你就能获得大量美国文化的知识。', '第二段 · 效果句骨架'),
                  sent('[[I was deeply moved by]] your patient guidance, which made my stay here enjoyable.', '你的耐心指导让我深受感动，使我的停留愉快难忘。', '第二段 · 感谢句骨架'),
                  sent('[[I would like to]] invite you to visit China in due course so that you can experience the charm of traditional Chinese culture.', '我想邀请你适时访问中国，体验中国传统文化的魅力。', '第二段 · 邀请句骨架'),
              ]},
             {'no': 3, 'cn': '如果你能在本周五前告知行程，我将不胜感激。',
              'sents': [
                  sent('[[I would appreciate it very much if you could]] let me know your plan by this Friday.', '如果你能在本周五前告知行程，我将不胜感激。', '第三段 · 收尾句骨架'),
              ]},
         ],
         'tips': [
             '感谢信第一段用 Please allow me to express my gratitude for，别写 I am writing to。',
             '第二段「收获 + 邀请」两句分工：By doing so 接结果，I would like to 接邀请。',
             '署名是 <b>Zhang Wei</b>，不是 Li Ming——2010 年这封是给美国同事的私人信。',
         ]},
        {'no': 4, 'title': '举一反三（同类信型辐射）',
         'rows': [{'year': '2016 英二', 'type': '感谢 + 建议', 'level': '★★★'}],
         'note': '同一套骨架，只换第二段三件事：感谢什么、收获什么、邀请做什么。'},
        {'no': 5, 'title': '补充升级功能句 · 同样用我的模板替换',
         'note': '讲义原句仅作对照，右侧才是要背的版本。感谢走 Please allow me to，邀请走 I would like to，收尾走 I would appreciate it if...。',
         'rows': [
             row5('I am writing to express my heartfelt thanks and to invite you to visit China.',
                  '我写信是想表达我衷心的感谢，并邀请你访问中国，用于第一段。', '第一段',
                  '[[Please allow me to express my gratitude for]] your kindness and invite you to visit China.',
                  '请允许我对你的善意表示感谢，并邀请你访问中国。', '第一段 · 感谢来意骨架'),
             row5('Your kindness and generosity left a deep impression on me.',
                  '你的善良与慷慨给我留下了深刻的印象，用于第二段。', '第二段',
                  '[[I was deeply moved by]] your kindness and generosity during my stay.',
                  '你在我停留期间的善良与慷慨让我深受感动。', '第二段 · 感谢句骨架'),
             row5('I would be delighted to return the favor when you visit China.',
                  '等你来中国，我很乐意回报这份情谊，用于第二段。', '第二段',
                  '[[I would be delighted to]] return the favor when you visit China.',
                  '你来中国时，我很乐意回报这份情谊。', '第二段 · I would be delighted to 骨架'),
             row5('Your hospitality made my stay in the U.S. both enjoyable and memorable.',
                  '你的盛情款待让我在美国的时光既愉快又难忘，用于第二段。', '第二段',
                  '[[Your patient guidance genuinely]] made my stay in the U.S. both enjoyable and memorable.',
                  '你的耐心指导让我在美国的时光既愉快又难忘。', '第二段 · 感谢句骨架'),
             row5('You are always welcome in China, and it would be my pleasure to show you around.',
                  '中国永远欢迎你，我很乐意带你四处看看，用于第二段。', '第二段',
                  '[[I would like to]] welcome you to China and show you around.',
                  '我想欢迎你来中国，并带你四处看看。', '第二段 · 邀请句骨架'),
         ]},
    ],
})

# ══════════════════════ 2013 告知 + 邀请 ══════════════════════
PAPERS.append({
    'year': 2013, 'type': '告知 + 邀请', 'level': '★★', 'pages': '24–25',
    'prompt': {
        'tag': '2013 · 英语二 Part A · 告知 + 邀请 · 难度 ★★',
        'en': 'Suppose your class is to hold a charity sale for kids in need of help. Write your classmates an email to 1) inform them about the details, and 2) encourage them to participate. You should write about 100 words on the ANSWER SHEET. Do not use your own name. Use "Li Ming" instead. Do not write your address. (10 points)',
        'cn': '假设你们班将为需要帮助的孩子举办一场慈善义卖。给同学们写一封邮件：1）告知活动详情；2）鼓励大家参加。写约 100 词，署名用「Li Ming」，不要写地址。（10 分）',
    },
    'steps': [
        {'no': 1, 'title': '审题分析 + 写作思路',
         'analysis': '收信人是<b>全班同学</b>。核心动作是「<b>告知 + 邀请</b>」：既告知慈善义卖的时间、地点、目的等详情，又鼓励大家参加。',
         'thinking': '第一段表明「告知义卖并鼓励参加」；第二段交代时间、地点、义卖目的 + 参加的意义；第三段期盼大家参加。',
         'thinking2': '告知义卖安排 → 时间地点 → 义卖目的 → 参加的意义',
         'thinking3': '鼓励报名 → 期盼大家参加'},
        {'no': 2, 'title': '选择第二段核心句式方案（四句 · 定位 50 句）',
         'note': '四句分工：交代详情 → 目的 → 意义 → 期待。左边是讲义原句与序号，右边才是要背的骨架。',
         'rows': [
             row2('活动的基本信息', 'The charity sale will be held in... at...', '第 1 句',
                  '[[Scheduled for]] 3:00 p.m. on Sunday, December 19th, the event will take place on the playground.',
                  '活动定于 12 月 19 日（周日）下午 3:00 在操场举行。'),
             row2('活动的主题目的', 'The purpose of the sale is to...', '第 6 句',
                  '[[The purpose of the sale is to]] raise money for kids in need of help.',
                  '义卖的目的是为需要帮助的孩子筹集善款。'),
             row2('活动的收获', 'This will be a memorable and rewarding experience...', '第 17 句',
                  '[[I am certain you will not only enjoy]] the activity but also contribute to a good cause.',
                  '我相信你不仅会享受这次活动，还会为公益事业出一份力。'),
             row2('收获与期待', 'I am confident that... not only... but also...', '第 50 句',
                  '[[I am certain you will not only enjoy]] the activity [[but also gain]] a memorable experience.',
                  '我相信你不仅会享受这次活动，还会收获一段难忘的经历。'),
         ]},
        {'no': 3, 'title': '开始默写（10 分钟）· 用我的模板骨架替换',
         'instruction': '讲义原稿先自己默写一遍，再对照下面的模板替换版。点任意句子看中文。',
         'pdfEn': 'Dear Classmates,\nI am writing this letter in order to inform you of the details of our charity sale and encourage you to participate.\nThe details can be listed as follows. The charity sale will be held in the playground at 3:00 p.m. on Sunday, December 19th. The purpose of the sale is to raise money for kids in need of help. This will be a memorable and rewarding experience for everyone involved. I am confident that you will not only enjoy the activity but also contribute to a good cause.\nWe would appreciate it very much if you could accept our invitation. I am looking forward to hearing from you soon.\nYours sincerely,\nLi Ming',
         'pdfCn': '亲爱的同学们：\n我写这封信是为了告知慈善义卖的详情，并鼓励大家参加。\n详情如下。慈善义卖将于 12 月 19 日（周日）下午 3:00 在操场举行。义卖的目的是为需要帮助的孩子筹集善款。这将是每个参与者都难忘而有收获的经历。我相信你们不仅会享受这次活动，还会为公益事业出一份力。\n如果您能接受我们的邀请，我们将不胜感激。期待很快收到您的来信。\n谨启，\n李明',
         'salutation': 'Dear Classmates,',
         'close': 'Yours sincerely,\nLi Ming',
         'paras': [
             {'no': 1, 'cn': '我们学校将举办一场为需要帮助的孩子筹款的慈善义卖，我想邀请你参加。',
              'sents': [
                  sent('[[Our university is going to hold]] a charity sale for kids in need of help, and I would like to invite you to participate.',
                       '我们学校将举办一场为需要帮助的孩子筹款的慈善义卖，我想邀请你参加。', '第一段 · 活动 + 邀请骨架'),
              ]},
             {'no': 2, 'cn': '相关信息如下。义卖定于 12 月 19 日（周日）下午 3:00 在操场举行。义卖目的是为需要帮助的孩子筹款。我相信你不仅会享受这次活动，还会为公益事业出一份力。',
              'sents': [
                  sent('[[Here is the relevant information:]]', '相关信息如下。', '第二段 · 详情引出句'),
                  sent('[[Scheduled for]] 3:00 p.m. on Sunday, December 19th, the event will take place on the playground.',
                       '活动定于 12 月 19 日（周日）下午 3:00 在操场举行。', '第二段 · 活动时间地点骨架'),
                  sent('[[The purpose of the sale is to]] raise money for kids in need of help.',
                       '义卖的目的是为需要帮助的孩子筹集善款。', '第二段 · 主题目的骨架'),
                  sent('[[I am certain you will not only]] enjoy the activity [[but also]] contribute to a good cause.',
                       '我相信你不仅会享受这次活动，还会为公益事业出一份力。', '第二段 · not only...but also 效果句'),
              ]},
             {'no': 3, 'cn': '如果你能本周五前确认参加，我将不胜感激。',
              'sents': [
                  sent('[[I would appreciate it very much if you could]] confirm your participation by this Friday.',
                       '如果你能本周五前确认参加，我将不胜感激。', '第三段 · 收尾句骨架'),
              ]},
         ],
         'tips': [
             '时间地点用 Scheduled for ... the event will take place ...，一句搞定，别拆成两句。',
             '「意义」句走 I am certain you will not only ... but also ...，把「参加」和「公益」连起来。',
             '对象是同学，语气平等，别用 formal complaint 那类收尾。',
         ]},
        {'no': 4, 'title': '举一反三（同类信型辐射）',
         'rows': [
             {'year': '2015 英二', 'type': '通知（介绍夏令营 + 招募志愿者）', 'level': '★★'},
             {'year': '2010 / 2020 / 2023 英一', 'type': '通知（招募 / 告知）', 'level': '★★'},
         ],
         'note': '同一套骨架：Our university is going to hold → Here is the relevant information → Scheduled for → 收尾。'},
        {'no': 5, 'title': '补充升级功能句 · 同样用我的模板替换',
         'note': '讲义原句仅作对照，右侧才背。详情走 Here is the relevant information，参与意义走 not only...but also。',
         'rows': [
             row5('I am writing to fill you in on the charity sale and to invite you to join.',
                  '我写信是想向你说明慈善义卖的情况，并邀请你参加，用于第一段。', '第一段',
                  '[[I would like to inform you of]] the details of our charity sale and invite you to join.',
                  '我想告知你慈善义卖的详情并邀请你参加。', '第一段 · 告知来意骨架'),
             row5('The proceeds will go directly to kids in need of help.',
                  '所得款项将直接用于需要帮助的孩子，用于第二段。', '第二段',
                  '[[The purpose of the sale is to]] raise money for kids in need of help.',
                  '义卖的目的是为需要帮助的孩子筹款。', '第二段 · 主题目的骨架'),
             row5('Your participation would mean a great deal to those children.',
                  '你的参与对那些孩子意义重大，用于第二段。', '第二段',
                  '[[Your participation would]] mean a great deal to those children.',
                  '你的参与对那些孩子意义重大。', '第二段 · 参与意义骨架'),
             row5('Every item you buy will help brighten the lives of children in need.',
                  '你购买的每一件物品都将帮助点亮需要帮助的孩子们的生活，用于第二段。', '第二段',
                  '[[By doing so, you can]] brighten the lives of children in need.',
                  '这样你就能点亮需要帮助的孩子的生活。', '第二段 · 效果句骨架'),
             row5('Your participation, however small, will make a real difference to these kids.',
                  '你的参与，无论多小，都会对这些孩子产生实实在在的影响，用于第二段。', '第二段',
                  '[[I am certain your participation will]] make a real difference to these kids.',
                  '我相信你的参与会给这些孩子带来实实在在的改变。', '第二段 · I am certain 骨架'),
         ]},
    ],
})

# ══════════════════════ 2014 介绍 + 求助 ══════════════════════
PAPERS.append({
    'year': 2014, 'type': '介绍 + 求助', 'level': '★★★★★', 'pages': '26–27',
    'prompt': {
        'tag': '2014 · 英语二 Part A · 介绍 + 求助 · 难度 ★★★★★',
        'en': 'Suppose you are going to study abroad and share an apartment with John, a local student. Write him an email to 1) tell him about your living habits, and 2) ask for advice about living there. You should write about 100 words on the ANSWER SHEET. Do not use your own name. Use "Li Ming" instead. Do not write your address. (10 points)',
        'cn': '假设你即将出国留学，将与当地学生约翰合住一间公寓。给他写一封邮件：1）告诉他你的生活习惯；2）就当地生活征求建议。写约 100 词，署名用「Li Ming」。（10 分）',
    },
    'steps': [
        {'no': 1, 'title': '审题分析 + 写作思路',
         'analysis': '收信人是<b>未来合租室友 John</b>。核心动作是「<b>介绍 + 求助</b>」：介绍自己的生活习惯，并请教在当地生活的建议，便于两人相处。',
         'thinking': '第一段表明「介绍自己 + 请教建议」；第二段介绍生活习惯（作息、爱好等，注意礼貌）；第三段请教生活建议、表示感谢。',
         'thinking2': '介绍作息与爱好 → 展示真实生活习惯 → 注意礼貌语气的分寸',
         'thinking3': '请教生活建议 → 表示感谢 → 期待回复'},
        {'no': 2, 'title': '选择第二段核心句式方案（三句话 · 定位 50 句）',
         'note': '讲义后两句都带 so that / if you could 结构，模板库里对应 Before...it is worth... 与 I would appreciate it if...。',
         'rows': [
             row2('通用型', 'it is necessary for me to..., which can really help...', '第 41 句变体',
                  '[[Before]] moving in, [[it is worth]] mentioning that I go to bed early, so that I can keep a clear head the next day.',
                  '入住前提一下我习惯早睡，这样第二天能保持清醒。'),
             row2('通用型', 'I wonder if you can... so that...', '第 43 句',
                  '[[Could you tell me more about]] the noise rules, so that I can arrange my guitar practice properly.',
                  '你能多说说噪音方面的规矩吗？这样我能安排好练吉他。'),
             row2('感谢和道歉', 'I would be extremely grateful if you could...', '第 34 句',
                  '[[I would appreciate it very much if you could]] offer me some advice about living there.',
                  '如果你能给我一些当地生活的建议，我将不胜感激。'),
         ]},
        {'no': 3, 'title': '开始默写（10 分钟）· 用我的模板骨架替换',
         'instruction': '讲义原稿先自己默写一遍，再对照下面的模板替换版。点任意句子看中文。',
         'pdfEn': 'Dear John,\nI hope this email finds you well and I\'m truly excited about studying abroad and sharing the apartment with you. I\'m writing to briefly introduce my living habits and ask for your valuable advice.\nThe details can be listed as follows. To begin with, it is necessary for me to go to bed early, which can really help me keep a clear head the next day. Meanwhile, I wonder if you can put up with slight noise, so that I can play the guitar in the bedroom. Finally, I would be extremely grateful if you could offer me some advice about living there.\nPlease don\'t hesitate to let me know if you have any questions or concerns. I am looking forward to hearing from you soon.\nYours sincerely,\nLi Ming',
         'pdfCn': '亲爱的 John：\n展信佳，出国留学并和你合住一间公寓，我真的很兴奋。我写信是为了简单介绍我的生活习惯，并寻求你的宝贵建议。\n具体情况如下。首先，我需要早点睡觉，这能让我第二天保持清醒的头脑。同时，我想知道你是否能接受轻微噪音，这样我就能在卧室弹吉他。最后，如果你能给我一些当地生活的建议，我将非常感激。\n如果你有任何问题或关切，请随时告诉我。期待你的回信。\n谨启，\n李明',
         'salutation': 'Dear John,',
         'close': 'Yours sincerely,\nLi Ming',
         'paras': [
             {'no': 1, 'cn': '很高兴得知是你将和我合住。我想简单介绍一下我的生活习惯，并请教你的建议。',
              'sents': [
                  sent('[[I was delighted to hear that]] you will be my roommate during my overseas study.',
                       '很高兴得知你将在我留学期间做我的室友。', '第一段 · 开头句骨架'),
                  sent('[[I would be glad to share some details about]] my living habits and ask for your advice.',
                       '我想简单介绍我的生活习惯并请教你的建议。', '第一段 · 来意句骨架'),
              ]},
             {'no': 2, 'cn': '相关信息如下。入住前提一下我习惯早睡，这样第二天能保持清醒。你能告诉我噪音方面的规矩吗？我想在卧室弹吉他。如果你能给我一些当地生活的建议，我将不胜感激。',
              'sents': [
                  sent('[[Here is the relevant information:]]', '相关信息如下。', '第二段 · 详情引出句'),
                  sent('[[Before]] moving in, [[it is worth]] mentioning that I go to bed early, so that I can keep a clear head the next day.',
                       '入住前提一下我习惯早睡，这样第二天能保持清醒。', '第二段 · Before...it is worth 骨架'),
                  sent('[[Could you tell me more about]] the noise rules? I would like to play the guitar in the bedroom.',
                       '你能多说说噪音方面的规矩吗？我想在卧室弹吉他。', '第二段 · 求助句骨架'),
                  sent('[[I would appreciate it very much if you could]] offer me some advice about living there.',
                       '如果你能给我一些当地生活的建议，我将不胜感激。', '第二段 · 感谢求助骨架'),
              ]},
             {'no': 3, 'cn': '如果你有任何问题，请随时联系我。',
              'sents': [
                  sent('[[Should you have any further questions, please feel free to contact me.]]',
                       '如果你有任何问题，请随时联系我。', '第三段 · 收尾句骨架'),
              ]},
         ],
         'tips': [
             '这是<b>最难的一篇</b>：求助要具体，别只写 give me some advice。',
             '作息和噪音两句都要落到具体动作（go to bed early / play the guitar），否则空转。',
             '语气要礼貌：Could you tell me... + I would appreciate it if... 两处不能少。',
         ]},
        {'no': 4, 'title': '举一反三（同类信型辐射）',
         'rows': [
             {'year': '2006 早年', 'type': '求助 + 说明（寻找资助对象）', 'level': '★★★'},
             {'year': '2017 英二', 'type': '介绍 + 说明', 'level': '★★★★'},
             {'year': '2020 英二', 'type': '介绍 + 建议', 'level': '★★★'},
         ],
         'note': '同一套骨架：I was delighted to hear that → Here is the relevant information → Before...it is worth → 感谢求助收尾。'},
        {'no': 5, 'title': '补充升级功能句 · 同样用我的模板替换',
         'note': '讲义原句仅作对照，右侧才背。来意走 I would be glad to share，求助走 Could you tell me / I would appreciate it if。',
         'rows': [
             row5('I am writing to fill you in on my daily routine and to ask for a few pointers.',
                  '我写信是想向你说明我的日常作息，并请教几点建议，用于第一段。', '第一段',
                  '[[I would be glad to share some details about]] my daily routine and ask for a few pointers.',
                  '我想介绍一下我的日常作息并请教几点建议。', '第一段 · 来意句骨架'),
             row5('I would really value your advice on how to settle in there.',
                  '我真的很想听听你对如何在那里安顿下来的建议，用于第三段。', '第三段',
                  '[[I would appreciate it very much if you could]] advise me on how to settle in there.',
                  '如果你能就如何安顿下来给我建议，我将不胜感激。', '第三段 · 求助骨架'),
             row5('Should anything in my habits bother you, please do not hesitate to let me know.',
                  '如果我的任何习惯可能打扰到你，请务必告诉我，用于第三段。', '第三段',
                  '[[Should anything in my habits bother you, please]] do not hesitate to let me know.',
                  '如果我的习惯打扰到你，请务必告诉我。', '第三段 · Should 倒装骨架'),
             row5('I tend to keep early hours and prefer a quiet environment in the evening.',
                  '我习惯早睡早起，晚上喜欢安静的环境，用于第二段。', '第二段',
                  '[[I tend to]] keep early hours and prefer a quiet environment in the evening.',
                  '我习惯早睡早起，晚上喜欢安静的环境。', '第二段 · I tend to 骨架'),
             row5('I would really appreciate any tips you might have on settling in there.',
                  '如果你对在那里安顿下来有任何建议，我将非常感激，用于第三段。', '第三段',
                  '[[I would appreciate it very much if you could]] share any tips on settling in there.',
                  '如果你能分享安顿下来的经验，我将不胜感激。', '第三段 · 感谢求助骨架'),
         ]},
    ],
})

# ══════════════════════ 2017 介绍 + 说明 ══════════════════════
PAPERS.append({
    'year': 2017, 'type': '介绍 + 说明', 'level': '★★★★', 'pages': '28–29',
    'prompt': {
        'tag': '2017 · 英语二 Part A · 介绍 + 说明 · 难度 ★★★★',
        'en': 'Suppose you are invited by Professor Williams to give a presentation about Chinese culture to a group of international students. Write a reply to 1) accept the invitation, and 2) introduce the key points of your presentation.',
        'cn': '假设威廉姆斯教授邀请你为一群国际学生做一场关于中国文化的报告。写一封回信：1）接受邀请；2）介绍你报告的重点。（10 分）',
    },
    'steps': [
        {'no': 1, 'title': '审题分析 + 写作思路',
         'analysis': '这是<b>答复信</b>——Williams 教授邀请你给国际学生做中国文化展示，你要回复。实质动作是「<b>介绍 + 说明</b>」：先接受邀请，再介绍展示的要点。',
         'thinking': '第一段接受邀请；第二段介绍展示要点（聚焦中国传统节日等，说明意义）；第三段感谢邀请、期待安排。',
         'thinking2': '接受邀请 → 聚焦中国传统节日 → 讲清文化意义 → 让展示有重点',
         'thinking3': '感谢邀请 → 期待具体安排'},
        {'no': 2, 'title': '选择第二段核心句式方案（三句话 · 定位 50 句）',
         'note': '讲义「My presentation will focus on...」在本站库里没有逐字对应句，已换成同功能的 Themed around...will showcase...。',
         'rows': [
             row2('介绍内容', 'My presentation will focus on..., which are...', '无对应句',
                  '[[Themed around]] traditional Chinese festivals, the presentation will [[showcase]] the most important parts of Chinese culture.',
                  '展示以中国传统节日为主题，呈现中国文化最重要的部分。'),
             row2('通用型', 'The presentation allows... to experience different cultures...', '第 49 句',
                  '[[The presentation allows]] the international students to experience different cultures and social customs.',
                  '这场展示让国际学生体验不同的文化与社会习俗。'),
             row2('通用型', 'I am confident that... not only... but also...', '第 50 句',
                  '[[I am certain they will not only]] learn about Chinese culture [[but also]] draw inspiration from it.',
                  '我相信他们不仅会了解中国文化，还会从中汲取灵感。'),
         ]},
        {'no': 3, 'title': '开始默写（10 分钟）· 用我的模板骨架替换',
         'instruction': '讲义原稿先自己默写一遍，再对照下面的模板替换版。点任意句子看中文。',
         'pdfEn': 'Dear Professor Williams,\nI am very glad to receive your invitation to give a presentation about Chinese culture. I am writing this letter in order to accept your invitation and introduce the key points of my presentation.\nThe details can be listed as follows. My presentation will focus on traditional Chinese festivals, which are among the most important parts of Chinese culture. The presentation allows the international students to experience different cultures and social customs. I am confident that they will not only have the opportunity to learn about Chinese culture, but also to draw inspiration from it.\nThank you again for your kind invitation. I am looking forward to hearing from you soon.\nYours sincerely,\nLi Ming',
         'pdfCn': '尊敬的 Williams 教授：\n很高兴收到您的邀请，让我为国际学生做一场关于中国文化的展示。我写这封信是为了接受您的邀请，并介绍我展示的要点。\n详情如下。我的展示将聚焦中国传统节日，它们是中国文化最重要的组成部分之一。这场展示能让国际学生体验不同的文化与社会习俗。我相信他们不仅有机会了解中国文化，还能从中汲取灵感。\n再次感谢您的盛情邀请。期待很快收到您的来信。\n谨启，\n李明',
         'salutation': 'Dear Professor Williams,',
         'close': 'Yours sincerely,\nLi Ming',
         'paras': [
             {'no': 1, 'cn': '感谢你邀请我做这场中国文化展示，我非常乐意接受。',
              'sents': [
                  sent('[[Thank you for inviting me to]] give a presentation about Chinese culture. [[I would be delighted to accept.]]',
                       '感谢你邀请我做这场中国文化展示，我非常乐意接受。', '第一段 · 接受邀请骨架'),
              ]},
             {'no': 2, 'cn': '相关信息如下。展示以中国传统节日为主题，呈现中国文化最重要的部分。这场展示让国际学生体验不同的文化与社会习俗。我相信他们不仅会了解中国文化，还会从中汲取灵感。',
              'sents': [
                  sent('[[Here is the relevant information:]]', '相关信息如下。', '第二段 · 详情引出句'),
                  sent('[[Themed around]] traditional Chinese festivals, the presentation will [[showcase]] the most important parts of Chinese culture.',
                       '展示以中国传统节日为主题，呈现中国文化最重要的部分。', '第二段 · Themed around 骨架'),
                  sent('[[The presentation allows]] the international students to experience different cultures and social customs.',
                       '这场展示让国际学生体验不同的文化与社会习俗。', '第二段 · allows...to experience 骨架'),
                  sent('[[I am certain they will not only]] learn about Chinese culture [[but also]] draw inspiration from it.',
                       '我相信他们不仅会了解中国文化，还会从中汲取灵感。', '第二段 · not only...but also 效果句'),
              ]},
             {'no': 3, 'cn': '如果你能本周五前告知安排，我将不胜感激。',
              'sents': [
                  sent('[[I would appreciate it very much if you could]] let me know the arrangements by this Friday.',
                       '如果你能本周五前告知安排，我将不胜感激。', '第三段 · 收尾句骨架'),
              ]},
         ],
         'tips': [
             '这是<b>答复信</b>：第一段先接受邀请（Thank you for inviting me to... I would be delighted to accept），别写成主动邀请。',
             '展示内容要落到具体载体（traditional Chinese festivals），别只写 Chinese culture。',
             '「意义」用 not only...but also 连接 learn 与 draw inspiration，层次才清楚。',
         ]},
        {'no': 4, 'title': '举一反三（同类信型辐射）',
         'rows': [
             {'year': '2020 英二', 'type': '介绍 + 建议（介绍景点）', 'level': '★★★'},
             {'year': '2019 英一', 'type': '答复（介绍项目）', 'level': '★★★'},
         ],
         'note': '同一套骨架：Thank you for inviting me to → Here is the relevant information → Themed around → not only...but also。'},
        {'no': 5, 'title': '补充升级功能句 · 同样用我的模板替换',
         'note': '讲义原句仅作对照，右侧才背。接受走 Thank you for inviting me to，展示内容走 Themed around / showcase。',
         'rows': [
             row5('I am delighted to accept your kind invitation.',
                  '我很乐意接受您的诚挚邀请，用于第一段。', '第一段',
                  '[[Thank you for inviting me to]] this event. [[I would be delighted to accept.]]',
                  '感谢你邀请我参加这次活动，我非常乐意接受。', '第一段 · 接受邀请骨架'),
             row5('The presentation is designed to offer a window into the richness of Chinese culture.',
                  '这次展示旨在为深入了解博大精深的中国文化打开一扇窗，用于第二段。', '第二段',
                  '[[Themed around]] Chinese culture, the presentation will [[showcase]] its richness.',
                  '展示以中国文化为主题，呈现其博大精深。', '第二段 · Themed around 骨架'),
             row5('It would give me great pleasure to share the beauty of Chinese culture with you.',
                  '能与你分享中国文化之美，我将倍感荣幸，用于第三段。', '第三段',
                  '[[It gives me great pleasure to]] share the beauty of Chinese culture with you.',
                  '能与你分享中国文化之美，我倍感荣幸。', '第三段 · It gives me great pleasure 骨架'),
             row5('The presentation will showcase the highlights of traditional Chinese festivals.',
                  '这次展示将呈现中国传统节日的精华，用于第二段。', '第二段',
                  '[[It will feature]] the highlights of traditional Chinese festivals.',
                  '展示将呈现中国传统节日的精华。', '第二段 · It will feature 骨架'),
             row5('I will also touch on how these festivals reflect the values of Chinese culture.',
                  '我还会谈到这些节日如何体现中国文化的价值观，用于第二段。', '第二段',
                  '[[These customs reflect]] the values people place on family and harmony.',
                  '这些习俗体现了人们对家庭与和谐的重视。', '第二段 · These customs reflect 骨架'),
         ]},
    ],
})

# ══════════════════════ 2018 道歉 + 解释 + 建议 ══════════════════════
PAPERS.append({
    'year': 2018, 'type': '道歉 + 解释 + 建议', 'level': '★★', 'pages': '30–31',
    'prompt': {
        'tag': '2018 · 英语二 Part A · 道歉 + 解释 + 建议 · 难度 ★★',
        'en': 'Suppose you have to cancel your travel plan and will not be able to visit Professor Smith. Write him an email to 1) apologize and explain the situation, and 2) suggest a future meeting. You should write about 100 words on the ANSWER SHEET. Do not use your own name. Use "Li Ming" instead. Do not write your address. (10 points)',
        'cn': '假设你不得不取消旅行计划，无法拜访史密斯教授。给他写一封邮件：1）道歉并说明情况；2）建议改日会面。写约 100 词，署名用「Li Ming」。（10 分）',
    },
    'steps': [
        {'no': 1, 'title': '审题分析 + 写作思路',
         'analysis': '收信人是 <b>Smith 教授</b>。核心动作是「<b>道歉 + 解释 + 建议</b>」：道歉并解释无法拜访的原因，再建议未来改期会面。',
         'thinking': '第一段表明「道歉 + 取消拜访」；第二段解释原因 + 建议改期会面；第三段再次致歉、期待回复。',
         'thinking2': '说明冲突原因 → 解释为何取消 → 主动提出改期 → 给可选时间',
         'thinking3': '再次致歉 → 期待回复确认'},
        {'no': 2, 'title': '选择第二段核心句式方案（三句话 · 定位 50 句）',
         'note': '讲义三句分别是「解释原因 / 自写过渡 / 建议改期」，模板库都有对应骨架，直接照抄即可。',
         'rows': [
             row2('解释原因（通用型）', 'Due to..., it is impossible for me to...', '第 42 句',
                  '[[I must admit that]] the cancellation was primarily due to an innovation contest at my university next week.',
                  '我必须承认，取消主要是因为下周学校的一场创新比赛。'),
             row2('自写过渡', 'Therefore, I have to cancel my travel plan.', '无对应句',
                  '[[Therefore,]] I have to cancel my travel plan.',
                  '因此，我不得不取消旅行计划。'),
             row2('建议改期（通用型）', 'I wonder if you have free time... so that...', '第 43 句',
                  '[[Could we reschedule our meeting for]] next month? If that does not suit your schedule, I would be happy to meet at another time.',
                  '我们能把会面改到下个月吗？若不方便，我很乐意另约时间。'),
         ]},
        {'no': 3, 'title': '开始默写（10 分钟）· 用我的模板骨架替换',
         'instruction': '讲义原稿先自己默写一遍，再对照下面的模板替换版。点任意句子看中文。',
         'pdfEn': 'Dear Professor Smith,\nI am writing to express my regret that I have to cancel my trip and will not be able to visit you next week. I am writing this letter in order to apologize for my decision.\nDue to the innovation contest to be held in my university next week, it is impossible for me to visit you. Therefore, I have to cancel my travel plan. I wonder if you have free time next month so that I can visit you and ask you some questions.\nPlease accept my sincere apology for any inconvenience that I have caused. I am looking forward to your reply at your earliest convenience.\nYours sincerely,\nLi Ming',
         'pdfCn': '尊敬的 Smith 教授：\n我想表达我的遗憾——我不得不取消旅行，下周无法拜访您了。我写这封信是为我的决定道歉。\n取消的原因是下周我校将举办一场创新比赛。因此，我不得不取消旅行计划。我想知道您下个月是否有空，这样我就能拜访您并请教一些问题。\n对于我造成的任何不便，请接受我诚挚的歉意。期待您尽早回复。\n谨启，\n李明',
         'salutation': 'Dear Professor Smith,',
         'close': 'Yours sincerely,\nLi Ming',
         'paras': [
             {'no': 1, 'cn': '我一直期待着我们的会面，但恐怕无法出席。请接受我诚挚的歉意，请允许我说明情况。',
              'sents': [
                  sent('[[I have been looking forward to our scheduled meeting, but I am afraid I will be unable to attend. Please accept my sincere apologies and allow me to explain the situation.]]',
                       '我一直期待着我们的会面，但恐怕无法出席。请接受我诚挚的歉意，请允许我说明情况。', '第一段 · 道歉开头骨架'),
              ]},
             {'no': 2, 'cn': '我必须承认，取消主要是因为下周学校的一场创新比赛。因此，我不得不取消旅行计划。我们能把会面改到下个月吗？若不方便，我很乐意另约时间。',
              'sents': [
                  sent('[[I must admit that]] the cancellation was primarily due to an innovation contest at my university next week.',
                       '我必须承认，取消主要是因为下周学校的一场创新比赛。', '第二段 · 解释原因骨架'),
                  sent('[[Therefore,]] I have to cancel my travel plan.',
                       '因此，我不得不取消旅行计划。', '第二段 · 过渡句'),
                  sent('[[Could we reschedule our meeting for]] next month? If that does not suit your schedule, I would be happy to meet at another time.',
                       '我们能把会面改到下个月吗？若不方便，我很乐意另约时间。', '第二段 · 建议改期骨架'),
              ]},
             {'no': 3, 'cn': '如果你能尽早回复，我将不胜感激。',
              'sents': [
                  sent('[[I would appreciate it very much if you could]] reply at your earliest convenience.',
                       '如果你能尽早回复，我将不胜感激。', '第三段 · 收尾句骨架'),
              ]},
         ],
         'tips': [
             '第一段用 I have been looking forward to...but I am afraid... 一句带过歉意，别两句 I am writing to。',
             '解释原因用 I must admit that...primarily due to...，比 Due to 更自然。',
             '改期句要给出备选（If that does not suit...I would be happy to...），显得真诚。',
         ]},
        {'no': 4, 'title': '举一反三（同类信型辐射）',
         'rows': [{'year': '2008 早年', 'type': '道歉 + 建议（忘记还 CD）', 'level': '★★'}],
         'note': '同一套骨架：道歉开头 → I must admit that...due to → Could we reschedule → 感谢回复。'},
        {'no': 5, 'title': '补充升级功能句 · 同样用我的模板替换',
         'note': '讲义原句仅作对照，右侧才背。道歉走 It is with great regret / I must apologize，改期走 Could we reschedule。',
         'rows': [
             row5('I am writing to apologize for the cancellation and to propose an alternative.',
                  '我写信是为取消行程道歉，并提议一个替代方案，用于第一段。', '第一段',
                  '[[Please allow me to apologize for]] the cancellation and propose an alternative.',
                  '请允许我为取消行程道歉，并提议一个替代方案。', '第一段 · 道歉来意骨架'),
             row5('I will make it up to you when we next meet.',
                  '下次见面我一定补偿您，用于第二段。', '第二段',
                  '[[I would be happy to]] make it up to you when we next meet.',
                  '下次见面我很乐意补偿您。', '第二段 · I would be happy to 骨架'),
             row5('I sincerely regret any inconvenience this may cause you.',
                  '我由衷地为可能给您带来的不便表示歉意，用于第三段。', '第三段',
                  '[[I sincerely regret]] any inconvenience this may cause you.',
                  '我由衷为可能造成的不便表示歉意。', '第三段 · 致歉骨架'),
             row5('Something unexpected has come up, which forces me to cancel my visit.',
                  '出了点突发状况，我不得不取消这次拜访，用于第二段。', '第二段',
                  '[[I must admit that]] something unexpected has come up, which forces me to cancel my visit.',
                  '我必须承认出了点突发状况，我不得不取消拜访。', '第二段 · 解释原因骨架'),
             row5('I would be glad to make another arrangement that suits your schedule.',
                  '我很乐意另作安排，以配合您的日程，用于第二段。', '第二段',
                  '[[I would be happy to]] make another arrangement that suits your schedule.',
                  '我很乐意另作安排以配合您的日程。', '第二段 · 改期骨架'),
         ]},
    ],
})

# ══════════════════════ 2019 建议 + 告知（原有，保留全文） ══════════════════════
_OLD_PATH = 'pwa/data/_old_small_drill.json'
if os.path.exists(_OLD_PATH):
    with io.open(_OLD_PATH, encoding='utf-8') as _f:
        _old = json.load(_f)
else:  # 旧备份文件未入库时，回退到当前输出里的 2019 原文
    with io.open('pwa/data/small_drill.json', encoding='utf-8') as _f:
        _old = next(p for p in json.load(_f)['papers'] if p['year'] == 2019)
_old_paper = {
    'year': 2019, 'type': '建议 + 告知', 'level': '★★★', 'pages': '32–33',
    'prompt': _old['prompt'],
    'steps': _old['steps'],
}
# 原第三步补 wordCount 字段（现由句子计算，UI 直接算）
_old_paper['steps'][0]['thinking2'] = '给出辩题 → 说明理由 → 交代时间地点 → 补上准备事项'
_old_paper['steps'][0]['thinking3'] = '征询对方意见 → 期待回复'
PAPERS.append(_old_paper)

# ══════════════════════ 2024 介绍 + 征询 ══════════════════════
PAPERS.append({
    'year': 2024, 'type': '介绍 + 征询', 'level': '★★★★★', 'pages': '34–36',
    'prompt': {
        'tag': '2024 · 英语二 Part A · 介绍 + 征询 · 难度 ★★★★★',
        'en': 'Suppose you and Jack are going to do a survey on the protection of old houses in an ancient town. Write him an email to 1) put forward your plan, and 2) ask for his opinion. Write your answer in about 100 words on the ANSWER SHEET. Do not use your own name in your email; use "Li Ming" instead. (10 points)',
        'cn': '假设你和杰克将对一座古镇的老房子保护情况开展调查。给他写一封邮件：1）提出你的计划；2）征求他的意见。写约 100 词，署名用「Li Ming」。（10 分）',
    },
    'steps': [
        {'no': 1, 'title': '审题分析 + 写作思路',
         'analysis': '收信人是<b>搭档 Jack</b>，你们要做古镇老房子保护的调查。核心动作是「<b>介绍 + 征询</b>」：提出你的调查计划，并征求他的意见。',
         'thinking': '第一段表明「提出计划 + 征询意见」；第二段介绍计划（查资料 → 实地走访 → 访谈居民）；第三段征求意见、期待回复。',
         'thinking2': '查资料摸清背景 → 实地走访看现状 → 访谈居民收一手意见 → 汇总成方案',
         'thinking3': '征求搭档意见 → 期待回复确认'},
        {'no': 2, 'title': '选择第二段核心句式方案（三句话 · 做计划，无逐字对应句）',
         'note': '讲义三句都是自写，本站库没有逐字对应。已换成同功能的 Before...it is worth / Equally importantly / Finally, try to 三个骨架。讲义末尾另附「制定计划 / 征求意见」补充句，见第五步。',
         'rows': [
             row2('自写（做计划）', 'Firstly, we can start with some desk research...', '无对应句',
                  '[[Before]] the field trip, [[it is worth]] starting with desk research on official policies and the town\'s history.',
                  '实地走访前，值得先做案头研究，查官方政策和镇史。'),
             row2('自写（做计划）', 'Then, during our field trip...', '无对应句',
                  '[[Equally importantly,]] during our visit we will take photos, interview residents and document the buildings\' conditions.',
                  '同样重要的是，走访期间我们会拍照、访谈居民并记录建筑状况。'),
             row2('自写（做计划）', 'Finally, we will analyze...', '无对应句',
                  '[[Finally, try to]] analyze all the findings and draft a report with practical suggestions.',
                  '最后，尽量分析所有发现并起草一份附切实建议的报告。'),
         ]},
        {'no': 3, 'title': '开始默写（10 分钟）· 用我的模板骨架替换',
         'instruction': '讲义原稿先自己默写一遍，再对照下面的模板替换版。点任意句子看中文。',
         'pdfEn': 'Dear Jack,\nI am very pleased to learn that we will be conducting a survey on the preservation of historical buildings in an ancient town. I am writing to outline my preliminary plan and seek your valuable opinion.\nThe details can be listed as follows. Firstly, we can start with some desk research on official policies and the town\'s history. Then, during our field trip, we will take photos, interview residents and officials, and document the buildings\' conditions. Finally, we will analyze all findings and write a report with practical suggestions. What\'s your opinion on it? Please let me know if you have any suggestions.\nYours sincerely,\nLi Ming',
         'pdfCn': '亲爱的 Jack：\n我非常高兴地得知，我们将对一座古镇的历史建筑保护情况开展调查。我写信是为了概述我的初步计划，并征求你宝贵的意见。\n具体情况如下。首先，我们可以从一些关于官方政策和该镇历史的案头研究开始。然后，在实地考察中，我们将拍照、采访居民和工作人员，并记录建筑物的状况。最后，我们将分析所有发现，并撰写一份附有切实建议的报告。你对此有什么看法？如果有任何建议，请告诉我。\n谨启，\n李明',
         'salutation': 'Dear Jack,',
         'close': 'Yours sincerely,\nLi Ming',
         'paras': [
             {'no': 1, 'cn': '考虑到我们要做的古镇老房子保护调查，我想分享我的计划并听听你的看法。',
              'sents': [
                  sent('[[Having given some thought to our]] survey on the preservation of old houses, I would like to share my plan with you and hear your views.',
                       '考虑到我们要做的老房子保护调查，我想分享我的计划并听听你的看法。', '第一段 · 计划 + 征询骨架'),
              ]},
             {'no': 2, 'cn': '相关信息如下。实地走访前，值得先做案头研究，查官方政策和镇史。同样重要的是，走访期间我们会拍照、访谈居民并记录建筑状况。最后，尽量分析所有发现并起草一份附切实建议的报告。',
              'sents': [
                  sent('[[Here is the relevant information:]]', '相关信息如下。', '第二段 · 详情引出句'),
                  sent('[[Before]] the field trip, [[it is worth]] starting with desk research on official policies and the town\'s history.',
                       '实地走访前，值得先做案头研究，查官方政策和镇史。', '第二段 · Before...it is worth 骨架'),
                  sent('[[Equally importantly,]] during our visit we will take photos, interview residents and document the buildings\' conditions.',
                       '同样重要的是，走访期间我们会拍照、访谈居民并记录建筑状况。', '第二段 · 衔接词② + 具体动作'),
                  sent('[[Finally, try to]] analyze all the findings and draft a report with practical suggestions.',
                       '最后，尽量分析所有发现并起草一份附切实建议的报告。', '第二段 · 衔接词③ + 收尾动作'),
              ]},
             {'no': 3, 'cn': '我上面概述的计划可行吗？我很乐意做出调整。',
              'sents': [
                  sent('[[Would the plan I have outlined work for you? I would be happy to make adjustments.]]',
                       '我上面概述的计划可行吗？我很乐意做出调整。', '第三段 · 征询意见骨架'),
              ]},
         ],
         'tips': [
             '这是<b>最难的一篇</b>：难点在「做计划」的三个环节，想不到就写不出。记牢：案头研究 → 实地走访 → 分析成稿。',
             '具体动作必须写清楚：take photos / interview residents / document conditions，别只写 do a survey。',
             '第三段用 Would the plan I have outlined work for you? 征询，比 What\'s your opinion 更自然。',
         ]},
        {'no': 4, 'title': '举一反三（同类信型辐射）',
         'rows': [
             {'year': '2014 英二', 'type': '介绍 + 求助', 'level': '★★★★★'},
             {'year': '2017 英二', 'type': '介绍 + 说明', 'level': '★★★★'},
             {'year': '2020 英二', 'type': '介绍 + 建议', 'level': '★★★'},
         ],
         'note': '同一套骨架：Having given some thought to our → Here is the relevant information → Before / Equally importantly / Finally → Would the plan...work for you?'},
        {'no': 5, 'title': '补充升级功能句 · 制定计划 + 征求意见',
         'note': '讲义这里分两组给句。左侧原句仅作对照，右侧是模板骨架替换版。具体行动自己按题目选（take photographs / interview locals 等）。',
         'rows': [
             row5('The proposed plan consists of the following three phases: initial preparation, on-site investigation, and data analysis.',
                  '该计划包含三个阶段：初期准备、实地调研和数据分析。（制定计划）', '第二段',
                  '[[Before]] the survey, [[it is worth]] making a plan with three phases: preparation, on-site investigation and data analysis.',
                  '调查前，值得制定一个分三阶段的计划：准备、实地调研和数据分析。', '第二段 · Before...it is worth 骨架'),
             row5('Our first step would be to conduct desk research to gather relevant background information.',
                  '我们的第一步是进行案头研究，收集相关背景信息。（制定计划）', '第二段',
                  '[[To]] gather relevant background information, [[you can]] start with desk research.',
                  '为收集相关背景信息，可以先做案头研究。', '第二段 · To...you can 骨架'),
             row5('The final phase will involve compiling all the data and drafting a report with actionable recommendations.',
                  '最后阶段包括整合所有数据并起草一份含可行建议的报告。（制定计划）', '第二段',
                  '[[Finally, try to]] compile all the data and draft a report with actionable recommendations.',
                  '最后，尽量整合所有数据并起草一份含可行建议的报告。', '第二段 · Finally, try to 骨架'),
             row5('What are your thoughts on this proposed approach? I am keen to hear your perspective.',
                  '你对这个提议方案有何看法？我非常渴望聆听你的见解。（征求意见）', '第三段',
                  '[[Could you tell me more about]] this proposed approach? I would like to hear your perspective.',
                  '你能多说说这个提议方案吗？我想听听你的见解。', '第三段 · 征询骨架'),
             row5('Please do not hesitate to point out any potential issues or omissions you might foresee.',
                  '如果你预见到任何潜在问题或疏漏，请务必指出。（征求意见）', '第三段',
                  '[[I would appreciate it very much if you could]] point out any potential issues or omissions.',
                  '如果你能指出任何潜在问题或疏漏，我将不胜感激。', '第三段 · 征询骨架'),
             row5('I am looking forward to a productive collaboration and hope to finalize the plan with your valuable input.',
                  '我期待一次富有成效的合作，并希望能借助你的宝贵意见最终确定计划。（征求意见）', '第三段',
                  '[[I look forward to]] a productive collaboration and hope to finalize the plan with your input.',
                  '我期待一次富有成效的合作，并希望借助你的意见敲定计划。', '第三段 · I look forward to 骨架'),
         ]},
    ],
})

# ── 补 5 年：2020/2021/2022/2023/2025（取自本站真题数据与模板库） ──
from small_drill_new5 import make_papers
PAPERS.extend(make_papers())
PAPERS.sort(key=lambda x: x['year'])

# ── 校验 ──────────────────────────────────────────────────
for p in PAPERS:
    assert len(p['steps']) == 5, p['year']
    assert [s['no'] for s in p['steps']] == [1, 2, 3, 4, 5], p['year']
    for s in p['steps']:
        if s['no'] == 2:
            check = ' '.join(r['tpl'] for r in s['rows'])
        elif s['no'] == 3:
            check = ' '.join(x['en'] for para in s['paras'] for x in para['sents'])
        elif s['no'] == 5:
            check = ' '.join(r['tpl'] for r in s['rows'])
        else:
            continue
        assert 'I am writing' not in check, (p['year'], s['no'], check[:80])
    s3 = p['steps'][2]
    txt = ' '.join(re.sub(r'\[\[|\]\]', '', x['en']) for para in s3['paras'] for x in para['sents'])
    wc = len(re.findall(r"[A-Za-z]+(?:[-'][A-Za-z]+)*", txt))
    assert 85 <= wc <= 145, (p['year'], wc)
    p['wordCount'] = wc

OUT_DATA = {'meta': META, 'papers': PAPERS}
with io.open(OUT, 'w', encoding='utf-8', newline='') as f:
    json.dump(OUT_DATA, f, ensure_ascii=False, indent=1)
print('written', OUT)
for p in PAPERS:
    print(p['year'], p['type'], p['level'], p['wordCount'], 'words',
          'step2', len(p['steps'][1]['rows']), 'step5', len(p['steps'][4]['rows']))
