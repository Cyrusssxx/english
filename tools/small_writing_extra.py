# -*- coding: utf-8 -*-
"""小作文：md 之外的补充内容与分层规则（供 tools/build_small_writing.py 读取）

包含：
  1) EXTRA_BANKS —— md 缺的 4 个第二段类型（感谢 / 投诉 / 询问 / 观点分享），每类 2 组 × 3 句
  2) EXTRA_TYPES —— 这 4 类在「按信件类型」视图里的顺序
  3) GUIDE_MAP   —— 17 年真题（2010–2026 英语二 A 节）→ 类型 + 该挑哪些句
  4) DECISIONS   —— 选句决策（题干关键词 → 类型 → 挑哪几句）
  5) EXTRA_TOKENS_CN —— 新句子里用到的占位符中文说明
  6) 分层规则：MUST_SLOTS（必背槽位）/ FREQ3_SLOTS / TAG_RULES
"""

# ---------------- 1) 补的 4 类第二段展开句 ----------------
# 写法对齐 md 的句式（与真题 directions 对得上），带适用年份
EXTRA_BANKS = {
    'p2_thanks_s2': {
        'part': 2, 'type': '感谢', 'slot': 2,
        'label': '第二段 · 感谢类 第二句（具体谢什么）',
        'items': [
            ['I would like to express my heartfelt thanks for the warm reception you gave me during my stay.',
             '我想对你在我逗留期间给予的热情接待表示由衷的感谢。', '2010'],
            ['Without your generous help, I could never have made such progress in {{topic}}.',
             '没有你慷慨的帮助，我不可能在{{topic}}上取得这样的进步。', '2016'],
            ['Your timely support meant a great deal to me, and I truly appreciate it.',
             '你的及时支持对我意义重大，我由衷感激。', ''],
        ],
    },
    'p2_thanks_s3': {
        'part': 2, 'type': '感谢', 'slot': 3,
        'label': '第二段 · 感谢类 第三句（说影响 / 感受）',
        'items': [
            ['What impressed me most was your patience and kindness, which made me feel at home.',
             '最让我感动的是你的耐心与友善，让我感到宾至如归。', '2010'],
            ['Thanks to your encouragement, I have gained far more confidence than before.',
             '因为你的鼓励，我比以前自信多了。', '2016'],
            ['The experience you offered me has become one of my most treasured memories.',
             '你给我的这段经历已成为我最珍贵的回忆之一。', ''],
        ],
    },
    'p2_complaint_s2': {
        'part': 2, 'type': '投诉', 'slot': 2,
        'label': '第二段 · 投诉类 第二句（出了什么问题）',
        'items': [
            ['To my disappointment, the {{product}} I bought from your online store last week has failed to work properly.',
             '令我失望的是，上周在贵网店购买的{{product}}无法正常使用。', '2012'],
            ['Specifically, {{problem}} appeared only three days after it arrived.',
             '具体来说，到货才三天就出现了{{problem}}。', '2012'],
            ['What troubles me most is that the problem has seriously affected my daily study.',
             '最让我困扰的是，这个问题已经严重影响了我的日常学习。', ''],
        ],
    },
    'p2_complaint_s3': {
        'part': 2, 'type': '投诉', 'slot': 3,
        'label': '第二段 · 投诉类 第三句（要求怎么解决）',
        'items': [
            ['I would appreciate it if you could arrange a repair or a full refund as soon as possible.',
             '如果你能尽快安排维修或全额退款，我将不胜感激。', '2012'],
            ['I therefore request a replacement or a refund within the coming week.',
             '因此，我请求在下周内为我更换或退款。', ''],
            ['I have kept the receipt and am ready to provide any further information you may need.',
             '我已保留收据，并愿意提供你可能需要的任何进一步信息。', ''],
        ],
    },
    'p2_inquire_s2': {
        'part': 2, 'type': '询问', 'slot': 2,
        'label': '第二段 · 询问类 第二句（想问什么）',
        'items': [
            ['In particular, I would like to know how I can better adapt to the local way of life.',
             '具体而言，我想知道我怎样才能更好地适应当地的生活方式。', '2014'],
            ['More specifically, I am not sure whether my plan is practical, so I would value your opinion.',
             '更具体地说，我不确定我的计划是否可行，所以很想听听你的意见。', '2024'],
            ['Could you please tell me what I should pay special attention to before I set off?',
             '能否告诉我出发前需要特别注意什么？', ''],
        ],
    },
    'p2_inquire_s3': {
        'part': 2, 'type': '询问', 'slot': 3,
        'label': '第二段 · 询问类 第三句（说明为什么问你）',
        'items': [
            ['Since you are familiar with the situation there, your advice would be of great value to me.',
             '由于你对那边的情况很熟悉，你的建议对我会非常有价值。', '2014'],
            ['As you have lived there for years, your suggestions will help me avoid many unnecessary troubles.',
             '你在那里生活多年，你的建议能帮我省去许多不必要的麻烦。', ''],
            ['Any advice from you, however small, will be highly appreciated.',
             '你的任何建议，无论多小，我都十分感激。', ''],
        ],
    },
    'p2_opinion_s2': {
        'part': 2, 'type': '观点', 'slot': 2,
        'label': '第二段 · 观点类 第二句（我的看法）',
        'items': [
            ['To be honest, I am deeply impressed by what you shared, especially {{detail}}.',
             '说实话，你分享的内容让我印象很深，尤其是{{detail}}。', '2026'],
            ['In my view, it is far more than a simple record; it shows how travel broadens a person\u2019s mind.',
             '在我看来，它远不只是一段简单的记录，而是展现了旅行如何开阔一个人的心胸。', '2026'],
            ['If I may say so, it reflects your careful observation and genuine love for life.',
             '依我看，它体现了你细致的观察和对生活真诚的热爱。', ''],
        ],
    },
    'p2_opinion_s3': {
        'part': 2, 'type': '观点', 'slot': 3,
        'label': '第二段 · 观点类 第三句（为什么这样看）',
        'items': [
            ['What strikes me most is {{detail}}, which makes it stand out from ordinary travel records.',
             '最打动我的是{{detail}}，这让它从普通的旅行记录中脱颖而出。', '2026'],
            ['The reason is that such records help us rediscover the beauty of ordinary moments.',
             '原因在于，这类记录帮我们重新发现平凡时刻里的美好。', ''],
            ['Besides, sharing these moments brings people closer and invites more communication.',
             '此外，分享这些时刻让人与人更亲近，也带来了更多交流。', ''],
        ],
    },
}

EXTRA_TYPES = [
    {'id': 'thanks', 'name': '感谢信', 'banks': ['p1s1', 'p2s1', 'p2_thanks_s2', 'p2_thanks_s3', 'p3']},
    {'id': 'complaint', 'name': '投诉信', 'banks': ['p1s1', 'p2s1', 'p2_complaint_s2', 'p2_complaint_s3', 'p3']},
    {'id': 'inquire', 'name': '询问 · 征求意见', 'banks': ['p1s1', 'p2s1', 'p2_inquire_s2', 'p2_inquire_s3', 'p3']},
    {'id': 'opinion', 'name': '观点分享（回复邮件）', 'banks': ['p1s1', 'p2s1', 'p2_opinion_s2', 'p2_opinion_s3', 'p3']},
]

# 类型视图的展示顺序：6 类来自 md + 4 类补充
# 保留清单（人工挑，2026-09-15）：bankId → 保留的「md 原始顺序」序号
# 原则：同组内只留「角度不同」的句子；同一个模板换开头词的（First and foremost / At this stage /
#       In particular / A sensible step…）只留最万能的那一句。带真题示例的优先保留。
PRUNE = {
    # —— 第一段 ——
    'p1s1': {0, 1, 10},                       # 通用问候 / 回信 / 通知致谢（10 句同义问候 + 3 句会议纪要删掉）
    'p1s2': {0, 1, 2, 3, 5, 6, 9, 10, 15, 20, 21},   # 万能·感谢·邀请·祝贺·观点·通知·讨论·建议·道歉·介绍·投诉
    # —— 第二段通用首句 ——
    'p2s1': {0, 5, 12},                       # 通用引出 / 建议类 / 活动通知类
    # —— 建议类 ——
    'p2_advice_s2': {0, 3},
    'p2_advice_s3': {2},
    'p2_advice_s4': {0},
    # —— 邀请类 ——
    'p2_invite_s2': {0, 5},
    'p2_invite_s3': {2},
    'p2_invite_s4': {0},
    # —— 道歉类 ——
    'p2_apology_s2': {0, 4},
    'p2_apology_s3': {0},
    # —— 祝贺类 ——
    'p2_congrats_s2': {0, 1},
    'p2_congrats_s3': {0},
    'p2_congrats_s4': {0},
    # —— 介绍类 ——
    'p2_intro_s2': {0, 4, 7},                 # 介绍事物 / 介绍内容 / 介绍自己（2014 真题）
    'p2_intro_s3': {0},
    'p2_intro_s4': {0},
    # —— 通知类 ——
    'p2_notice_s2': {0, 1},
    'p2_notice_s3': {0},
    'p2_notice_s4': {0},
    # —— 第三段 ——
    'p3': {0, 2, 5, 11, 14, 18},              # 期待动作 / 通知被动 / 感谢回复 / 总结 / 展望 / 通知后续
    # —— 补充的 4 类（本来就 3 句一组，各留 2 + 1）——
    'p2_thanks_s2': {0, 1},
    'p2_thanks_s3': {0},
    'p2_complaint_s2': {0, 1},
    'p2_complaint_s3': {0},
    'p2_inquire_s2': {0, 1},
    'p2_inquire_s3': {0},
    'p2_opinion_s2': {0, 2},
    'p2_opinion_s3': {1},
}

# 备考优先级（2026-11-11）：建议 / 邀请 / 通知前置，其余保持原相对顺序。
# 注意：第 11 类 minutes（会议纪要）是手工写进 small_writing.json 的，本生成器不含它；
#       重跑生成器会静默丢 minutes，因此改顺序必须同时定点改 JSON 的 types 数组。
# 展示顺序按 2027 讲义押题优先级重排（2026-12-05）：介绍 → 建议 → 通知 → 邀请 → 询问 → 回复 → 低频四类。
# 推荐信不单列类型，挂在 intro 的场景变体 intro:recommend 下。
TYPE_ORDER = ['intro', 'advice', 'notice', 'invite', 'inquire', 'opinion', 'thanks', 'congrats', 'apology', 'complaint']

EXTRA_TOKENS_CN = {
    'product': '有问题的商品 / 服务',
    'problem': '具体问题',
    'detail': '题目相关短语或词',
    'topic': '题目相关词',
}

# ---------------- 3) 17 年真题 → 类型 + 挑句指引 ----------------
GUIDE_MAP = {
    '2010': ('thanks', '感谢信（+ 邀请）', '感谢类 2 句；若要发出邀请，再加「邀请类 第 1 句」'),
    '2011': ('congrats', '祝贺信（+ 建议）', '祝贺类 2 句 + 建议类 第 1 句'),
    '2012': ('complaint', '投诉信', '投诉类 第 1 + 2 句（先讲问题、再提要求）'),
    '2013': ('invite', '邀请 / 告知（义卖）', '来意用「通知类」句；展开用「邀请类 第 1 + 2 句」'),
    '2014': ('inquire', '介绍自己 + 征求意见', '介绍类 第 1 句 + 询问类 第 1 + 2 句'),
    '2015': ('notice', '通知（招募志愿者）', '通知类 第 1 + 2 句'),
    '2016': ('thanks', '感谢 + 建议（回信）', '感谢类 第 1 句 + 建议类 2 句'),
    '2017': ('invite', '接受邀请 + 介绍要点', '邀请类 第 1 句（接受）+ 介绍类 第 1 句'),
    '2018': ('apology', '道歉信', '道歉类 2 句（先认错、再补救）'),
    '2019': ('advice', '建议信（辩题 + 安排）', '建议类 第 1 + 2 句'),
    '2020': ('intro', '介绍古迹 + 旅行建议', '介绍类 第 1 句 + 建议类 第 1 句'),
    '2021': ('invite', '邀请信（线上会议）', '邀请类 2 句（邀请 + 细节）'),
    '2022': ('invite', '介绍 + 邀请（美食节）', '介绍类 第 1 句 + 邀请类 第 1 句'),
    '2023': ('advice', '建议（二选一 + 理由）', '建议类 第 1 句 + 建议类 第 3 句（讲理由）'),
    '2024': ('inquire', '计划 + 征求意见', '询问类 第 1 + 2 句'),
    '2025': ('invite', '介绍短剧 + 邀请参演', '介绍类 第 1 句 + 邀请类 第 1 句'),
    '2026': ('opinion', '观点分享（回复邮件）', '观点类 第 1 + 2 句'),
}

# ---------------- 4) 选句决策 ----------------
DECISIONS = [
    {'q': '题干里的动词是？', 'a': 'apologize → 道歉类；invite / participate → 邀请类；suggest / advice → 建议类；'
                                  'congratulate → 祝贺类；complain → 投诉类；introduce / tell about → 介绍类；'
                                  'notice / volunteers → 通知类；thanks / gratitude → 感谢类；'
                                  'ask for your opinion → 询问类；share your views → 观点类。'},
    {'q': '第二段挑几句？', 'a': '只挑 <b>2 句</b>（约 45~55 词）。先挑 ⭐ 必背那句，再补一句同类型的。'
                                 '真题第二段大多就是「讲做法 + 讲理由/影响」两句。'},
    {'q': '称呼怎么写？', 'a': '不知道收信人：<b>Dear Sir or Madam,</b>；知道姓名：<b>Dear Jack,</b> / <b>Dear Prof. Smith,</b>。'
                               '顶格写，后面用逗号。'},
    {'q': '落款怎么写？', 'a': '正式：<b>Yours sincerely,</b>；朋友：<b>Best wishes,</b>；通知不用落款人名。'
                               '下一行写题目给的名字（Li Ming），不要写自己的真名。'},
    {'q': '考到没准备过的题材怎么办？', 'a': '来意句用 <b>This letter concerns {{topic}}, and I would appreciate your thoughts on it.</b>（万能），'
                                            '第二段一律用「建议类」或「介绍类」的 ⭐ 必背句顶——这两类最能兜底。'},
    {'q': '考到「招募志愿者」怎么写？',
     'a': '本质还是<b>通知</b>：来意句用通知类（…has decided to issue the following notice），'
          '第二段写「培训/地点 + 工作内容 + 纪律要求」，<b>报名动作放第三段</b>'
          '（You are kindly requested to submit your application form … by June 20）。'
          '落款写组织名，不写人名。到「整封背诵 → 通知 → 招募志愿者」看填好的整封。'},
    {'q': '考到「推荐信」怎么写？',
     'a': '本质是<b>介绍</b>：来意句用介绍类（introduce … as an excellent option），'
          '第二段三条理由（是什么 → 有什么用 → 适合谁），收尾一句「希望你去试试」。'
          '推荐<b>人</b>就把 {{topic}} 换成人名，理由换成品质。'
          '到「整封背诵 → 介绍信 → 推荐信」看填好的整封。'},
]

# ---------------- 6) 分层规则 ----------------
# 每个槽位的第 1 句 = 该槽位最通用的一句 → 必背（10 类 × 2 槽 + 4 个通用槽 = 24 句）
MUST_SLOTS = ['p1s1', 'p1s2', 'p2s1', 'p3']
# 整组都算「通用」的槽位（freq = 3）
FREQ3_SLOTS = ['p2s1']

# ---------------- 7) 评分老师视角（英二 A 节，10 分） ----------------
TEACHER = [
    ('格式分是白送的，也是最容易丢的',
     '称呼<b>顶格</b>写、以<b>逗号</b>结尾（Dear Sir or Madam,）；落款要 <b>Yours sincerely,</b> 或 <b>Best wishes,</b> 换个行写题目给的名字（Li Ming，<b>别写自己真名</b>）；'
     '通知类不写人名落款。段落数按题目要求（多数是 3 段）。这 4 件做对，格式与语域分稳拿；漏称呼或漏落款会直接掉一档。'),
    ('第二段最多写 2 句长句',
     '本库句子平均 15~16 词，第二段塞 3 句就冲到 110+ 词。<b>第二段固定 2 句</b>：一句讲做法、一句讲理由或要求；'
     '想再补信息，只补一个具体名词（活动名 / 地点 / 时间）塞进已有的句子里，别再加句子。'),
    ('万能句只保底，不拿高分',
     'I would appreciate it very much if…、Only in this way can you… 这类句子阅卷人一眼就认得：它们保证<b>语言分不掉</b>，'
     '但内容分要靠<b>题目里的具体信息</b>撑起来（真题里就是「电子词典」「古镇老宅」「校园美食节」这些词）。'
     '模板给你骨架，<b>血肉必须来自题干</b>。'),
    ('同一功能的句子，背一句就够',
     '这就是这次把 221 句删到 59 句的理由：原来 16 句问候其实等于 1 句，背 10 句是纯浪费，还容易在考场上纠结。'
     '现在每个槽位只留「角度不同」的 1~2 句，必背 24 句就把所有场景覆盖完了。'),
    ('考场 6 句成文（约 100 词）',
     '问候 1 句 + 来意 1 句 + 通用引出 1 句 + 类型展开 2 句 + 收尾 1 句 = <b>6 句 / 95~105 词</b>，正好落在要求区间'
     '（英语二 A 节约 100 词）。低于 90 词会因字数不足扣分，超过 130 词在 15 分钟内很难保证质量。'),
    ('分数预期：认真填槽 6~8 分（满分 10）',
     '格式齐全 + 语言基本准确 + 内容贴题 = 二档到三档；<b>拿 9~10 分必须内容扣住题干的具体信息</b>'
     '（这是任何模板都给不了的）。所以：模板背到能默写之后就不要再背了，去套真题、改错，把「具体名词」练出来。'),
]

TAG_RULES = [
    # (槽位前缀, 关键词正则, 标签)
    ('p1s1', r'notice|gratitude|appreciate all students|extend our thanks', '通知致谢'),
    ('p1s1', r'seminar|meeting minutes|graduation project|academic exchange', '会议纪要'),
    ('p1s2', r'gratitude|thanks for your help|heartfelt thanks', '感谢'),
    ('p1s2', r'invite', '邀请'),
    ('p1s2', r'congratulat', '祝贺'),
    ('p1s2', r'complaint', '投诉'),
    ('p1s2', r'apology|ask for your understanding', '道歉'),
    ('p1s2', r'suggestions|call your attention', '建议'),
    ('p1s2', r'notice|announced|carry out the following', '通知'),
    ('p1s2', r'seek your advice|in detail|discuss', '询问'),
    ('p1s2', r'recommend|introduce', '推荐 / 介绍'),
    ('p1s2', r'share my views', '观点'),
    ('p2s1', r'reasons|causes|justify', '归因'),
    ('p2s1', r'suggestions|measures|actions|recommended|help', '建议'),
    ('p2s1', r'arrangement|schedule|activity|event|notice|planned', '活动安排'),
    ('p2s1', r'details|points|steps|practical', '细节'),
    ('p3', r'summary|conclude|Taken together|efforts|arrangements', '总结 / 号召'),
    ('p3', r'firmly believe|joint efforts|hope that|It is my sincere hope', '展望'),
]

SLOT_TAGS = {
    's2': '具体展开',
    's3': '理由 / 深化',
    's4': '意义 / 号召',
}

# —— 按大作文规格优化（2026-09-16）：去烂大街 / 同义升级 / 高级衔接词 / 拼装框架 ——
# 句首烂大街衔接词 → 高级版（逐词替换进句子；注意替换后 ALTS 的 key 要对应新文本）
SWAP = [
    ('First and foremost, ', 'To start with, '),
    ('To begin with, ', 'To start with, '),
    ('In addition, ', 'More importantly, '),
    ('Furthermore, ', 'Beyond that, '),
]
# 同一替换的中文联动（英文前缀 → 中文旧词 → 中文新词）
LINKER_SWAP = [
    # 2026-12-02：第一点升级为 One point worth noting is that + 完整从句（用户给的句子）。
    # 长前缀在前，避免 First, 抢先命中 First and foremost,。
    ('First and foremost, ', 'One point worth noting is that ', '首先，', '值得注意的一点是，'),
    ('To begin with, ', 'One point worth noting is that ', '首先，', '值得注意的一点是，'),
    ('To start with, ', 'One point worth noting is that ', '首先，', '值得注意的一点是，'),
    ('First, ', 'One point worth noting is that ', '首先，', '值得注意的一点是，'),
    ('In addition, ', 'Equally importantly, ', '此外，', '同样重要的是，'),
    ('More importantly, ', 'Equally importantly, ', '更重要的是，', '同样重要的是，'),
    ('Furthermore, ', 'Beyond that, ', '此外，', '除此之外，'),
]
# 整信段落译文的联动（按类型区分「此外」来源）
# 2026-12-02：与 LINKER_SWAP 的高级衔接词对齐。
# 注意「此外」按类型分流：advice/invite 的英文是 In addition/More importantly→Equally importantly，
# 中文对应「同样重要的是」；thanks/inquire/notice 的英文是 Furthermore→Beyond that，中文对应「除此之外」。
# 「首先」统一升级为高级词的中文直译；「最后」沿用 Finally / 最后，与骨架、押题范文口径一致。
_FIRST_PAIR = ('首先，', '值得注意的一点是，')
LINKER_CN_PARAS = {
    'advice':   [_FIRST_PAIR, ('此外，', '同样重要的是，')],
    'invite':   [_FIRST_PAIR, ('此外，', '同样重要的是，')],
    'thanks':   [_FIRST_PAIR, ('此外，', '除此之外，')],
    'congrats': [_FIRST_PAIR],
    'notice':   [_FIRST_PAIR, ('此外，', '除此之外，')],
    'inquire':  [_FIRST_PAIR, ('此外，', '除此之外，')],
    'opinion':  [_FIRST_PAIR],
}
# 同义升级（key = 句子替换后的原文，value = 替换串，背一句会三句）
ALTS = {
    'I hope this message finds you well.': 'I hope this email reaches you well / I hope everything is going well with you.',
    'This letter concerns {{topic}}, and I would appreciate your thoughts on it.': 'This letter is intended to discuss {{topic}} / I would like to discuss {{topic}}.',
    'To be more specific, the main points can be arranged as follows.': 'The main points are as follows / To spell it out, the key points are these.',
    'I would appreciate it very much if you could {{expect}} by {{deadline}}.': 'I would be grateful if you could {{expect}} by {{deadline}} / Your early reply would be highly appreciated.',
    'I would like to express my heartfelt thanks for the warm reception you gave me during my stay.': 'I sincerely appreciate your warm hospitality during my stay.',
    'What impressed me most was your patience and kindness, which made me feel at home.': 'Your patience and kindness left a deep impression on me, making me feel at home.',
    'To my disappointment, the {{product}} I bought from your online store last week has failed to work properly.': 'Much to my regret, the {{product}} I purchased online last week does not work properly.',
    'In particular, I would like to invite you to {{join}} {{topic}}, which will offer you {{gain}}.': 'It is a great pleasure to invite you to {{join}} {{topic}}, which will offer you {{gain}}.',
    'In particular, I would like to know how I can better adapt to the local way of life.': 'I would be grateful to know how I can settle into the local way of life.',
    'I am so delighted to receive your letter.': 'I am genuinely glad to hear from you / It is a real pleasure to hear from you.',
}
# 高级衔接词（信件专用；banned = 烂大街，better = 高级替换）
LINKERS = [
    {'banned': 'First / To start with / To begin with（太简单）', 'better': '第一点用 One point worth noting is that，第二点用 Equally importantly, / Beyond that,，收尾靠句子自带的 By doing so（正面）/ Otherwise（反面）收果；材料原句因果链 so that / This way 也通用（功能句卡 5 套骨架可切）'},
    {'banned': '换皮组只有一套，和别人撞句', 'better': '换皮组：First and foremost → Beyond that → One last point concerns ...（同难度，换着用）'},
    {'banned': 'I hope you can ...（请求太软）', 'better': 'I would appreciate it if you could ...（p3 必背句）'},
    {'banned': '一封短信堆 3 个以上连接词（显得刻意）', 'better': '要点 2~3 个，每组最多用三个衔接词；简单正确 > 华丽套话'},
    {'banned': 'To spell it out / To put it another way（生硬套话）', 'better': 'To be specific, ...（必背句在用，自然）'},
    {'banned': '把大作文 Primary among these is / A further driver is 套进小作文', 'better': '那是议论文因果机制句；应用文写要点罗列，两套功能不通用'},
]
# 信件拼装框架（5 步，所有信都这么拼）
FRAMEWORK = [
    {'en': 'I hope this message finds you well.', 'trans': '希望你一切安好。',
     'cn': '① 问候句：所有信通用；给老师/长辈换 Dear Professor / Dear Sir or Madam。'},
    {'en': 'I would like to ... / This letter concerns ...（单一型：invite you to / lodge a complaint about ...；结合型：introduce {{topic}} and invite you to {{join}} it）', 'trans': '我写信是为了……',
     'cn': '② 来意句：一句话点明写信目的。单一型换动词即可（p1s2 现成）；结合型把题干 (1)(2) 两个功能动词并列写进同一句，如介绍+邀请用 introduce ... and invite you to ...，别写成两句。'},
    {'en': '要点①（该类型 s2 必背句；第一点用 One point worth noting is that，或 so that 自带因果）', 'trans': '值得注意的一点是，……',
     'cn': '③ 主体第一点：从第二段对应类型挑第 2 句。第一点用 One point worth noting is that，第二点用 Equally importantly, / Beyond that,；收尾靠句子自带的 By doing so（正面）/ Otherwise（反面）收果；因果链靠 so that / This way 自带逻辑，别再写 First / To start with。'},
    {'en': '要点②（单一型：本类型 s3；结合型：第二个功能的 s2；用 Equally importantly, / By doing so 接）', 'trans': '同样重要的是，……',
     'cn': '④ 主体第二点：单一型用本类型 s3；结合型用第二个功能的 s2（如介绍+邀请＝intro_s2＋invite_s2），两个功能各占一句、缺一扣分。第二段 2~4 句就够，衔接词跟着骨架走，别自己换。'},
    {'en': 'I would appreciate it if you could ... / Looking forward to your early reply.', 'trans': '如蒙……将不胜感激 / 期待您的早日回复。',
     'cn': '⑤ 收尾（p3 必背）：行动请求或期待回复；落款 Yours sincerely, Li Ming。'},
]

# 结合型双动词来意句（2026-11-20）：最高频「介绍+邀请」等在题干 (1)(2) 给两个功能时直接套。
# 手工补丁：p1s2 items 末尾第 12 句（idx 11），tier=ammo、不设必背，不动老键位。
# 句子真源在外部 md（D:/cjx/下载/download/考研英语小作文功能句全集…），重跑 build_small_writing.py
# 不会带出这句——重建后需按本常量手工补回 pwa/data/small_writing.json 的 p1s2.items 末尾。
COMBINED_P1S2_PATCH = {
    'en': 'I would like to introduce {{topic}} and invite you to {{join}} it.',
    'cn': '我写信是想向你介绍{{topic}}，并邀请你来{{join}}。',
    'ex': [{'en': 'I am writing the email to introduce it to you and invite you to take part in it.',
            'cn': '我写这封邮件是想向你介绍它，并邀请你来参加。', 'src': '2025 英语二'}],
    'tier': 'ammo', 'must': False, 'freq': 3, 'tag': '来意·结合型',
}

# ---------------- 整信背诵：10 类各一封精选润色范文（≥100 词正文） ----------------
# 结构：{'rows': [[src, en, cn], ...], 'cn_paras': [P1段译, P2段译, P3段译]}
#   src  = 来源 bank#idx（en 与来源一致时前端共享高亮键）；
#   cn_paras = 分三段的整体译文（点段末按钮展开，替代逐句翻译）。
# 选句思路：正文 ≥100 词；通知无问候句；感谢/祝贺/介绍/观点不带 p2s1 引出（自带衔接开头）；
# 第三段可双收尾（appreciate + thank you/look forward）；衔接节奏经 LINKER_SWAP 统一为
# 衔接节奏：One point worth noting is that -> Equally importantly, / Beyond that, -> 句子自带 By doing so / Otherwise 收果。
LETTERS = {
    'advice': {
        'rows': [
            ['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],
            ['p1s2#9', 'I would like to offer several suggestions on {{topic}}, which I hope may be of use to you.', '我想就{{topic}}提几点建议，希望能对你有用。'],
            ['p2s1#1', 'To put these ideas into concrete terms, the proposed measures are outlined below.', '为将这些想法落到实处，具体举措列述如下。'],
            ['p2_advice_s2#0', 'To start with, {{ving}} {{topic}} into practice could help you grasp {{detail}} better.', '首先，把{{ving}}{{topic}}付诸实践能帮你更好地理解{{detail}}。'],
            ['p2_advice_s3#0', 'Equally importantly, it is advisable to {{task}} regularly, so that you can make steady progress.', '同样重要的是，建议定期{{task}}，这样你就能稳步进步。'],
            ['p2_advice_s4#0', 'Finally, establishing a regular habit of {{task}} will undoubtedly yield substantial benefits in the long run.', '最后，养成{{task}}的良好习惯，从长远来看必将带来实实在在的助益。'],
            ['p3#0', 'I would appreciate it very much if you could take these points into consideration by {{deadline}}.', '如果你能在{{deadline}}之前考虑这些建议，我将不胜感激。'],
            ['p3#2', 'Thank you for your time and attention, and I look forward to your positive response.', '感谢你的关注与时间，期待你的回复。'],
        ],
        'cn_paras': [
            '希望收到此信时你一切安好。我想就{{topic}}提几点建议，希望能对你有用。',
            '为将这些想法落到实处，具体举措列述如下。首先，把{{ving}}{{topic}}付诸实践能帮你更好地理解{{detail}}。同样重要的是，建议定期{{task}}，这样你就能稳步进步。最后，养成{{task}}的良好习惯，从长远来看必将带来实实在在的助益。',
            '如果你能在{{deadline}}之前考虑这些建议，我将不胜感激。感谢你的关注与时间，期待你的回复。',
        ],
    },
    'invite': {
        'rows': [
            ['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],
            ['p1s2#6', 'It gives me great pleasure to invite you to {{topic}}.', '很高兴邀请你参加{{topic}}。'],
            ['p2s1#2', 'As for the planned event, the main arrangements are as follows.', '至于本次活动，具体安排如下。'],
            ['p2_invite_s2#0', 'In particular, I would be delighted to invite you to {{join}} {{topic}}, which will provide you with {{gain}}.', '具体而言，我非常高兴邀请你{{join}}{{topic}}，这将为你带来{{gain}}。'],
            ['p2_invite_s3#0', 'In addition, by {{task}} during {{topic}}, you will be able to {{gain}}, which will prove immensely beneficial to you.', '此外，在{{topic}}期间{{task}}，你将能够{{gain}}，这会对你大有裨益。'],
            ['p2_invite_s4#0', 'Finally, your distinguished presence will enrich {{topic}} and enable you to {{benefit}} to the fullest.', '最后，你的莅临将使{{topic}}增色不少，也能让你充分享受{{benefit}}。'],
            ['p3#4', 'I sincerely hope that your schedule allows you to attend this meaningful gathering.', '我由衷期待你的日程安排允许你出席这场有意义的聚会。'],
            ['p3#0', 'I would appreciate it very much if you could confirm your attendance by {{deadline}}.', '如果你能在{{deadline}}之前确认能否出席，我将不胜感激。'],
        ],
        'cn_paras': [
            '希望收到此信时你一切安好。很高兴邀请你参加{{topic}}。',
            '至于本次活动，具体安排如下。具体而言，我非常高兴邀请你{{join}}{{topic}}，这将为你带来{{gain}}。此外，在{{topic}}期间{{task}}，你将能够{{gain}}，这会对你大有裨益。最后，你的莅临将使{{topic}}增色不少，也能让你充分享受{{benefit}}。',
            '我由衷期待你的日程安排允许你出席这场有意义的聚会。如果你能在{{deadline}}之前确认能否出席，我将不胜感激。',
        ],
    },
    'thanks': {
        'rows': [
            ['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],
            ['p1s2#5', 'Please allow me to express my profound gratitude for the generous assistance you have extended to me.', '请允许我对你给予我的无私帮助表达由衷的谢意。'],
            ['p2s1#0', 'To be more specific, several aspects of your kindness warrant my particular appreciation.', '具体而言，你的多方面善意格外值得我由衷感激。'],
            ['p2_thanks_s2#0', 'First and foremost, I was deeply moved by the warm and gracious reception you accorded me during my stay.', '首先，在我逗留期间你所给予的热情款待让我深受触动。'],
            ['p2_thanks_s3#0', 'Furthermore, your unfailing patience and thoughtful guidance genuinely made me feel at home.', '此外，你始终如一的耐心与悉心指引，真正让我感到如在家般温暖。'],
            ['p2_thanks_s2#1', 'Without your timely support, I could never have overcome the formidable obstacles in {{topic}}.', '若没有你的及时支持，我绝不可能克服{{topic}}中的重重障碍。'],
            ['', 'Once again, please accept my heartfelt appreciation, and I earnestly hope we can maintain close contact.', '再次向你致以诚挚的谢意，并衷心希望我们能保持密切联系。'],
            ['p3#2', 'Thank you for your time and continued goodwill, and I wish you all the very best.', '感谢你的宝贵时间与长久善意，祝你一切顺遂。'],
        ],
        'cn_paras': [
            '希望收到此信时你一切安好。请允许我对你给予我的无私帮助表达由衷的谢意。',
            '具体而言，你的多方面善意格外值得我由衷感激。首先，在我逗留期间你所给予的热情款待让我深受触动。此外，你始终如一的耐心与悉心指引，真正让我感到如在家般温暖。若没有你的及时支持，我绝不可能克服{{topic}}中的重重障碍。',
            '再次向你致以诚挚的谢意，并衷心希望我们能保持密切联系。感谢你的宝贵时间与长久善意，祝你一切顺遂。',
        ],
    },
    'congrats': {
        'rows': [
            ['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],
            ['p1s2#7', 'Please allow me to extend my warmest congratulations on your remarkable success.', '请允许我对你取得的骄人成绩致以最热烈的祝贺。'],
            ['p2_congrats_s2#0', 'To be more specific, your outstanding achievement in {{topic}} bears clear testimony to your exceptional {{quality}}.', '更具体地说，你在{{topic}}方面的优异成就充分见证了你过人的{{quality}}。'],
            ['p2_congrats_s2#1', 'Your milestone in {{achievement}} is not only thoroughly deserved but also profoundly inspiring to all of us.', '你在{{achievement}}上取得的里程碑不仅实至名归，也极大地鼓舞了我们所有人。'],
            ['p2_congrats_s3#0', 'To a large extent, this well-earned triumph stems from the sustained dedication and perseverance you have exhibited in {{topic}}.', '在很大程度上，这一当之无愧的胜利源自你在{{topic}}中展现出的持续专注与毅力。'],
            ['p2_congrats_s4#0', 'Finally, this breakthrough will surely propel you toward further excellence in your subsequent endeavors.', '最后，这一重大突破必将推动你在后续的进取之路上迈向更高峰。'],
            ['p3#4', 'I sincerely hope that you will celebrate this accomplishment to the fullest while seizing new opportunities.', '我衷心希望你能尽情庆祝这一成果，同时把握新的机遇。'],
            ['p3#2', 'May you continue to achieve even greater distinctions in all your future pursuits.', '愿你在未来的各项追求中继续斩获更辉煌的成就。'],
        ],
        'cn_paras': [
            '希望收到此信时你一切安好。请允许我对你取得的骄人成绩致以最热烈的祝贺。',
            '更具体地说，你在{{topic}}方面的优异成就充分见证了你过人的{{quality}}。你在{{achievement}}上取得的里程碑不仅实至名归，也极大地鼓舞了我们所有人。在很大程度上，这一当之无愧的胜利源自你在{{topic}}中展现出的持续专注与毅力。最后，这一重大突破必将推动你在后续的进取之路上迈向更高峰。',
            '我衷心希望你能尽情庆祝这一成果，同时把握新的机遇。愿你在未来的各项追求中继续斩获更辉煌的成就。',
        ],
    },
    'apology': {
        'rows': [
            ['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],
            ['p1s2#3', 'Please accept my sincere apology for any inconvenience and trouble that {{topic}} has brought you.', '请接受我为{{topic}}给你带来的不便和麻烦所作的诚挚道歉。'],
            ['p2s1#0', 'To provide you with a candid account, the circumstances are detailed as follows.', '为向你如实说明情况，具体缘由详陈如下。'],
            ['p2_apology_s2#0', 'I must admit that the unforeseen complications regarding {{topic}} were primarily due to an oversight on my part.', '我必须坦承，关于{{topic}}出现的意外疏漏主要源自我的疏忽大意。'],
            ['p2_apology_s2#1', 'Consequently, you were subjected to {{impact}}, an outcome that was entirely contrary to my intentions.', '结果导致你蒙受了{{impact}}，这完全有违我的本意。'],
            ['p2_apology_s3#0', 'Although {{cause}} partly contributed to the delay, the primary accountability undoubtedly rests with me.', '尽管{{cause}}在一定程度上导致了延误，但主要责任毫无疑问在我。'],
            ['', 'I will take immediate and rigorous steps to ensure that such an error never recurs in the future.', '我将立即采取严密举措，确保今后绝不再发生类似差错。'],
            ['p3#2', 'I earnestly request your kind understanding, and I remain at your disposal for any necessary remedy.', '我由衷祈求你的谅解，并随时准备配合进行任何必要的补救。'],
        ],
        'cn_paras': [
            '希望收到此信时你一切安好。请接受我为{{topic}}给你带来的不便和麻烦所作的诚挚道歉。',
            '为向你如实说明情况，具体缘由详陈如下。我必须坦承，关于{{topic}}出现的意外疏漏主要源自我的疏忽大意。结果导致你蒙受了{{impact}}，这完全有违我的本意。尽管{{cause}}在一定程度上导致了延误，但主要责任毫无疑问在我。',
            '我将立即采取严密举措，确保今后绝不再发生类似差错。我由衷祈求你的谅解，并随时准备配合进行任何必要的补救。',
        ],
    },
    'complaint': {
        'rows': [
            ['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],
            ['p1s2#10', 'It is with great regret that I write to lodge a formal complaint regarding recent defects in {{topic}}.', '非常遗憾，我不得不就近期{{topic}}中存在的缺陷提出正式投诉。'],
            ['p2s1#0', 'To present the matter clearly, the relevant details are outlined below.', '为清楚陈述此事，相关细节列述如下。'],
            ['p2_complaint_s2#0', 'To my profound disappointment, the {{product}} I purchased from your store has failed to function properly.', '令我深感失望的是，我从贵店购买的{{product}}未能正常运转。'],
            ['p2_complaint_s2#1', 'Specifically, a critical flaw concerning {{problem}} manifested itself merely three days after delivery, severely impairing its utility.', '具体而言，交付仅三天后就出现了有关{{problem}}的重大缺陷，严重损害了其实用性。'],
            ['p2_complaint_s3#0', 'In light of these facts, I would appreciate it if you could arrange an immediate replacement or a full refund.', '鉴于上述事实，如能尽快安排换货或全额退款，我将不胜感激。'],
            ['p3#1', 'Your prompt intervention is urgently required so that this issue can be resolved in a fair and professional manner.', '亟需你方迅速介入，以便此问题能够以公正、专业的方式得以妥善解决。'],
            ['p3#2', 'Thank you for your attention to this serious matter, and I look forward to your speedy resolution.', '感谢你对此严肃事宜的重视，期待你方的迅速解决。'],
        ],
        'cn_paras': [
            '希望收到此信时你一切安好。非常遗憾，我不得不就近期{{topic}}中存在的缺陷提出正式投诉。',
            '为清楚陈述此事，相关细节列述如下。令我深感失望的是，我从贵店购买的{{product}}未能正常运转。具体而言，交付仅三天后就出现了有关{{problem}}的重大缺陷，严重损害了其实用性。鉴于上述事实，如能尽快安排换货或全额退款，我将不胜感激。',
            '亟需你方迅速介入，以便此问题能够以公正、专业的方式得以妥善解决。感谢你对此严肃事宜的重视，期待你方的迅速解决。',
        ],
    },
    'intro': {
        'rows': [
            ['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],
            ['p1s2#4', 'In this letter, I would like to introduce {{topic}} to you as an exceptional option worthy of your attention.', '在这封信里，我想把{{topic}}作为一个极具价值的绝佳选项介绍给你。'],
            ['p2_intro_s2#0', 'To be more specific, {{topic}} represents {{subject}}, a concept distinguished by its distinctive {{feature}}.', '具体而言，{{topic}}代表着{{subject}}，这一事物以其独特的{{feature}}而著称。'],
            ['p2_intro_s3#0', 'To begin with, it encompasses {{aspect1}}, thereby empowering {{audience}} to {{gain1}} with high efficiency.', '首先，它涵盖了{{aspect1}}，从而赋能{{audience}}高效地实现{{gain1}}。'],
            ['p2_intro_s2#2', 'From a personal standpoint, my regular routine involves {{habit1}} and {{habit2}}, both of which contribute to {{advantage}}.', '从个人角度而言，我的日常做法包括{{habit1}}与{{habit2}}，这两者都有助于保持{{advantage}}。'],
            ['p2_intro_s4#0', 'Taken together, these compelling features render {{topic}} an ideal candidate for {{audience}} striving to {{need}}.', '综上所述，这些引人注目的特质使{{topic}}成为追求{{need}}的{{audience}}的理想之选。'],
            ['p3#4', 'I sincerely hope that you will explore this opportunity and experience its distinct advantages.', '我由衷希望你能探究这一机会，亲自体验其独特优势。'],
            ['', 'Please do not hesitate to contact me should you require any additional information or guidance.', '若需要任何进一步的信息或指引，请随时与我联系。'],
        ],
        'cn_paras': [
            '希望收到此信时你一切安好。在这封信里，我想把{{topic}}作为一个极具价值的绝佳选项介绍给你。',
            '具体而言，{{topic}}代表着{{subject}}，这一事物以其独特的{{feature}}而著称。首先，它涵盖了{{aspect1}}，从而赋能{{audience}}高效地实现{{gain1}}。从个人角度而言，我的日常做法包括{{habit1}}与{{habit2}}，这两者都有助于保持{{advantage}}。综上所述，这些引人注目的特质使{{topic}}成为追求{{need}}的{{audience}}的理想之选。',
            '我由衷希望你能探究这一机会，亲自体验其独特优势。若需要任何进一步的信息或指引，请随时与我联系。',
        ],
    },
    'notice': {
        'rows': [
            ['p1s2#2', 'In order to further promote {{topic}}, our school has decided to issue the following notice.', '为进一步推动{{topic}}，学校决定发布以下通知。'],
            ['p2s1#2', 'As for the planned event, the main arrangements are as follows.', '现将本次活动的具体安排通知如下。'],
            ['p2_notice_s2#0', 'First, {{time}} has been designated as the official schedule for {{topic}}, and all {{audience}} are expected to be present punctually.', '首先，{{time}}已被指定为{{topic}}的正式时间，届时全体{{audience}}均须准时出席。'],
            ['p2_notice_s3#0', 'Furthermore, the core agenda of {{topic}} will center around {{content1}}, {{content2}} and {{content3}}, all of which align closely with the overarching theme.', '此外，{{topic}}的核心议程将围绕{{content1}}、{{content2}}和{{content3}}展开，均与总体主题高度契合。'],
            ['p2_notice_s4#0', 'Finally, all {{audience}} are requested to strictly abide by {{requirement}}, thereby ensuring that {{topic}} proceeds in an orderly way.', '最后，全体{{audience}}须严格遵守{{requirement}}，从而确保{{topic}}有序进行。'],
            ['p3#1', 'You are kindly requested to {{expect}} so that {{topic}} can be properly arranged.', '请你{{expect}}，以便{{topic}}能够得到妥善安排。'],
            ['p3#5', 'Please review this notice with care and convey the relevant particulars to all individuals concerned.', '请仔细查阅本通知，并将有关详情转告给所有相关人员。'],
        ],
        'cn_paras': [
            '为进一步推动{{topic}}，学校决定发布以下通知。',
            '现将本次活动的具体安排通知如下。首先，{{time}}已被指定为{{topic}}的正式时间，届时全体{{audience}}均须准时出席。此外，{{topic}}的核心议程将围绕{{content1}}、{{content2}}和{{content3}}展开，均与总体主题高度契合。最后，全体参会人员须严格遵守{{requirement}}，从而确保活动有序开展。',
            '请你{{expect}}，以便{{topic}}能够得到妥善安排。请仔细查阅本通知，并将有关详情转告给所有相关人员。',
        ],
    },
    'inquire': {
        'rows': [
            ['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],
            ['p1s2#8', 'I would appreciate the chance to discuss {{topic}} with you in more detail.', '希望能有机会和你更详细地谈谈{{topic}}。'],
            ['p2s1#0', 'To be more specific, I would be genuinely grateful for your valuable insight regarding the following points.', '具体而言，对于以下几点，若能得到您的宝贵指点我将不胜感激。'],
            ['p2_inquire_s2#0', 'First and foremost, I am eager to know how I can adapt to the local customs and lifestyle more smoothly.', '首先，我急切地想了解如何才能更加顺畅地适应当地的风俗与生活方式。'],
            ['p2_inquire_s2#1', 'Furthermore, I am seeking your professional judgment as to whether my preliminary proposal is practically feasible.', '此外，我也想征询您的专业判断，了解我的初步设想是否具备实际可行性。'],
            ['p2_inquire_s3#0', 'Given your rich experience and profound familiarity with this field, your guidance would prove indispensable to me.', '鉴于您在此领域的丰富经验与深刻了解，您的指引对我而言将不可或缺。'],
            ['p3#0', 'I would be immensely thankful if you could favor me with a reply at your earliest convenience, preferably before {{deadline}}.', '若您能在百忙之中尽早赐复（如能在{{deadline}}前更好），我将感激不尽。'],
            ['p3#2', 'Thank you ever so much for your generosity and time, and I look forward to hearing from you.', '万分感谢您的慷慨与宝贵时间，诚挚期待您的回音。'],
        ],
        'cn_paras': [
            '希望收到此信时你一切安好。希望能有机会和你更详细地谈谈{{topic}}。',
            '具体而言，对于以下几点，若能得到您的宝贵指点我将不胜感激。首先，我急切地想了解如何才能更加顺畅地适应当地的风俗与生活方式。此外，我也想征询您的专业判断，了解我的初步设想是否具备实际可行性。鉴于您在此领域的丰富经验与深刻了解，您的指引对我而言将不可或缺。',
            '若您能在百忙之中尽早赐复（如能在{{deadline}}前更好），我将感激不尽。万分感谢您的慷慨与宝贵时间，诚挚期待您的回音。',
        ],
    },
    'opinion': {
        'rows': [
            ['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],
            ['p1s1#1', 'It was a genuine pleasure to receive your thoughtful communication.', '收到你用心写来的信函，我感到十分欣喜。'],
            ['p1s2#1', 'I would like to share with you several reflective thoughts on {{topic}}.', '我想就{{topic}}与你交流几点思考。'],
            ['p2s1#0', 'From my perspective, several distinct dimensions of your work resonate particularly strongly with me.', '在我看来，你的作品中有几个鲜明维度引起了我强烈的共鸣。'],
            ['p2_opinion_s2#0', 'First, I was immensely impressed by the delicate emotional nuance captured in your narrative, particularly {{detail}}.', '首先，你在叙事中所捕捉到的细腻情感令我极为震撼，特别是{{detail}}这一处。'],
            ['p2_opinion_s2#1', 'Without doubt, this creation demonstrates both keen observation and an authentic reverence for everyday existence.', '毫无疑问，这一创作既展现了敏锐的观察力，也饱含对日常生活的真挚敬畏。'],
            ['p2_opinion_s3#0', 'Works of this caliber are invaluable precisely because they prompt us to rediscover profound beauty in everyday moments.', '此类高水准的作品之所以弥足珍贵，恰恰在于它们促使我们重新发掘平凡瞬间中的深刻之美。'],
            ['', 'I would be thoroughly intrigued to learn your own perspective on these reflections when time permits.', '若时间允许，我也极其好奇并期待了解你对这些见解的看法。'],
            ['p3#2', 'Thank you for generously sharing your creative journey, and I look forward to our continued dialogue.', '感谢你慷慨分享你的创作历程，期待我们能保持持续的交流。'],
        ],
        'cn_paras': [
            '希望收到此信时你一切安好。收到你用心写来的信函，我感到十分欣喜。我想就{{topic}}与你交流几点思考。',
            '在我看来，你的作品中有几个鲜明维度引起了我强烈的共鸣。首先，你在叙事中所捕捉到的细腻情感令我极为震撼，特别是{{detail}}这一处。毫无疑问，这一创作既展现了敏锐的观察力，也饱含对日常生活的真挚敬畏。此类高水准的作品之所以弥足珍贵，恰恰在于它们促使我们重新发掘平凡瞬间中的深刻之美。',
            '若时间允许，我也极其好奇并期待了解你对这些见解的看法。感谢你慷慨分享你的创作历程，期待我们能保持持续的交流。',
        ],
    },
}

# ---------------- 场景范文（letters[类型].variants） ----------------
# 方案 A：不给「招募 / 推荐」新开类型、也不新增句库 —— 各挂一封「槽已填好」的整信，
# 句子全部来自既有句库（rows 的 src 仍记来源 bank#idx，前端据此自动分段）；
# 因为 en 已改写成具体内容，前端会判定「与句库原文不同」→ 走独立高亮键，不污染共享键。
# 前端：小作文页类型 tab 下方出现「通用 / 场景名」切换条（smallwriting.js swVariantTabs）。
LETTER_VARIANTS = {
    'notice': [{
        'id': 'recruit',
        'name': '招募志愿者',
        'note': '2015 真题式（招募夏令营志愿者）：每句都出自你已背的通知类句库，只是把槽填成了具体内容——'
                '不新增任何必背句。落款写组织名（如 the Student Union），不写人名。',
        'title': 'NOTICE',
        'rows': [
            ['p1s2#2',
             'In order to recruit volunteers for the summer camp, our school has decided to issue the following notice.',
             '为招募夏令营志愿者，学校决定发布以下通知。'],
            ['p2s1#2',
             'As for the planned event, the main arrangements are as follows.',
             '本次活动的具体安排如下。'],
            ['p2_notice_s2#1',
             'To begin with, the volunteer training will take place at the Student Center, which is convenient for all volunteers.',
             '首先，志愿者培训将在学生活动中心举行，全体志愿者前往都很方便。'],
            ['p2_notice_s3#0',
             'Furthermore, the core agenda of the program will center around camp guidance, team activities and daily care for children, '
             'all of which align closely with the overarching theme.',
             '此外，本次活动的核心内容将围绕营地引导、团队活动和儿童的日常照护展开，均与总体目标高度契合。'],
            ['p2_notice_s4#0',
             'Finally, all volunteers are requested to strictly abide by the camp rules and the instructions of the organizing committee, '
             'thereby ensuring that the program proceeds in an orderly way.',
             '最后，全体志愿者须严格遵守营地规定与组委会安排，以确保活动有序进行。'],
            ['p3#1',
             'You are kindly requested to submit your application form to the Student Union office by June 20 '
             'so that the program can be properly arranged.',
             '请于 6 月 20 日前将报名表交至学生会办公室，以便活动得到妥善安排。'],
            ['p3#5',
             'Please read this notice carefully and pass it on to those concerned.',
             '请仔细阅读本通知并转告相关人员。'],
        ],
        'cn_paras': [
            '为招募夏令营志愿者，学校决定发布以下通知。',
            '本次活动的具体安排如下。首先，志愿者培训将在学生活动中心举行，全体志愿者前往都很方便。'
            '此外，本次活动的核心内容将围绕营地引导、团队活动和儿童的日常照护展开，均与总体目标高度契合。'
            '最后，全体志愿者须严格遵守营地规定与组委会安排，以确保活动有序进行。',
            '请于 6 月 20 日前将报名表交至学生会办公室，以便活动得到妥善安排。请仔细阅读本通知并转告相关人员。',
        ],
    }],
    'intro': [{
        'id': 'recommend',
        'name': '推荐信',
        'note': '推荐一本书 / 一门课 / 一个地方：全部复用介绍类句，第二段三条理由照着换名词即可。'
                '推荐「人」时把 {{topic}} 换成人名、理由换成品质（负责 / 耐心 / 组织力）。',
        'sal': 'Dear Jack,',
        'rows': [
            ['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],
            ['p1s2#4',
             'In this letter, I would like to introduce The Old Man and the Sea to you as an excellent option.',
             '在这封信里，我想把《老人与海》作为一个很好的选择介绍给你。'],
            ['p2_intro_s2#1',
             'From a practical perspective, the novel mainly involves a simple plot and plain language, '
             'aiming to leave readers with a lasting impression.',
             '从实用的角度看，这部小说情节简单、语言平实，目的在于给读者留下持久的印象。'],
            ['p2_intro_s3#0',
             'To begin with, it encompasses a moving story of an old fisherman, '
             'thereby empowering readers to gain a deeper understanding of perseverance.',
             '首先，它包含一个老渔夫的动人故事，使读者能够更深入地理解坚持的意义。'],
            ['p2_intro_s4#0',
             'Taken together, these compelling features render the novel an ideal candidate for readers striving to rebuild their confidence.',
             '总的来说，这些特点使这部小说成为希望重建信心的读者的理想选择。'],
            ['p3#4',
             'I sincerely hope that you will give it a try and experience its distinct charm.',
             '我由衷希望你能读一读，亲自体会它的独特魅力。'],
            ['',
             'Please do not hesitate to contact me should you require any additional information or guidance.',
             '若需要任何进一步的信息或指引，请随时与我联系。'],
        ],
        'cn_paras': [
            '希望收到此信时你一切安好。在这封信里，我想把《老人与海》作为一个很好的选择介绍给你。',
            '从实用的角度看，这部小说情节简单、语言平实，目的在于给读者留下持久的印象。'
            '首先，它包含一个老渔夫的动人故事，使读者能够更深入地理解坚持的意义。'
            '总的来说，这些特点使这部小说成为希望重建信心的读者的理想选择。',
            '我由衷希望你能读一读，亲自体会它的独特魅力。若需要任何进一步的信息或指引，请随时与我联系。',
        ],
    }],
}
# 1) 中文去翻译腔 / 与整信范文同步
CN_FIX2 = {
    'p1s1': {0: '希望收到此信时你一切安好。', 1: '非常高兴收到你的来信。'},
    'p1s2': {
        0: '我写这封信，是想就{{topic}}一事与你沟通。',
        1: '借此信，我想分享我对{{topic}}的一些看法。',
        2: '为进一步推动{{topic}}，学校决定发布以下通知。',
        3: '我写此信，为{{topic}}所引起的问题向你致以诚挚的歉意。',
        4: '在这封信里，我想把{{topic}}作为极佳的选择介绍给你。',
        5: '我写此信，为你的帮助向你表达诚挚的谢意。',
        6: '我写信是想邀请你参加{{topic}}。',
        7: '请允许我向你致以最热烈的祝贺。',
        8: '我写此信，是想与你详细探讨{{topic}}。',
        9: '我写信的主要目的，是就{{topic}}提出几点建议。',
        10: '我写此信，正式反映近期{{topic}}出现的问题。',
    },
    'p2s1': {1: '至于具体措施，我的建议如下。', 2: '至于本次活动，具体安排如下。'},
    'p2_advice_s2': {
        0: '首先，我建议你把{{ving}}{{topic}}落到实处，这能帮你更清楚地认识{{detail}}。',
        1: '具体来说，建议你围绕{{topic}}来{{action}}，这样能逐步改善{{detail}}。',
    },
    'p2_advice_s3': {0: '此外，也建议你{{task}}，以便改善现状。'},
    'p2_invite_s3': {0: '此外，在{{topic}}期间{{task}}，你将能够{{gain}}，这对你大有裨益。'},
    'p2_invite_s4': {0: '最后，你的到来将使{{topic}}更有意义，也能让你{{benefit}}。'},
    'p2_apology_s2': {
        0: '在此我必须承认，我在{{topic}}上的{{fault}}已经造成了{{impact}}。',
        1: '由于我在{{topic}}方面{{fault}}，你不得不面对{{impact}}，这本不该发生。',
    },
    'p2_apology_s3': {0: '尽管{{cause}}在一定程度上解释了事情的起因，但主要责任仍在我。'},
    'p2_congrats_s2': {
        0: '更具体地说，你在{{topic}}上的出色表现清楚地展现了你的{{quality}}。',
        1: '就{{topic}}而言，你在{{achievement}}上的成功确实令人钦佩，也颇具鼓舞意义。',
    },
    'p2_congrats_s4': {0: '最后，{{topic}}上的这一成就必将激励你{{next step}}，助你迈向{{goal}}。'},
    'p2_intro_s2': {
        0: '具体而言，{{topic}}指的是{{subject}}，其突出特点是{{feature}}。',
        1: '从实用的角度看，{{topic}}主要包括{{content}}，目的在于{{purpose}}。',
        2: '更具体而言，在日常生活中，我通常会{{habit1}}并且{{habit2}}，这有助于我保持{{advantage}}。',
    },
    'p2_intro_s3': {0: '首先，它涵盖{{aspect1}}，使{{audience}}能够{{gain1}}。'},
    'p2_intro_s4': {0: '总的来说，这些特点使{{topic}}成为希望{{need}}的{{audience}}的理想选择。'},
    'p2_notice_s2': {
        0: '首先，{{time}}定为{{topic}}的正式时间，届时全体{{audience}}须准时参加。',
        1: '首先，{{topic}}将在{{place}}举行，全体{{audience}}前往都很方便。',
    },
    'p2_notice_s3': {0: '此外，{{topic}}的主要内容包括{{content1}}、{{content2}}和{{content3}}，都紧扣主题。'},
    'p2_notice_s4': {0: '最后，全体{{audience}}须{{requirement}}，以确保{{topic}}有序进行。'},
    'p2_thanks_s2': {
        0: '我想衷心感谢你在我逗留期间给予的热情接待。',
        1: '若没有你慷慨的帮助，我不可能在{{topic}}上取得这样的进步。',
    },
    'p2_thanks_s3': {0: '最让我感动的是你的耐心与友善，让我有宾至如归的感觉。'},
    'p2_complaint_s2': {
        0: '令我失望的是，上周在贵店购买的{{product}}无法正常使用。',
        1: '具体来说，到货仅三天就出现了{{problem}}。',
    },
    'p2_complaint_s3': {0: '若你能尽快安排维修或全额退款，我将不胜感激。'},
    'p2_inquire_s2': {
        0: '具体而言，我想知道如何更好地适应当地的生活。',
        1: '另外，我不确定自己的计划是否可行，很想听听你的意见。',
    },
    'p2_inquire_s3': {0: '鉴于你对当地情况很熟悉，你的建议对我将十分宝贵。'},
    'p2_opinion_s2': {0: '说实话，你分享的内容让我深有感触，尤其是{{detail}}。'},
    'p2_opinion_s3': {0: '原因在于，这类记录能帮我们重新发现平凡时刻中的美好。'},
    'p3': {2: '感谢你抽时间阅读这封信，期待你的回复。', 4: '我衷心希望你能充分利用这次机会{{outcome}}。',
           5: '请仔细阅读本通知并转告相关人员。'},
}
# 2) 英文去被动套路 / 别扭表达
EN_FIX2 = {
    'p2_notice_s2': {1: 'To begin with, {{topic}} will take place at {{place}}, which is convenient for all {{audience}}.'},
}
# 3) 不实用的句子：检索页不再渲染（整信范文未引用，删减不影响任何 src 索引）
HIDE_ITEMS = {
    'p1s1': [2],           # 通知致谢开场：真题通知几乎不这么写，套上就假
    'p2_invite_s2': [1],   # broaden {{gain}} 搭配错误（broaden horizons 才成立）
    'p3': [3],             # To conclude... measures 套路总结句，只适配建议信且烂大街
}
# ---------------- 第三轮：中文中性化 + 英文精简 ----------------
# 原则（用户要求）：模板里的中文**不做文学化润色**，中性直译、贴原意即可——
# 背诵的主体是英文，中文只当"对答案用"，越平实越好记；英文才是打磨重点。
CN_FIX3 = {
    'p1s2': {
        0: '这封信是关于{{topic}}的，希望听听你的看法。',
        1: '我想就{{topic}}分享几点看法。',
        3: '请接受我为{{topic}}给你带来的不便和麻烦所作的诚挚道歉。',
        4: '在这封信里，我想把{{topic}}作为一个很好的选择介绍给你。',
        5: '非常感谢你给予我的慷慨帮助。',
        6: '很高兴邀请你参加{{topic}}。',
        8: '希望能有机会和你更详细地谈谈{{topic}}。',
        9: '我想就{{topic}}提几点建议，希望能对你有用。',
        10: '很遗憾，我不得不就近期{{topic}}出现的问题正式投诉。',
    },
    'p2s1': {0: '更具体地说，主要有以下几点。'},
    'p2_advice_s2': {0: '首先，把{{ving}}{{topic}}付诸实践能帮你更好地理解{{detail}}。'},
    'p2_advice_s3': {0: '同样重要的是，建议定期{{task}}，这样你就能稳步进步。'},
    'p2_apology_s2': {0: '我必须坦承，关于{{topic}}出现的意外疏漏主要源自我的疏忽大意。'},
    'p2_apology_s3': {0: '尽管{{cause}}在一定程度上导致了延误，但主要责任毫无疑问在我。'},
    'p2_congrats_s2': {1: '你在{{achievement}}上取得的里程碑不仅实至名归，也极大地鼓舞了我们所有人。'},
    'p2_intro_s2': {0: '具体而言，{{topic}}代表着{{subject}}，这一事物以其独特的{{feature}}而著称。'},
    'p2_notice_s3': {0: '此外，{{topic}}的核心议程将围绕{{content1}}、{{content2}}和{{content3}}展开，均与总体主题高度契合。'},
    'p2_thanks_s3': {0: '此外，你始终如一的耐心与悉心指引，真正让我感到如在家般温暖。'},
    'p2_invite_s2': {0: '具体而言，我非常高兴邀请你{{join}}{{topic}}，这将为你带来{{gain}}。'},
    'p2_invite_s3': {0: '此外，在{{topic}}期间{{task}}，你将能够{{gain}}，这会对你大有裨益。'},
    'p2_opinion_s2': {0: '首先，你在叙事中所捕捉到的细腻情感令我极为震撼，特别是{{detail}}这一处。',
                      1: '毫无疑问，这一创作既展现了敏锐的观察力，也饱含对日常生活的真挚敬畏。'},
    'p2_opinion_s3': {0: '此类高水准的作品之所以弥足珍贵，恰恰在于它们促使我们重新发掘平凡瞬间中的深刻之美。'},
    'p3': {1: '请你{{expect}}，以便{{topic}}能够得到妥善安排。'},
}
# 英文升级：每类来意句与功能句用**高级句式 + 精准动词**，正式但避开烂大街模板
# （⚠ 反面教材已清除：I am writing to ... 是中国考生最泛滥的低阶开头，阅卷老师看腻了——
#  "精简"不等于"写简单"，要高级、不套路、且有实用性）
EN_FIX3 = {
    'p1s2': {
        0: 'This letter concerns {{topic}}, and I would appreciate your thoughts on it.',
        1: 'I would like to share with you several reflective thoughts on {{topic}}.',
        3: 'Please accept my sincere apology for any inconvenience and trouble that {{topic}} has brought you.',
        5: 'Please allow me to express my profound gratitude for the generous assistance you have extended to me.',
        6: 'It gives me great pleasure to invite you to {{topic}}.',
        8: 'I would appreciate the chance to discuss {{topic}} with you in more detail.',
        9: 'I would like to offer several suggestions on {{topic}}, which I hope may be of use to you.',
        10: 'It is with great regret that I write to lodge a formal complaint regarding recent defects in {{topic}}.',
    },
    'p2s1': {0: 'To be more specific, several aspects of this matter warrant your attention.',
              1: 'As for the practical measures, my suggestions are as follows.'},
    'p2_advice_s2': {0: 'To start with, {{ving}} {{topic}} into practice could help you grasp {{detail}} better.'},
    'p2_advice_s3': {0: 'Equally importantly, it is advisable to {{task}} regularly, so that you can make steady progress.'},
    'p2_advice_s4': {0: 'Finally, establishing a regular habit of {{task}} will undoubtedly yield substantial benefits in the long run.'},
    'p2_invite_s2': {0: 'In particular, I would be delighted to invite you to {{join}} {{topic}}, which will provide you with {{gain}}.'},
    'p2_invite_s3': {0: 'In addition, by {{task}} during {{topic}}, you will be able to {{gain}}, which will prove immensely beneficial to you.'},
    'p2_invite_s4': {0: 'Finally, your distinguished presence will enrich {{topic}} and enable you to {{benefit}} to the fullest.'},
    'p2_thanks_s2': {0: 'First and foremost, I was deeply moved by the warm and gracious reception you accorded me during my stay.'},
    'p2_thanks_s3': {0: 'Furthermore, your unfailing patience and thoughtful guidance genuinely made me feel at home.'},
    'p2_congrats_s2': {0: 'To be more specific, your outstanding achievement in {{topic}} bears clear testimony to your exceptional {{quality}}.'},
    'p2_congrats_s3': {0: 'To a large extent, this well-earned triumph stems from the sustained dedication and perseverance you have exhibited in {{topic}}.'},
    'p2_congrats_s4': {0: 'Finally, this breakthrough will surely propel you toward further excellence in your subsequent endeavors.'},
    'p2_apology_s2': {0: 'I must admit that the unforeseen complications regarding {{topic}} were primarily due to an oversight on my part.'},
    'p2_apology_s3': {0: 'Although {{cause}} partly contributed to the delay, the primary accountability undoubtedly rests with me.'},
    'p2_complaint_s2': {0: 'To my profound disappointment, the {{product}} I purchased from your store has failed to function properly.'},
    'p2_complaint_s3': {0: 'In light of these facts, I would appreciate it if you could arrange an immediate replacement or a full refund.'},
    'p2_intro_s2': {0: 'To be more specific, {{topic}} represents {{subject}}, a concept distinguished by its distinctive {{feature}}.'},
    'p2_intro_s3': {0: 'To begin with, it encompasses {{aspect1}}, thereby empowering {{audience}} to {{gain1}} with high efficiency.'},
    'p2_intro_s4': {0: 'Taken together, these compelling features render {{topic}} an ideal candidate for {{audience}} striving to {{need}}.'},
    'p2_notice_s2': {0: 'First, {{time}} has been designated as the official schedule for {{topic}}, and all {{audience}} are expected to be present punctually.'},
    'p2_notice_s3': {0: 'Furthermore, the core agenda of {{topic}} will center around {{content1}}, {{content2}} and {{content3}}, all of which align closely with the overarching theme.'},
    'p2_notice_s4': {0: 'Finally, all {{audience}} are requested to strictly abide by {{requirement}}, thereby ensuring that {{topic}} proceeds in an orderly way.'},
    'p2_inquire_s2': {0: 'First and foremost, I am eager to know how I can adapt to the local customs and lifestyle more smoothly.'},
    'p2_inquire_s3': {0: 'Given your rich experience and profound familiarity with this field, your guidance would prove indispensable to me.'},
    'p2_opinion_s2': {0: 'First, I was immensely impressed by the delicate emotional nuance captured in your narrative, particularly {{detail}}.'},
    'p2_opinion_s3': {0: 'Works of this caliber are invaluable precisely because they prompt us to rediscover profound beauty in everyday moments.'},
    'p3': {1: 'You are kindly requested to {{expect}} so that {{topic}} can be properly arranged.'},
}

# ---------------- 2026-12-02：补 7 条「短句 + 考研级搭配」兜底句 ----------------
# 真源在外部 md，重跑 build_small_writing.py 不会带出；构建期按本常量追加到各 bank 末尾。
# 全部复用已有占位符，tier=ammo、不设必背、不动老键位与必背数。
# p1s2 两条必须排在 COMBINED_P1S2_PATCH 之前（测试锁死 p1s2 末项为结合型双动词句）。
EXTRA_APPEND_ITEMS = {
    'p1s2': [
        {'en': "On behalf of the Students' Union, I would like to invite you to {{join}} {{topic}}.",
         'cn': '我代表学生会邀请你参加{{topic}}。',
         'tier': 'ammo', 'must': False, 'freq': 2, 'tag': '来意·邀请'},
        {'en': "On behalf of the Students' Union, I would like to inform you of the details of {{topic}}.",
         'cn': '我代表学生会通知你{{topic}}的具体安排。',
         'tier': 'ammo', 'must': False, 'freq': 2, 'tag': '来意·通知'},
    ],
    'p2_advice_s2': [
        {'en': 'It would be wise to {{action}} regularly, which will help you improve {{detail}}.',
         'cn': '定期{{action}}是明智的，这会帮助你提高{{detail}}。',
         'tier': 'ammo', 'must': False, 'freq': 2, 'tag': '具体展开'},
        {'en': 'It is advisable to {{task}} before reaching a final decision.',
         'cn': '在做最后决定前先{{task}}是明智的。',
         'tier': 'ammo', 'must': False, 'freq': 2, 'tag': '具体展开'},
    ],
    'p2_notice_s2': [
        {'en': 'The activity is scheduled from {{time1}} to {{time2}} at {{place}}.',
         'cn': '活动定于{{time1}}至{{time2}}在{{place}}举行。',
         'tier': 'ammo', 'must': False, 'freq': 2, 'tag': '具体展开'},
    ],
    'p3': [
        {'en': 'Feel free to contact me if you have any further questions.',
         'cn': '如有任何问题，欢迎随时联系我。',
         'tier': 'ammo', 'must': False, 'freq': 2, 'tag': '收尾'},
        {'en': 'I hope you find these suggestions practical and easy to follow.',
         'cn': '希望你觉得这些建议实用、好操作。',
         'tier': 'ammo', 'must': False, 'freq': 2, 'tag': '收尾'},
    ],
}

# md 遗留说明仍在教旧衔接词，构建期同步成「换骨架」口径（不再点名某套三连）
NOTES_LINKER_FIX = (
    '把 First、what’s more 这种前缀换一换就好了',
    '把功能句卡第二段那套骨架换一换就好了',
)

# 2026-12-02：功能句占位符默认填词（token → {en, cn}）。
# 句子本身显示填好的词、可点替换；用户选过的词优先，逐句 def 再优先于这张表。
# 只覆盖功能句卡里出现的 token（34 个），不碰整信背诵/24 句必背的 {{topic}} 逻辑。
FUNC_DEFAULTS = {
    'topic': {'en': 'this event', 'cn': '这次活动'},
    'task': {'en': 'take an online course', 'cn': '参加在线课程'},
    'goal': {'en': 'improve your translation skills', 'cn': '提高翻译技能'},
    'audience': {'en': 'students', 'cn': '学生'},
    'action': {'en': 'improving your English', 'cn': '提高你的英语水平'},
    'result': {'en': 'make a wiser choice', 'cn': '做出更明智的选择'},
    'benefit': {'en': 'build up your confidence', 'cn': '建立信心'},
    'reason': {'en': 'a heavy workload', 'cn': '学业负担重'},
    'purpose': {'en': 'ask for advice', 'cn': '征求意见'},
    'point1': {'en': 'regular practice is the key', 'cn': '定期练习是关键'},
    'point2': {'en': 'feedback can speed up your progress', 'cn': '反馈能加快进步'},
    'point3': {'en': 'small steps add up', 'cn': '小步骤累积起来很有效'},
    'prep': {'en': 'learning about the basics', 'cn': '了解基础知识'},
    'noun': {'en': 'regular practice', 'cn': '定期练习'},
    'person': {'en': 'your teacher', 'cn': '你的老师'},
    'verb': {'en': 'offer more practical courses', 'cn': '开设更多实用课程'},
    'theme': {'en': 'traditional Chinese culture', 'cn': '中国传统文化'},
    'feature': {'en': 'paper cutting and calligraphy', 'cn': '剪纸和书法'},
    'value': {'en': 'persistence', 'cn': '坚持'},
    'activity': {'en': 'the English speech contest', 'cn': '英语演讲比赛'},
    'gain': {'en': 'learn useful translation techniques', 'cn': '学到实用的翻译技巧'},
    'bad_result': {'en': 'you may lose motivation', 'cn': '你可能失去动力'},
    'feature1': {'en': 'paper cutting', 'cn': '剪纸'},
    'feature2': {'en': 'calligraphy', 'cn': '书法'},
    'feature3': {'en': 'traditional music', 'cn': '传统音乐'},
    'value1': {'en': 'family ties', 'cn': '家庭纽带'},
    'value2': {'en': 'respect for elders', 'cn': '尊老'},
    'value3': {'en': 'perseverance', 'cn': '毅力'},
    'time': {'en': 'Friday afternoon', 'cn': '周五下午'},
    'time1': {'en': '9 a.m.', 'cn': '上午9点'},
    'time2': {'en': '11 a.m.', 'cn': '上午11点'},
    'expect': {'en': 'reply to me', 'cn': '给我回信'},
    'deadline': {'en': 'this Friday', 'cn': '本周五'},
    'experience': {'en': 'the English speech contest', 'cn': '英语演讲比赛'},
    # 2026-12-02 补：蛋挞包新材料引入的槽位
    'item': {'en': 'a book about Chinese culture', 'cn': '一本关于中国文化的书'},
    'work': {'en': 'the classic Chinese novel The White Snake', 'cn': '中国经典小说《白蛇传》'},
    'major': {'en': 'Computer Science', 'cn': '计算机科学'},
    # 2026-12-11 补：整信背诵 10 型引入的槽位（此前整信只显示空槽，填默认词后需有词可落）
    'detail': {'en': 'the subtle details', 'cn': '其中的微妙之处'},
    'join': {'en': 'take part in', 'cn': '参加'},
    'quality': {'en': 'perseverance', 'cn': '毅力'},
    'achievement': {'en': 'the speech contest', 'cn': '演讲比赛'},
    'product': {'en': 'laptop', 'cn': '笔记本电脑'},
    'problem': {'en': 'battery life', 'cn': '电池续航'},
    'social_issue': {'en': 'environmental pollution', 'cn': '环境污染'},
    'subject': {'en': 'a meaningful cause', 'cn': '一项有意义的事业'},
    'aspect1': {'en': 'the history behind these crafts', 'cn': '这些手艺背后的历史'},
    'gain1': {'en': 'broaden their horizons', 'cn': '开阔眼界'},
    'content1': {'en': 'the opening speech', 'cn': '开幕致辞'},
    'content2': {'en': "contestants' speeches", 'cn': '选手演讲'},
    'content3': {'en': 'the award ceremony', 'cn': '颁奖环节'},
    'requirement': {'en': 'the contest rules', 'cn': '比赛规则'},
}

# 2026-12-02：照大作文「必备骨架 + 弹药句池」格式新增的功能句卡。
# 句子来源：小红书_蛋挞包_周思成小作文笔记整理.md + 小红书_杏子学姐_周思成108黄金句.md
# 只收好写、不绕、能迁移的句子；长难句（108 高级档）不收。
# freq: 3=★★★通用 / 2=★★常用 / 1=★专场；cat 对应 pool_groups.name。
FUNC_CARDS = [
    {
        'id': 'sw_func_p1',
        'title': '小作文 · 第一段（开头）',
        'subtitle': '问候 + 背景 + 写信目的',
        # 2026-12-18：第一段顶部「⭐ 优先背 · 万能开头公式」（对齐第二段万能原因/思路链前置）
        'priority_block': {"badge": "⭐ 优先背", "title": "第一段 · 万能开头公式", "sub": "6 套骨架都套这一条：身份开头 → 高兴来意 → 双动作目的", "lines": ["As a student in our department, it gives me great pleasure to + 来意.", "I would like to + 动作 1 and 动作 2.", "来意动词 6 选 1：learn 建议 / inform 通知 / share 倡议 / invite 邀请 / recommend 推荐 / write 询问"]},
        'skeleton': {
            'en': 'I hope this message finds you well. I would like to {{purpose}} about {{topic}}.',
            'cn': '展信好。我想就{{topic}}{{purpose}}。',
        },
        # 2026-12-02：按用户三套小作文场景配开场骨架（与第二段的场景骨架配套）。
        'skeletons': [
             {
              "name": "建议信",
              "tip": "回复朋友 / 学弟学妹 · 身份开头 + 高兴得知 + 双动作目的",
              "en": "Dear {{name}},\nAs a student in our department, it gives me great pleasure to learn that you are seeking advice on {{topic}}. I would like to offer some practical suggestions and tell you what has worked for me.",
              "cn": "亲爱的{{name}}：\n作为我们系的学生，很高兴得知你正就{{topic}}寻求建议。我想提供几条实用建议，并说说我的有效做法。",
              "def": {
               "name": {
                "en": "Jack",
                "cn": "杰克"
               },
               "topic": {
                "en": "how to improve your English",
                "cn": "如何提高英语"
               }
              }
             },
             {
              "name": "通知邀请",
              "tip": "学生会办活动 · 身份开头 + 高兴通知 + 双动作目的",
              "en": "Notice\nAs a student in our department, it gives me great pleasure to inform you that {{activity}} will be held in our university. I would like to explain the arrangements and encourage you to take part.",
              "cn": "通知\n作为我们系的学生，很高兴通知大家，我校将举办{{activity}}。我想向大家说明安排，并鼓励大家参加。",
              "def": {
               "activity": {
                "en": "the Traditional Culture Week",
                "cn": "传统文化周"
               }
              }
             },
             {
              "name": "倡议书",
              "tip": "呼吁低碳 / 节约 · 身份开头 + 高兴分享 + 双动作号召",
              "en": "Dear fellow students,\nAs a student in our department, it gives me great pleasure to share my thoughts on {{problem}} with you. I would like to call on everyone to take action and make small changes starting today.",
              "cn": "亲爱的同学们：\n作为我们系的学生，很高兴和大家分享我对{{problem}}的看法。我想号召大家行动起来，从今天做起。",
              "def": {
               "problem": {
                "en": "environmental pollution",
                "cn": "环境污染"
               }
              }
             },
             {
              "name": "邀请信",
              "tip": "主动邀请 · 身份开头 + 高兴邀请 + 双动作目的",
              "en": "Dear {{name}},\nAs a student in our department, it gives me great pleasure to invite you to {{activity}}. I would like to share the details with you and explain the arrangements.",
              "cn": "亲爱的{{name}}：\n作为我们系的学生，很高兴邀请你参加{{activity}}。我想向你说明细节和安排。",
              "def": {
               "name": {
                "en": "Jack",
                "cn": "杰克"
               },
               "activity": {
                "en": "an English speech contest",
                "cn": "一场英语演讲比赛"
               }
              }
             },
             {
              "name": "推荐信",
              "tip": "主动推荐 · 身份开头 + 高兴推荐 + 双动作目的",
              "en": "Dear {{name}},\nAs a student in our department, it gives me great pleasure to recommend {{item}} to you. I would like to explain the reasons and share my personal experience with it.",
              "cn": "亲爱的{{name}}：\n作为我们系的学生，很高兴向你推荐{{item}}。我想说明推荐理由，并分享我的亲身体验。",
              "def": {
               "name": {
                "en": "Jack",
                "cn": "杰克"
               },
               "item": {
                "en": "a useful book",
                "cn": "一本有用的书"
               }
              }
             },
             {
              "name": "询问信",
              "tip": "主动询问 · 身份开头 + 高兴来信 + 双动作目的",
              "en": "Dear {{name}},\nAs a student in our department, it gives me great pleasure to write to you about {{topic}}. I would like to ask for some information and seek your advice on how to proceed.",
              "cn": "亲爱的{{name}}：\n作为我们系的学生，很高兴就{{topic}}写信给你。我想询问一些信息，并请教你接下来该怎么做。",
              "def": {
               "name": {
                "en": "Jack",
                "cn": "杰克"
               },
               "topic": {
                "en": "the training program",
                "cn": "培训项目"
               }
              }
             }
        ],
        # 2026-12-11：按 2.27 讲义原文重排为四类（背景提要 / 来信意图 / 公务身份 / 通知概况+目的），
        # 原有 2 组的 16 句全部保留，只改 cat 归到新组；不复活 I am writing to。
        'pool_groups': [
            {'name': '背景提要', 'desc': '第一段第一句：说明什么触发了这封信（讲义 §2.1）'},
            {'name': '来信意图', 'desc': '第一段第二句：一句话点明写信目的（讲义 §2.1）'},
            {'name': '公务身份句', 'desc': '公务信函不可省：对方不认识你，先报身份（讲义 §2.1）'},
            {'name': '通知概况+目的', 'desc': '通知第一段两句：概况 + 目的（讲义 §2.1）'},
        ],
        'pool': [
            {'en': 'I hope this message finds you well!', 'cn': '展信好！', 'tag': '问候', 'cat': '背景提要', 'freq': 3},
            {'en': 'I would like to share several practical suggestions on {{topic}}.', 'cn': '我想就{{topic}}分享几条实用建议。', 'tag': '来意', 'cat': '来信意图', 'freq': 3},
            {'en': 'I would be glad to share some details about {{topic}}.', 'cn': '我很乐意分享关于{{topic}}的一些细节。', 'tag': '介绍', 'cat': '来信意图', 'freq': 2},
            # 押题范文好句（2026-12-09）：感谢 / 道歉 / 投诉，替换 low-tier 来意句
            {'en': 'Please allow me to express my gratitude for your kind assistance during {{topic}}.', 'cn': '请允许我感谢你在{{topic}}期间给予的热情帮助。', 'tag': '感谢信', 'cat': '来信意图', 'freq': 2},
            {'en': 'It is with great regret that I write to apologize for being unable to {{task}}.', 'cn': '很遗憾，我无法{{task}}，特此致歉。', 'tag': '道歉信', 'cat': '来信意图', 'freq': 2},
            {'en': 'It is with great regret that I write to lodge a formal complaint about {{topic}}.', 'cn': '很遗憾，我要就{{topic}}提出正式投诉。', 'tag': '投诉信', 'cat': '来信意图', 'freq': 2},
            {'en': 'I was delighted to hear that you are planning to {{task}}. To help you {{goal}}, I would like to share several practical suggestions.', 'cn': '很高兴得知你计划{{task}}。为了帮你{{goal}}，我想分享几条实用建议。', 'tag': '建议信', 'cat': '背景提要', 'freq': 3},
            # 蛋挞包 p3：共同任务 / 推荐 / 取消 / 询问回信 / 主动介绍
            {'en': 'Having given some thought to our {{task}}, I would like to share my plan with you and hear your views.',
             'cn': '仔细想了想我们的{{task}}，我想和你分享计划，也听听你的看法。',
             'def': {'task': {'en': 'group project', 'cn': '小组项目'}},
             'tag': '共同任务', 'cat': '背景提要', 'freq': 2},
            {'en': 'Since you mentioned your interest in {{topic}}, I would like to tell you more about it and invite you to join us.',
             'cn': '既然你提到对{{topic}}感兴趣，我想向你详细介绍并邀请你加入。', 'tag': '主动介绍+邀请', 'cat': '背景提要', 'freq': 2},
            {'en': "As you mentioned your interest in {{topic}}, I'd like to recommend my favourite one, {{item}}.",
             'cn': '既然你提到对{{topic}}感兴趣，我想推荐我最喜欢的一个，{{item}}。',
             'def': {'topic': {'en': 'traditional Chinese culture', 'cn': '中国传统文化'},
                     'item': {'en': 'a book about paper cutting', 'cn': '一本关于剪纸的书'}},
             'tag': '推荐', 'cat': '背景提要', 'freq': 2},
            {'en': 'I have been looking forward to our scheduled meeting, but I am afraid I will be unable to attend. Please accept my sincere apologies and allow me to explain the situation.',
             'cn': '我一直很期待我们原定的会面，但恐怕无法参加。请接受我诚挚的歉意，允许我解释一下情况。', 'tag': '取消+解释', 'cat': '背景提要', 'freq': 2},
            {'en': 'In response to your inquiry, I would be glad to share some details about {{topic}}.',
             'cn': '针对你的询问，我很乐意分享关于{{topic}}的一些细节。', 'tag': '询问回信', 'cat': '来信意图', 'freq': 2},
            {'en': 'I recently came across an announcement inviting suggestions on how to {{topic}}. I am therefore writing to offer several practical recommendations.', 'cn': '我最近看到一则征集关于如何{{topic}}的建议的通知。因此我写信提出几点切实可行的建议。',
             'def': {'topic': {'en': 'organize a campus reading event', 'cn': '在校内组织一场读书活动'}},
             'tag': '给机构建议', 'cat': '背景提要', 'freq': 2},
            {'en': 'Delighted to learn of your interest in {{topic}}. I would be happy to share some further details with you.', 'cn': '很高兴得知你对{{topic}}感兴趣。我很乐意与你分享更多细节。', 'tag': '介绍', 'cat': '背景提要', 'freq': 3},
            {'en': 'Our university is going to hold {{activity}}, and I would like to invite you to participate.', 'cn': '我们大学将举办{{activity}}，我想邀请你来参加。', 'tag': '通知邀请', 'cat': '通知概况+目的', 'freq': 2},
            {'en': 'Thank you for inviting me to {{task}}. I would be delighted to accept.', 'cn': '感谢你邀请我{{task}}。我很乐意接受。', 'tag': '接受邀请', 'cat': '背景提要', 'freq': 2},
            # 2.27 讲义 §2.1 原文补充（2026-12-11）：被动信背景提要——积极 / 消极 / 通用寒暄
            {'en': 'Thanks for your email. I am very glad to hear that you are interested in {{topic}}.', 'cn': '谢谢你的来信。很高兴得知你对{{topic}}感兴趣。', 'tag': '积极背景', 'cat': '背景提要', 'freq': 3},
            {'en': 'Thank you for sharing {{topic}} with me. I truly enjoyed it.', 'cn': '感谢你与我分享{{topic}}。我真的很喜欢。', 'tag': '积极背景', 'cat': '背景提要', 'freq': 3},
            {'en': 'I was delighted to receive your email about {{topic}}.', 'cn': '很高兴收到你关于{{topic}}的来信。', 'tag': '积极背景', 'cat': '背景提要', 'freq': 2},
            {'en': "I'm sorry to hear that {{topic}}.", 'cn': '得知{{topic}}，我很难过。', 'tag': '消极背景', 'cat': '背景提要', 'freq': 3},
            {'en': 'I must apologize for {{topic}}.', 'cn': '我必须为{{topic}}道歉。', 'tag': '消极背景', 'cat': '背景提要', 'freq': 2},
            {'en': 'I understand your concern about {{topic}}.', 'cn': '我理解你对{{topic}}的担忧。', 'tag': '消极背景', 'cat': '背景提要', 'freq': 2},
            {'en': 'Allow me to extend my warmest greetings to you.', 'cn': '请允许我向你致以最诚挚的问候。', 'tag': '通用寒暄', 'cat': '背景提要', 'freq': 2},
            {'en': 'It gives me great pleasure to write to you.', 'cn': '能给你写这封信，我倍感荣幸。', 'tag': '通用寒暄', 'cat': '背景提要', 'freq': 2},
            # 2.27 讲义 §2.1 来信意图：一律用本站认可的高级引入，不写 I am writing to
            {'en': 'I would like to express my gratitude for {{topic}}.', 'cn': '我想对{{topic}}表达我的感激。', 'tag': '感谢', 'cat': '来信意图', 'freq': 3},
            {'en': 'I would like to clarify some misunderstandings about {{topic}}.', 'cn': '我想澄清关于{{topic}}的一些误解。', 'tag': '澄清', 'cat': '来信意图', 'freq': 2},
            {'en': 'Please allow me to apologize for {{topic}}.', 'cn': '请允许我就{{topic}}道歉。', 'tag': '道歉', 'cat': '来信意图', 'freq': 2},
            {'en': 'I would like to congratulate you on {{topic}}.', 'cn': '我想就{{topic}}向你表示祝贺。', 'tag': '祝贺', 'cat': '来信意图', 'freq': 2},
            {'en': 'It gives me great pleasure to inquire about {{topic}}.', 'cn': '我很高兴询问{{topic}}的情况。', 'tag': '询问', 'cat': '来信意图', 'freq': 2},
            {'en': 'I would like to invite you to participate in {{topic}}.', 'cn': '我想邀请你参加{{topic}}。', 'tag': '邀请', 'cat': '来信意图', 'freq': 3},
            {'en': 'I would like to inform you that {{topic}}.', 'cn': '我想通知你{{topic}}。', 'tag': '通知', 'cat': '来信意图', 'freq': 2},
            {'en': 'I would like to complain about {{topic}}.', 'cn': '我想就{{topic}}提出投诉。', 'tag': '投诉', 'cat': '来信意图', 'freq': 2},
            {'en': 'This letter concerns my suggestion about {{topic}}.', 'cn': '本信涉及我对{{topic}}的建议。', 'tag': '建议', 'cat': '来信意图', 'freq': 3},
            {'en': 'I would like to recommend {{topic}} to you.', 'cn': '我想向你推荐{{topic}}。', 'tag': '推荐', 'cat': '来信意图', 'freq': 2},
            {'en': 'I would like to call on everyone to protect the environment.', 'cn': '我想号召大家保护环境。', 'tag': '呼吁', 'cat': '来信意图', 'freq': 2},
            {'en': 'I would like to reply to your email about {{topic}}.', 'cn': '我想回复你关于{{topic}}的来信。', 'tag': '回复', 'cat': '来信意图', 'freq': 2},
            # 2.27 讲义 §2.1 公务信函身份句（不可省，默认学生身份）
            {'en': 'I am an undergraduate at a university, majoring in {{major}}.', 'cn': '我是一名大学生，专业是{{major}}。', 'tag': '学生身份', 'cat': '公务身份句', 'freq': 3},
            {'en': 'I am a student from the department of {{topic}} at a university.', 'cn': '我是某大学{{topic}}系的学生。', 'tag': '学生身份', 'cat': '公务身份句', 'freq': 2},
            {'en': 'I am currently pursuing a degree in {{topic}} at a university.', 'cn': '我目前在大学攻读{{topic}}学位。', 'tag': '学生身份', 'cat': '公务身份句', 'freq': 2},
            {'en': "On behalf of the Students' Union, I would like to write to you.", 'cn': '我代表学生会给你写这封信。', 'tag': '学生会身份', 'cat': '公务身份句', 'freq': 2},
            # 2.27 讲义 §2.1 通知概况 + 通知目的
            {'en': 'We are pleased to announce that {{activity}} will be held in our university.', 'cn': '我们很高兴宣布，我校将举办{{activity}}。', 'tag': '通知概况', 'cat': '通知概况+目的', 'freq': 3},
            {'en': 'Attention all students interested in {{topic}} on campus!', 'cn': '校园里所有对{{topic}}感兴趣的同学请注意！', 'tag': '通知概况', 'cat': '通知概况+目的', 'freq': 2},
            {'en': "To enrich students' extracurricular life, our club will host {{activity}}.", 'cn': '为了丰富同学们的课外生活，我们社团将举办{{activity}}。', 'tag': '通知概况', 'cat': '通知概况+目的', 'freq': 3},
            {'en': 'This notice serves the purpose of introducing {{topic}}.', 'cn': '本通知旨在介绍{{topic}}。', 'tag': '通知目的', 'cat': '通知概况+目的', 'freq': 2},
            {'en': 'The relevant matters are hereby notified as follows.', 'cn': '现将相关事宜通知如下。', 'tag': '通知目的', 'cat': '通知概况+目的', 'freq': 2},
            {'en': 'The following are the notifications of the relevant matters.', 'cn': '以下是有关事项的通知。', 'tag': '通知目的', 'cat': '通知概况+目的', 'freq': 2},
        ],
    },
    {
        'id': 'sw_func_p2',
        'title': '小作文 · 第二段（主体）',
        'subtitle': '分点建议 / 介绍 / 解释 / 询问',
        'skeleton': {
            'en': 'One point worth noting is that {{point1}}. Equally importantly, {{point2}}. Finally, {{point3}}.',
            'cn': '值得注意的一点是，{{point1}}。同样重要的是，{{point2}}。最后，{{point3}}。',
        },
        # 可切换骨架（2026-12-02）：场景三套（用户给的三段式材料）+ 保留两套老风格。
        # 三套场景骨架：第一点 One point worth noting is that + 递进 + 收尾 By doing so / Otherwise。
        # 前端按 card.id 记住选择；中文中性直译、方便背诵。
        'skeletons': [
             {
              "name": "建议信",
              "tip": "给朋友 / 学弟学妹提建议 · 每个衔接词后先动作、再效果",
              "en": "One point worth noting is that you would do well to {{action1}}. By doing so, you can {{effect1}}. Equally importantly, it is highly recommended that you {{action2}}. This will make your {{skill}} more natural. Finally, you might as well {{action3}}. You are bound to {{benefit}}.",
              "cn": "值得注意的一点是，你最好{{action1}}。这样你就能{{effect1}}。同样重要的是，强烈建议你{{action2}}。这会让你的{{skill}}更加自然。最后，你不妨{{action3}}。你一定能{{benefit}}。",
              "def": {
               "action1": {
                "en": "read English newspapers every day",
                "cn": "每天读英文报纸"
               },
               "effect1": {
                "en": "pick up useful expressions",
                "cn": "学到实用表达"
               },
               "action2": {
                "en": "find a language partner to practice speaking",
                "cn": "找个语伴练习口语"
               },
               "skill": {
                "en": "spoken English",
                "cn": "英语口语"
               },
               "action3": {
                "en": "stick to this habit for at least a month",
                "cn": "把这个习惯至少坚持一个月"
               },
               "benefit": {
                "en": "make steady progress",
                "cn": "稳步进步"
               }
              }
             },
             {
              "name": "通知邀请",
              "tip": "介绍传统文化 / 环保活动 · 每个亮点后紧跟效果，注意事项用 Otherwise 警示",
              "en": "One point worth noting is that the event will feature {{feature1}}. This will give you a close look at {{value1}}. Beyond that, participants can {{feature2}}. You will gain a deeper understanding of {{value2}}. Finally, please remember to {{task}}. Otherwise, you might {{bad_result}}.",
              "cn": "值得注意的一点是，活动将包含{{feature1}}。这会让你近距离了解{{value1}}。除此之外，参与者可以{{feature2}}。你会对{{value2}}有更深的理解。最后，请记得{{task}}。否则，你可能会{{bad_result}}。",
              "def": {
               "feature1": {
                "en": "paper-cutting and calligraphy",
                "cn": "剪纸和书法"
               },
               "value1": {
                "en": "traditional Chinese art",
                "cn": "中国传统艺术"
               },
               "feature2": {
                "en": "experience traditional crafts in person",
                "cn": "亲身体验传统手工艺"
               },
               "value2": {
                "en": "the culture behind them",
                "cn": "背后的文化"
               },
               "task": {
                "en": "sign up before Thursday",
                "cn": "周四前报名"
               },
               "bad_result": {
                "en": "miss the chance to join us",
                "cn": "错过参加的机会"
               }
              }
             },
             {
              "name": "倡议书",
              "tip": "呼吁低碳出行 / 节约资源 · 三点都动作 + 效果，收尾落到共同行动",
              "en": "One point worth noting is that we should {{action1}}. This will ease traffic pressure in our city. Equally importantly, we must {{action2}}. It will cut down waste at source. Finally, everyone is supposed to {{action3}}. By doing so, we can {{benefit}}.",
              "cn": "值得注意的一点是，我们应该{{action1}}。这会缓解城市交通压力。同样重要的是，我们必须{{action2}}。这会从源头减少浪费。最后，每个人都应该{{action3}}。这样我们就能{{benefit}}。",
              "def": {
               "action1": {
                "en": "choose public transport instead of private cars",
                "cn": "选择公共交通而非私家车"
               },
               "action2": {
                "en": "reduce the use of disposable plastic bags",
                "cn": "减少使用一次性塑料袋"
               },
               "action3": {
                "en": "take the initiative to sort the garbage",
                "cn": "主动垃圾分类"
               },
               "benefit": {
                "en": "build a greener and more sustainable campus",
                "cn": "建设更绿色、更可持续的校园"
               }
              }
             },
             {
              "name": "因果链",
              "tip": "不靠序号词，靠 so that / This way 自带因果 · 每点动作 + 效果",
              "en": "One point worth noting is that {{prep}} comes first. By doing so, you can {{result}}, so that {{action}} becomes easier. Equally importantly, to {{goal}}, you can {{task}}. This way, you can {{gain}}. Finally, keep a record of your progress. By doing so, you will stay motivated.",
              "cn": "值得注意的一点是，先{{prep}}。这样你就能{{result}}，从而让{{action}}这件事更轻松。同样重要的是，为了{{goal}}，你可以{{task}}。这样你就能{{gain}}。最后，记录下自己的进度。这样你就能保持动力。",
              "def": {
               "action": {
                "en": "improving your English",
                "cn": "提高你的英语水平"
               },
               "prep": {
                "en": "learning about the basics",
                "cn": "了解基础知识"
               },
               "result": {
                "en": "make steady progress",
                "cn": "稳步进步"
               },
               "goal": {
                "en": "improve your translation skills",
                "cn": "提高翻译技能"
               },
               "task": {
                "en": "take an online course or seek professional guidance",
                "cn": "参加在线课程或寻求专业指导"
               },
               "gain": {
                "en": "learn useful translation techniques more rapidly and avoid common mistakes",
                "cn": "更快学到有用的翻译技巧并避免常见错误"
               }
              }
             },
             {
              "name": "介绍说明",
              "tip": "介绍活动 / 作品 / 传统节日 · 保留 Themed around 高级句，每点动作 + 效果",
              "en": "One point worth noting is that the event has much to offer. Themed around {{theme}}, the event will showcase {{feature}}, highlighting the public's appreciation for {{value}}. Equally importantly, participants can {{task}}. This will give them a closer look at {{culture}}. Finally, there will be a question-and-answer session. By doing so, everyone can {{benefit}}.",
              "cn": "值得注意的一点是，这次活动有很多值得期待的内容。以{{theme}}为主题，活动将展示{{feature}}，凸显公众对{{value}}的重视。同样重要的是，参与者可以{{task}}。这会让他们近距离了解{{culture}}。最后，还会安排一个问答环节。这样大家都能{{benefit}}。",
              "def": {
               "theme": {
                "en": "traditional Chinese culture",
                "cn": "中国传统文化"
               },
               "feature": {
                "en": "paper-cutting and calligraphy",
                "cn": "剪纸和书法"
               },
               "value": {
                "en": "traditional Chinese art",
                "cn": "中国传统艺术"
               },
               "task": {
                "en": "experience traditional crafts in person",
                "cn": "亲身体验传统手工艺"
               },
               "culture": {
                "en": "the culture behind them",
                "cn": "背后的文化"
               },
               "benefit": {
                "en": "develop a lasting interest in it",
                "cn": "对它产生持久兴趣"
               }
              }
             },
             {
              "name": "邀请信",
              "tip": "主动邀请 · 三要点全部动作 + 效果",
              "en": "One point worth noting is that the event will feature {{activity}}. By doing so, you can {{benefit1}}. Equally importantly, you will meet participants from other classes. This will broaden your horizons. Finally, there will be a question-and-answer session. By doing so, you can {{benefit2}}.",
              "cn": "值得注意的一点是，活动将包含{{activity}}。这样你就能{{benefit1}}。同样重要的是，你会认识其他班的同学。这会开阔你的眼界。最后，还会安排一个问答环节。这样你就能{{benefit2}}。",
              "def": {
               "activity": {
                "en": "a speech contest",
                "cn": "一场演讲比赛"
               },
               "benefit1": {
                "en": "improve your public speaking",
                "cn": "提高你的公众表达能力"
               },
               "benefit2": {
                "en": "exchange ideas with others",
                "cn": "和别人交流想法"
               }
              }
             },
             {
              "name": "推荐信",
              "tip": "主动推荐 · 三要点全部动作 + 效果",
              "en": "One point worth noting is that this book explains ideas in plain language. By doing so, you can grasp the basics quickly. Equally importantly, it includes many real-life examples. This will help you apply what you learn. Finally, it offers exercises after each chapter. By doing so, you can {{benefit}}.",
              "cn": "值得注意的一点是，这本书用通俗语言讲解观点。这样你就能快速掌握基础知识。同样重要的是，它包含很多真实案例。这会帮你学以致用。最后，每章后面都有练习。这样你就能{{benefit}}。",
              "def": {
               "benefit": {
                "en": "check your progress step by step",
                "cn": "一步步检验自己的进步"
               }
              }
             },
             {
              "name": "询问信",
              "tip": "主动询问 · 三要点全部动作 + 效果",
              "en": "One point worth noting is that you could send me the application form. By doing so, I can prepare the required documents in time. Equally importantly, please let me know the deadline. This will help me arrange my schedule. Finally, you might share the contact information. By doing so, I can reach the right person directly.",
              "cn": "值得注意的一点是，你可以把申请表发给我。这样我就能及时准备所需材料。同样重要的是，请告诉我截止时间。这会帮我安排时间。最后，你可以提供联系方式。这样我就能直接联系到负责人。",
              "def": {}
             }
            ],
        'pool_groups': [
            {'name': '建议·三步法', 'desc': '做起来 → 做好 → 做稳，建议信主力'},
            {'name': '介绍·说明', 'desc': '活动 / 作品 / 传统 / 趋势'},
            {'name': '通知·安排', 'desc': '时间地点 / 亮点 / 要求'},
            {'name': '原因·解释', 'desc': '推荐理由 / 取消原因'},
            {'name': '询问·反馈', 'desc': '英语二极常考'},
            {'name': '道歉·感谢', 'desc': '态度要实在，别空喊'},
        ],
        'pool': [
            # 2026-12-02：占位符默认填词（def）取自笔记原例句，句子本身即例句；不再单列 eg。
            # 同一 token 在不同句子词性不同（action 一动名词一动词原形），故必须逐句配。
            {'en': 'Before {{action}}, it is worth {{prep}}, so that {{result}}.',
             'cn': '在{{action}}之前，先{{prep}}是值得的，这样你就能{{result}}。',
             'def': {'action': {'en': 'improving your English', 'cn': '提高你的英语水平'},
                     'prep': {'en': 'learning about the basics', 'cn': '了解基础知识'},
                     'result': {'en': 'you can make steady progress', 'cn': '稳步进步'}},
             'tag': '前置准备', 'cat': '建议·三步法', 'freq': 3},
            {'en': 'One point worth noting is that {{noun}} is critical for {{audience}} to {{goal}}, so I suggest that {{person}} {{verb}}.',
             'cn': '值得注意的一点是，{{noun}}对{{audience}}{{goal}}至关重要，所以我建议{{person}}{{verb}}。',
             'def': {'noun': {'en': 'adequate nutrition', 'cn': '充足的营养'},
                     'audience': {'en': 'students', 'cn': '学生'},
                     'goal': {'en': 'maintain good health', 'cn': '保持健康'},
                     'person': {'en': 'the university canteen', 'cn': '大学食堂'},
                     'verb': {'en': 'offer more dishes rich in protein', 'cn': '提供更多富含蛋白质的菜品'}},
             'tag': '重要性→建议', 'cat': '建议·三步法', 'freq': 3},
            {'en': 'To {{goal}}, you can {{task}}. This way, you can {{result}}.',
             'cn': '为了{{goal}}，你可以{{task}}。这样你就能{{result}}。',
             'def': {'goal': {'en': 'improve your translation skills', 'cn': '提高翻译技能'},
                     'task': {'en': 'take an online course or seek professional guidance', 'cn': '参加在线课程或寻求专业指导'},
                     'result': {'en': 'learn useful translation techniques more rapidly and avoid common mistakes', 'cn': '更快学到有用的翻译技巧并避免常见错误'}},
             'tag': '做法→效果', 'cat': '建议·三步法', 'freq': 3},
            {'en': 'If you intend to {{goal}}, it is advisable to {{task}}. For example, you can {{action}}.',
             'cn': '如果你想{{goal}}，建议{{task}}。比如你可以{{action}}。',
             'def': {'goal': {'en': 'make steady progress in translation', 'cn': '在翻译上稳步进步'},
                     'task': {'en': 'practise regularly', 'cn': '定期练习'},
                     'action': {'en': 'translate a short passage every day', 'cn': '每天翻译一小段'}},
             'tag': '进阶做法', 'cat': '建议·三步法', 'freq': 2},
            {'en': 'Finally, try to {{task}} if possible. By doing so, you will be able to {{benefit}}.',
             'cn': '最后，如果可能的话尽量{{task}}。这样你就能{{benefit}}。',
             'def': {'task': {'en': 'find a partner who is learning translation', 'cn': '找一个也在学习翻译的伙伴'},
                     'benefit': {'en': 'stay more motivated', 'cn': '保持更强的动力'}},
             'tag': '补充提醒', 'cat': '建议·三步法', 'freq': 2},
            {'en': 'Finally, remember to {{task}}, as {{reason}}. Otherwise, {{bad_result}}.',
             'cn': '最后，记得{{task}}，因为{{reason}}。否则{{bad_result}}。',
             'def': {'task': {'en': 'wear comfortable shoes', 'cn': '穿舒适的鞋子'},
                     'reason': {'en': 'the tour involves a lot of walking', 'cn': '游览需要大量步行'},
                     'bad_result': {'en': 'you may get tired halfway through the visit', 'cn': '你可能会在参观途中累坏'}},
             'tag': '避坑提醒', 'cat': '建议·三步法', 'freq': 2},
            {'en': 'We should get into the good habit of {{task}}.', 'cn': '我们应该养成{{task}}的好习惯。',
             'def': {'task': {'en': 'taking notes in class', 'cn': '上课记笔记'}},
             'tag': '习惯', 'cat': '建议·三步法', 'freq': 2},
            {'en': 'Themed around {{theme}}, the event will showcase {{feature}}, highlighting the public\'s appreciation for {{value}}.',
             'cn': '以{{theme}}为主题，活动将展示{{feature}}，凸显公众对{{value}}的重视。',
             'def': {'feature': {'en': 'paper-cutting and calligraphy', 'cn': '剪纸和书法'},
                     'value': {'en': 'perseverance', 'cn': '坚持'}},
             'tag': '主题特点', 'cat': '介绍·说明', 'freq': 3},
            {'en': 'It features {{feature1}}, {{feature2}} and {{feature3}}.', 'cn': '它的特色是{{feature1}}、{{feature2}}和{{feature3}}。', 'tag': '特色', 'cat': '介绍·说明', 'freq': 2},
            {'en': 'These customs reflect the value people place on {{value1}}, {{value2}} and {{value3}}.', 'cn': '这些习俗反映了人们对{{value1}}、{{value2}}和{{value3}}的重视。', 'tag': '价值', 'cat': '介绍·说明', 'freq': 3},
            {'en': '{{topic}} is widely used in China and has become an important part of daily life.', 'cn': '{{topic}}在中国被广泛使用，已成为日常生活的重要组成部分。',
             'def': {'topic': {'en': 'Paper cutting', 'cn': '剪纸'}},
             'tag': '现状', 'cat': '介绍·说明', 'freq': 2},
            {'en': 'Its popularity reflects the value people place on {{value}}.', 'cn': '它的普及反映了人们对{{value}}的重视。', 'tag': '意义', 'cat': '介绍·说明', 'freq': 2},
            # 蛋挞包 p4：作品介绍 / 个人感受（介绍·说明）
            {'en': 'Our play is based on {{work}}, a well-known story that has inspired many adaptations.',
             'cn': '我们的短剧改编自{{work}}，这是一个著名的故事，已被多次改编。', 'tag': '作品来源', 'cat': '介绍·说明', 'freq': 2},
            {'en': 'It will feature lively dialogue, touching scenes and expressive performances, reflecting Chinese ideas of love, loyalty and family unity.',
             'cn': '它将有生动的对白、感人的场景和富有表现力的表演，反映中国人对爱、忠诚和家庭团聚的理念。', 'tag': '作品亮点', 'cat': '介绍·说明', 'freq': 1},
            {'en': 'I particularly enjoy {{activity}}, as it gives us time to catch up and enjoy each other\'s company.',
             'cn': '我特别喜欢{{activity}}，因为这给了我们叙旧和享受彼此陪伴的时间。', 'tag': '个人感受', 'cat': '介绍·说明', 'freq': 2},
            {'en': 'Scheduled for {{time}}, the event will take place from {{time1}} to {{time2}}',
             'cn': '活动定于{{time}}举行，时间为{{time1}}至{{time2}}。',
             'def': {'time2': {'en': '11 a.m.', 'cn': '上午11点'}},
             'tag': '时间地点', 'cat': '通知·安排', 'freq': 3},
            {'en': 'Several teachers will serve as judges and offer professional feedback.', 'cn': '几位老师将担任评委并提供专业点评。', 'tag': '亮点', 'cat': '通知·安排', 'freq': 2},
            {'en': 'Preference will be given to students who are proficient in English and available throughout the camp.', 'cn': '英语熟练且能全程参与的同学将优先考虑。', 'tag': '要求', 'cat': '通知·安排', 'freq': 2},
            # 蛋挞包 p1–p3：志愿者职责 / 互动环节（通知·安排）
            {'en': 'The main duties include guiding visitors, assisting with group activities and answering questions.',
             'cn': '主要职责包括引导参观者、协助小组活动以及回答问题。', 'tag': '职责', 'cat': '通知·安排', 'freq': 2},
            {'en': 'An interactive session will allow participants to make their own paper-cut decorations and ask the craftspeople questions.',
             'cn': '互动环节将让参与者自己动手制作剪纸装饰，并向手艺人提问。', 'tag': '互动环节', 'cat': '通知·安排', 'freq': 1},
            {'en': 'Here is the relevant information:', 'cn': '以下是相关信息：', 'tag': '信息导入', 'cat': '通知·安排', 'freq': 2},
            {'en': 'There are probably several reasons for this shift in {{topic}}.', 'cn': '{{topic}}出现这一变化可能有几个原因。', 'tag': '原因', 'cat': '原因·解释', 'freq': 3},
            {'en': 'Perhaps the main reason is {{reason}}.', 'cn': '也许主要原因是{{reason}}。', 'tag': '主因', 'cat': '原因·解释', 'freq': 3},
            {'en': 'The reasons why I highly recommend it are as follows.', 'cn': '我强烈推荐它的原因如下。', 'tag': '推荐理由', 'cat': '原因·解释', 'freq': 2},
            {'en': "Equally importantly, it is closely related to the daily life of {{audience}}.", 'cn': '同样重要的是，它与{{audience}}的日常生活密切相关。',
             'def': {'audience': {'en': 'young people', 'cn': '年轻人'}},
             'tag': '次因', 'cat': '原因·解释', 'freq': 2},
            {'en': 'Could you tell me more about {{topic}}? I would like to {{purpose}}.', 'cn': '你能多告诉我一些关于{{topic}}的事吗？我想{{purpose}}。', 'tag': '询问信息', 'cat': '询问·反馈', 'freq': 3},
            {'en': 'Would the plan I have outlined work for you? I would be happy to make adjustments.', 'cn': '我概述的计划对你可行吗？我很乐意做出调整。', 'tag': '征求意见', 'cat': '询问·反馈', 'freq': 2},
            {'en': 'I would also appreciate your suggestions on {{topic}}. This would mean a lot to me.', 'cn': '我也很感激你关于{{topic}}的建议。这对我意义重大。', 'tag': '请求建议', 'cat': '询问·反馈', 'freq': 2},
            # 蛋挞包 p5：取消原因 / 改期询问（原因·解释 / 询问·反馈）
            {'en': 'The primary reason for {{topic}} is that {{reason}}.',
             'cn': '{{topic}}的首要原因是{{reason}}。',
             'def': {'topic': {'en': 'cancelling my visit', 'cn': '取消我的拜访'},
                     'reason': {'en': 'a flu outbreak has recently hit our area', 'cn': '近期我们地区爆发了流感'}},
             'tag': '取消主因', 'cat': '原因·解释', 'freq': 2},
            {'en': 'Could we reschedule our meeting for {{time}}? If that does not suit your schedule, I would be happy to meet at another time.',
             'cn': '我们能将见面改到{{time}}吗？如果那不符合你的日程，我很乐意在另一个时间见面。', 'tag': '改期询问', 'cat': '询问·反馈', 'freq': 2},
            {'en': 'I must admit that the delay was primarily due to an oversight on my part.', 'cn': '我必须承认，延误主要是由于我的疏忽。', 'tag': '道歉', 'cat': '道歉·感谢', 'freq': 3},
            {'en': 'I was deeply moved by the warm reception you accorded me during my stay.', 'cn': '你在我逗留期间的热情接待让我深受感动。', 'tag': '感谢', 'cat': '道歉·感谢', 'freq': 2},
            {'en': 'Your patient guidance genuinely made me feel at home.', 'cn': '你的耐心指导真的让我感到宾至如归。', 'tag': '感谢+影响', 'cat': '道歉·感谢', 'freq': 2},
        ],
    },
    {
        'id': 'sw_func_p3',
        'title': '小作文 · 第三段（收尾）',
        'subtitle': '期待回复 / 客套收尾 + 落款',
        'skeleton': {
            'en': 'I hope you will find these suggestions beneficial. I look forward to your reply.',
            'cn': '希望你觉得这些建议有用。期待你的回复。',
        },
        # 2026-12-02：三套场景收尾（与第二段的场景骨架配套，含落款）。
        'skeletons': [
             {
              "name": "建议信",
              "tip": "建议有用 + 追问 + 期待回信，固定两句正文",
              "en": "I hope these suggestions prove practical, and please let me know if you have any questions. I am looking forward to hearing from you soon.\nYours sincerely,\nLi Ming",
              "cn": "希望这些建议切实可行，如有问题请告诉我。期待很快收到你的回信。\n你真诚的，\n李明"
             },
             {
              "name": "通知邀请",
              "tip": "恳请接受 + 期待回信，固定两句正文",
              "en": "We would appreciate it very much if you could accept our invitation. I am looking forward to hearing from you soon.\nThe Student Union",
              "cn": "如蒙应邀，我们将不胜感激。期待很快收到你的回信。\n学生会"
             },
             {
              "name": "倡议书",
              "tip": "呼吁同行 + 共同目标，固定两句正文",
              "en": "I hope everyone can join us in this meaningful cause. Together, we can build a greener and more sustainable campus.\nYours,\nLi Ming",
              "cn": "希望大家都能加入这项有意义的事业。齐心协力，我们就能建设更绿色、更可持续的校园。\n你的，\n李明"
             },
             {
              "name": "邀请信",
              "tip": "期待参加 + 期待回信，固定两句正文",
              "en": "I would be delighted if you could join us. I am looking forward to hearing from you soon.\nYours sincerely,\nLi Ming",
              "cn": "如果你能参加，我会非常高兴。期待很快收到你的回信。\n你真诚的，\n李明"
             },
             {
              "name": "推荐信",
              "tip": "推荐有用 + 期待回信，固定两句正文",
              "en": "I hope my recommendation will be helpful to you. I am looking forward to hearing from you soon.\nYours sincerely,\nLi Ming",
              "cn": "希望我的推荐对你有帮助。期待很快收到你的回信。\n你真诚的，\n李明"
             },
             {
              "name": "询问信",
              "tip": "感谢协助 + 期待回信，固定两句正文",
              "en": "Thank you in advance for your time and assistance. I am looking forward to hearing from you soon.\nYours sincerely,\nLi Ming",
              "cn": "提前感谢你的时间与协助。期待很快收到你的回信。\n你真诚的，\n李明"
             }
        ],
        'pool_groups': [
            {'name': '期待回复', 'desc': '按题目要求挑一条'},
            {'name': '客套收尾', 'desc': '锦上添花，别堆两条以上'},
        ],
        'pool': [
            {'en': 'I hope you will find these suggestions useful / helpful.', 'cn': '希望你觉得这些建议有用。',
             'tag': '建议有用', 'cat': '期待回复', 'freq': 3},
            {'en': 'We look forward to your participation / application.', 'cn': '期待你的参与 / 报名。', 'tag': '期待参与', 'cat': '期待回复', 'freq': 3},
            {'en': 'I look forward to your feedback / reply.', 'cn': '期待你的反馈/回复。', 'tag': '期待回复', 'cat': '期待回复', 'freq': 3},
            {'en': 'Should you have any further questions, please feel free to contact me.', 'cn': '如有任何问题，请随时联系我。', 'tag': '疑问联系', 'cat': '期待回复', 'freq': 2},
            {'en': 'I would appreciate it if you could {{expect}} by {{deadline}}.', 'cn': '如果你能在{{deadline}}前{{expect}}，我将不胜感激。', 'tag': '请求回信', 'cat': '客套收尾', 'freq': 3},
            {'en': 'I am certain you will not only enjoy {{experience}} but also gain {{benefit}}.', 'cn': '我相信你不仅能享受{{experience}}，还能收获{{benefit}}。',
             'def': {'benefit': {'en': 'a great deal of worthwhile experience', 'cn': '大量有用的经验'}},
             'tag': '额外收获', 'cat': '客套收尾', 'freq': 2},
            {'en': 'I hope you find these suggestions practical and easy to follow.', 'cn': '希望你觉得这些建议实用、好操作。', 'tag': '建议实用', 'cat': '客套收尾', 'freq': 2},
            {'en': 'I would be happy to make adjustments to better suit your needs.', 'cn': '我很乐意做出调整以更好地满足你的需求。', 'tag': '调整意愿', 'cat': '客套收尾', 'freq': 2},
        ],
    },
]

# ---------------- 统一 8 句位骨架覆盖（2026-12-10） ----------------
# 上面 LETTERS / LETTER_VARIANTS 是旧版「10 套各自独立骨架」，已由
# tools/letter_skeleton.py 的统一骨架取代（8 句位 + 三个固定衔接词）。
# 这里做真源对齐：万一有人重跑 build_small_writing.py，产出的也是统一骨架。
# ⚠️ 但 build 本身仍不安全（源 md 已漂移，会把「I am writing to」等旧写法写回 banks），
#    日常改动请走 tools/patch_letter_skeleton.py 定点写 JSON。
try:
    from letter_skeleton import SKELETON_LETTERS, SKELETON_VARIANTS  # noqa: E402
    LETTERS = SKELETON_LETTERS
    LETTER_VARIANTS = SKELETON_VARIANTS
except ImportError:  # 独立运行（无 tools 目录在 sys.path）时保持旧定义
    pass
