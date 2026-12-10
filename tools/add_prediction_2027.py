# -*- coding: utf-8 -*-
"""新增 2027 预测题 8 篇到押题真源（幂等）。

来源：27考研英语作文终极预测（题目册 + 晶婷版配套范文），用户 2026-12-10 选定。
范围：英二会考的 8 题——单图表 02、双图表 06、小作文 08-13。
排除：单图画 01、双图画 04、材料作文 05/07（英二不考）。

底稿：晶婷版原文；两处改写：
  · 大作文首句套本项目图表骨架（用户 2026-12-10 定「只套首句」）；
  · 小作文 I am writing to → 本项目模板库的来意句（全库已清该低阶开头）。

改动三处真源：
  1. tools/yati_orig_en.json  —— 英文分句 + 段落原文 v
  2. tools/yati_orig_cn.py    —— 逐句中文 CN[no]
  3. pwa/data/yati.json       —— item 呈现字段（title/en/notes/img）
  4. tools/build_yati_template.py —— 分组 / 优先级 / 小作文题号集合
  5. tools/yati_swaps.py      —— 新题的整句替换（挂骨架句，不挂血肉句）

配图：pwa/data/yati/{43..50}.jpg 由题目册对应页渲染，脚本只登记路径。

用法：python tools/add_prediction_2027.py [--dry]
"""
import io, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN_FILE = os.path.join(ROOT, 'tools', 'yati_orig_en.json')
CN_FILE = os.path.join(ROOT, 'tools', 'yati_orig_cn.py')
YATI_FILE = os.path.join(ROOT, 'pwa', 'data', 'yati.json')
BUILD_FILE = os.path.join(ROOT, 'tools', 'build_yati_template.py')
SWAP_FILE = os.path.join(ROOT, 'tools', 'yati_swaps.py')

DRY = '--dry' in sys.argv

# ── 8 篇新题：no / 题面 / 页号 / 分组 / blocks(sents + cn 逐句) ──────────
# sents 与 cn 必须一一对应；v = ' '.join(sents) 由脚本自动拼，不手填。
ITEMS = [
    dict(no=43, title='公民科学素质的变化', en='changes in scientific literacy among Chinese citizens',
         notes_zh='2022—2025 年我国公民具备科学素质的比例：12.93%、14.14%、15.37%、16.74%，逐年稳步上升。',
         page=3, group='t0', cn=[
            ["上述柱状图清晰地展示了 18 至 69 岁中国公民达到国家科学素质标准的比例从 2022 年到 2025 年的变化。",
             "这一比例从 2022 年的 12.93% 稳步升至 2023 年的 14.14%，2024 年达到 15.37%，2025 年为 16.74%。"],
            ["这些数字背后是一项有实际价值的技能。",
             "设想一位园艺爱好者读到某种新型肥料能让番茄长得更快。",
             "在给所有植株使用之前，她可以先在几株上试用。",
             "如果处理过的植株同时获得了更多光照，她就没有依据把效果归功于肥料。",
             "给两组植株相同的光照和水分，比较才有意义。",
             "理解如何检验一种说法，能改变她买什么、怎么用。"],
            ["做决定前先看证据，是值得培养的习惯。",
             "学校可以让学生为生活中遇到的说法设计一项公平的检验，以此练习这种能力。"],
         ],
         sents=[
            ["The bar chart above clearly illustrates the changes in the proportion of Chinese citizens aged 18 to 69 who met the national standard for scientific literacy from 2022 to 2025.",
             "It rose steadily from 12.93% in 2022 to 14.14% in 2023, reached 15.37% in 2024 and stood at 16.74% in 2025."],
            ["Behind these figures lies a skill with practical value.",
             "Consider a gardener who reads that a new plant food makes tomatoes grow faster.",
             "Before using it on every plant, she could try it on a few.",
             "If the treated plants get more sunlight as well, she has little basis for crediting the plant food.",
             "Giving both groups similar amounts of light and water would make the comparison more useful.",
             "Understanding how to test a claim can therefore change what she buys and how she uses it."],
            ["Considering the evidence before making a choice is a habit worth developing.",
             "Schools can give students practice by asking them to design a fair test for a claim they encounter at home."],
         ]),

    dict(no=44, title='年轻人的锻炼频率与目的', en='how often young people exercise and why',
         notes_zh='饼图：偶尔锻炼 42%、经常锻炼 35%、几乎不锻炼 23%；柱状图：强身健体 54.1%、缓解压力 32.3%、改善体型 13.6%。',
         page=7, group='t3', cn=[
            ["上述饼图显示，受访年轻人中 42% 偶尔锻炼，35% 经常锻炼，23% 几乎不锻炼。",
             "柱状图列出了他们锻炼的主要原因：强身健体以 54.1% 居首，其次是缓解压力 32.3% 和改善体型 13.6%。"],
            ["综合这些数据可以得出结论：锻炼对年轻人有多方面吸引力，但规律锻炼远未成为常态。",
             "这一区别对高校设计体育活动很关键。",
             "竞技比赛适合每周已经训练的学生。",
             "而想在考试后放松的同学，可能更喜欢和朋友打一场轻松的球，半小时后就能离开。",
             "两类学生都有理由使用同一片场地。"],
            ["在我看来，实用的第一步是预留一些场地时间用于非正式活动，并在入口处提供器材借用。",
             "这样学生就能先试一项运动，再决定是否加入队伍或购买自己的装备。"],
         ],
         sents=[
            ["The pie chart above clearly illustrates how young people's exercise habits are distributed: 42% exercise occasionally, 35% do so regularly and 23% hardly ever exercise.",
             "The bar chart lists their main reasons for doing so, with improving physical fitness ranking first at 54.1%, followed by relieving stress at 32.3% and improving their physique at 13.6%."],
            ["Considering the data provided, we can conclude that exercise appeals to young people for several reasons, although a regular routine is far from universal.",
             "This distinction matters when a college designs a sports program.",
             "A competitive tournament may suit students who already train every week.",
             "Someone hoping to unwind after an exam, however, might prefer a relaxed game with friends and the freedom to leave after half an hour.",
             "Both students have a reason to use the same court."],
            ["In my view, a useful first step would be to reserve some court time for informal games and lend equipment at the entrance.",
             "Students could then try a sport before committing to a team or buying their own equipment."],
         ]),

    dict(no=45, title='食堂英文菜单改进建议', en='suggestions on the cafeteria English menu',
         notes_zh='给食堂经理写信：说明留学生看不懂菜名（举例），建议加配料说明。',
         page=9, group='t1', sign='Yours sincerely,', name='Li Ming', cn=[
            ["尊敬的食堂经理："],
            ["关于我校食堂的英文菜单，我想代表几位常在这里用餐的留学生提出一点改进建议。"],
            ["一位不吃蘑菇的同学点了「罗汉斋」，事先并不知道里面有蘑菇。",
             "菜名完全看不出配料，而午餐队伍又太长，不可能每道菜都问。",
             "能否在每个英文名旁边加一行简短的配料表？",
             "工作人员可以先从每日特色菜做起，等这些菜再次供应时直接沿用之前的描述。"],
            ["如果您需要帮忙核对英文标签，随时可以联系我。"],
            ["谨启，"],
            ["李明"],
         ],
         sents=[
            ["Dear Cafeteria Manager,"],
            ["Regarding the English menu in our cafeteria, I would like to suggest a change on behalf of several international students who eat there regularly."],
            ["A classmate who dislikes mushrooms ordered \"Buddha's Delight\" without realizing it contained them.",
             "The name gave her no clue about the ingredients, and the lunch queue was too long for her to ask about every dish.",
             "Could you add a short ingredient list beside each English name?",
             "Your staff could start with the daily specials and reuse the descriptions whenever those dishes return."],
            ["Please feel free to contact me if you would like help checking the English labels."],
            ["Yours sincerely,"],
            ["Li Ming"],
         ]),

    dict(no=46, title='邀请同学演示自行车维修', en='inviting Sam to demonstrate bicycle repair',
         notes_zh='邀请交换生 Sam 在社团维修工作坊做简短演示，建议新手能学的维修项目，并询问工具安排。',
         page=10, group='t1', sign='Best wishes,', name='Li Ming', cn=[
            ["亲爱的 Sam："],
            ["关于我们社团下周六的维修工作坊，我想邀请你做一次简短的自行车维修演示。",
             "你一边动手一边讲解的本领我很佩服。"],
            ["你能教新手怎么把脱落的链条装回齿轮上吗？",
             "有几位会员因为不会装，只能推车回家。",
             "请告诉我们要准备哪些工具，以及户外场地是否合适。",
             "我们可以提供一辆自行车用于演示。"],
            ["希望你能来学生活动中心参加这次活动。"],
            ["祝好，"],
            ["李明"],
         ],
         sents=[
            ["Dear Sam,"],
            ["Regarding our club's repair workshop next Saturday, I would like to invite you to give a short bicycle repair demonstration.",
             "You have a knack for explaining what you are doing as you work."],
            ["Would you show beginners how to get a slipped bicycle chain back onto the gears?",
             "Several members have had to walk home because they did not know how to do it.",
             "Please let me know which tools to have ready and whether an outdoor space would suit you.",
             "We can provide a bicycle for the demonstration."],
            ["I hope you can join us at the student center."],
            ["Best wishes,"],
            ["Li Ming"],
         ]),

    dict(no=47, title='给校刊搭档的采访建议', en='interview suggestions for the newspaper partner',
         notes_zh='回复校刊搭档 Alex：推荐一位校园里工作被忽视的人，并给两个采访问题。',
         page=11, group='t1', sign='Best,', name='Li Ming', cn=[
            ["亲爱的 Alex："],
            ["关于你下一期的选题，我建议采访我们宿舍楼的夜班门卫刘师傅。",
             "他最可贵的地方，是在最安静的夜里也能察觉谁需要帮助。"],
            ["你可以先问：「午夜到早餐这段时间，楼里发生了哪些学生很少看到的事？」",
             "再问：「你能想起某个晚上，你一个小小的决定帮到了谁吗？」",
             "这些回答既能让你了解他的日常，也能为文章提供一个 memorable 的场景。"],
            ["我可以帮他问问什么时候方便见面。"],
            ["祝好，"],
            ["李明"],
         ],
         sents=[
            ["Dear Alex,"],
            ["Regarding your idea for the next issue, I suggest interviewing Mr. Liu, the night porter at our residence hall.",
             "What distinguishes him most is his ability to notice when someone needs help, even on the quietest night."],
            ["You might start by asking, \"What happens in the hall between midnight and breakfast that students seldom see?\"",
             "Then ask, \"Can you recall a night when a small decision you made helped someone?\"",
             "The answers should give you both a picture of his routine and a memorable scene for the article."],
            ["I can ask him when he would be free to meet."],
            ["Best,"],
            ["Li Ming"],
         ]),

    dict(no=48, title='英文校园地图纠错通知', en='notice on correcting the English campus map',
         notes_zh='国际学生办公室通知：请留学生报告英文校园地图错误，说明如何提交及需提供哪些信息。',
         page=12, group='t1', sign=None, name='International Student Office', cn=[
            ["通知"],
            ["2026 年 12 月 1 日"],
            ["为帮助新生熟悉校园，国际学生办公室正在修订英文校园地图。",
             "我们邀请留学生报告任何曾让他们走错路的信息。"],
            ["值得报告的错误包括：公交站标错街道、建筑沿用旧名、某扇门已不对行人开放。",
             "请在 12 月 8 日前使用学生门户上的地图反馈表。",
             "在截图中标出位置，描述你看到的情况，并建议正确的名称或位置。"],
            ["你的观察将帮助我们在下一版印制前校正地图。"],
            ["国际学生办公室"],
         ],
         sents=[
            ["Notice"],
            ["December 1, 2026"],
            ["To help newcomers find their way around campus, the International Student Office is revising the English campus map.",
             "We invite international students to report any details that have led them astray."],
            ["Errors worth reporting include a bus stop marked on the wrong street, a building listed under its former name or a gate that no longer opens to pedestrians.",
             "Please use the map feedback form on the student portal by December 8.",
             "Mark the spot on a screenshot, describe what you found there and suggest a corrected label or location."],
            ["Your observations will help us check the map before the next edition appears."],
            ["International Student Office"],
         ]),

    dict(no=49, title='回信介绍京剧', en='a brief introduction to Peking Opera',
         notes_zh='回复 Paul：简要介绍京剧的特色与文化价值。',
         page=13, group='t1', sign='Yours,', name='Li Ming', cn=[
            ["亲爱的 Paul："],
            ["关于你问的中国传统艺术，很高兴你选了京剧。",
             "它把唱、念、舞和武打集中在舞台上，而布景往往出奇地简单。"],
            ["演员可以用一支桨表现一段水上旅程。",
             "当他随着划桨的动作前倾、随波摆动时，观众仿佛看到了那条河。",
             "这些身段由一代代演员传下来，让一种共同的叙事方式得以延续。"],
            ["对你的课程，可以放一段这样的片段。",
             "我很想听听你的同学从中看到了什么。"],
            ["祝好，"],
            ["李明"],
         ],
         sents=[
            ["Dear Paul,"],
            ["Regarding your question about traditional Chinese art, I am glad you chose Peking Opera.",
             "It brings singing, speech, dance and martial arts together on a stage that can look surprisingly bare."],
            ["A performer can suggest a boat journey with a single oar.",
             "As the actor leans into each stroke and sways with the waves, the audience can picture the river.",
             "These gestures are taught from one generation of performers to the next, keeping a shared way of telling stories alive."],
            ["For your course, try showing a short clip of such a scene.",
             "I would love to hear what your classmates see in it."],
            ["Yours,"],
            ["Li Ming"],
         ]),

    dict(no=50, title='询问乡村志愿服务经历', en='asking about rural volunteering experience',
         notes_zh='得知 Jack 刚从乡村志愿服务归来：表达赞赏，并询问项目细节。',
         page=14, group='t1', sign='Best wishes,', name='Li Ming', cn=[
            ["亲爱的 Jack："],
            ["欢迎回来！",
             "听说你假期在一个乡村社区做志愿服务，我很受触动。",
             "你愿意把时间花在素不相识的人身上，这份心意让我敬佩。"],
            ["我很想知道这个项目实际是怎么运作的。",
             "是谁帮你们小组了解到居民真正需要什么，你自己承担了哪一部分工作？",
             "我还想知道，出发前你觉得自己本该先了解什么。",
             "你的经历能帮我准备明年夏天的类似项目。"],
            ["等你安顿好了，如果你能午餐时多讲讲，我将不胜感激。"],
            ["祝好，"],
            ["李明"],
         ],
         sents=[
            ["Dear Jack,"],
            ["Welcome home!",
             "I was impressed to hear that you spent your break volunteering in a rural community.",
             "I admire your willingness to devote that time to people you had never met."],
            ["I am curious about how the project worked in practice.",
             "Who helped your group find out what the residents wanted, and what part of the work did you take on?",
             "I would also like to know what you wish you had learned before you left.",
             "Your experience could help me prepare for a similar project next summer."],
            ["I would appreciate it if you could tell me more over lunch when you have settled back in."],
            ["Best wishes,"],
            ["Li Ming"],
         ]),
]

# ── 读源 ────────────────────────────────────────────────────────────────
with io.open(EN_FILE, encoding='utf-8') as f:
    ORIG = json.load(f)
with io.open(YATI_FILE, encoding='utf-8') as f:
    Y = json.load(f)
CN_SRC = io.open(CN_FILE, encoding='utf-8').read()
BUILD_SRC = io.open(BUILD_FILE, encoding='utf-8').read()
SWAP_SRC = io.open(SWAP_FILE, encoding='utf-8').read()

stat = {'en': 0, 'cn': 0, 'item': 0, 'build': 0, 'swap': 0}

# ── 1. 英文真源 ─────────────────────────────────────────────────────────
for it in ITEMS:
    no = str(it['no'])
    if no in ORIG:
        continue
    blocks = []
    for sents, cn in zip(it['sents'], it['cn']):
        assert len(sents) == len(cn), 'NO%s 段句数不符 %d/%d' % (no, len(sents), len(cn))
        blocks.append({'k': 'p', 'v': ' '.join(sents), 'sents': sents})
    ORIG[no] = {'title': it['title'], 'blocks': blocks}
    stat['en'] += 1

# ── 2. 中文真源 ─────────────────────────────────────────────────────────
CN_BLOCK = ''
for it in ITEMS:
    no = it['no']
    if re.search(r'^%d:\s*\[' % no, CN_SRC, re.M):
        continue
    lines = ['%d: [' % no]
    for seg in it['cn']:
        lines.append(' [')
        for s in seg:
            lines.append('  %s,' % json.dumps(s, ensure_ascii=False))
        lines.append(' ],')
    lines.append('],')
    CN_BLOCK += '\n' + '\n'.join(lines)
# 只把新条目插到 CN = { 的闭合 } 之前，不动文件头
missing_cn = [it for it in ITEMS if not re.search(r'^%d:\s*\[' % it['no'], CN_SRC, re.M)]
if missing_cn:
    _stripped = CN_SRC.rstrip()
    assert _stripped.endswith('}'), 'CN 文件结尾非 }'
    CN_SRC = _stripped[:-1].rstrip() + '\n' + CN_BLOCK + '\n}\n'
    stat['cn'] = len(missing_cn)

# ── 3. yati.json item 呈现字段 ──────────────────────────────────────────
item_by_no = {x['no']: x for g in Y['groups'] for x in g['items']}
for it in ITEMS:
    no = it['no']
    if no in item_by_no:
        continue
    item = {
        'no': no,
        'title': it['title'],
        'en': it['en'],
        'notes': [{'zh': it['notes_zh'], 'en': it['en']}],
        'img': 'data/yati/%d.jpg' % no,
        'blocks': [],
        'words': 0,
    }
    Y['groups'][0]['items'].append(item)  # 先塞 t0，build 会按分组重排
    stat['item'] += 1
if isinstance(Y.get('meta'), dict):
    Y['meta']['title'] = '作文押题 %d 篇' % len(item_by_no) + ('（+8 待重建）' if stat['item'] else '')

# ── 4. build 脚本分组 / 优先级 ──────────────────────────────────────────
NEW_NOS = [it['no'] for it in ITEMS]
SMALL_NEW = [it['no'] for it in ITEMS if it['group'] == 't1']
BIG_NEW = [n for n in NEW_NOS if n not in SMALL_NEW]
if '43' not in BUILD_SRC:
    # SMALL_NOS
    BUILD_SRC = BUILD_SRC.replace(
        "SMALL_NOS = {19, 20, 21, 22, 23, 24, 25, 26, 32, 39, 40, 41, 42}",
        "SMALL_NOS = {19, 20, 21, 22, 23, 24, 25, 26, 32, 39, 40, 41, 42, %s}" %
        ', '.join(map(str, SMALL_NEW)), 1)
    # TYPE_GROUPS
    BUILD_SRC = BUILD_SRC.replace(
        "('t0', '单图表',   [6, 7, 8, 9, 10, 31, 34, 35, 36, 37]),",
        "('t0', '单图表',   [6, 7, 8, 9, 10, 31, 34, 35, 36, 37, 43]),", 1)
    BUILD_SRC = BUILD_SRC.replace(
        "('t1', '小作文',   [19, 20, 21, 22, 23, 24, 25, 26, 32, 39, 40, 41, 42]),",
        "('t1', '小作文',   [19, 20, 21, 22, 23, 24, 25, 26, 32, 39, 40, 41, 42, %s])," %
        ', '.join(map(str, SMALL_NEW)), 1)
    BUILD_SRC = BUILD_SRC.replace(
        "('t3', '双图表',   [14, 15, 28, 38]),",
        "('t3', '双图表',   [14, 15, 28, 38, 44]),", 1)
    # LEVEL_ORDER：小作文补在 42 后，大作文补在最前（新预测优先级最高）
    BUILD_SRC = BUILD_SRC.replace(
        '    29, 27, 36, 34, 38, 31, 10, 6, 8, 37, 35,',
        '    43, 44, 29, 27, 36, 34, 38, 31, 10, 6, 8, 37, 35,', 1)
    BUILD_SRC = BUILD_SRC.replace(
        '    42,                     # 计划+征求意见（2024 真题结合型）',
        '    42,                     # 计划+征求意见（2024 真题结合型）\n'
        '    %s,             # 2027 预测小作文 6 篇' % ', '.join(map(str, SMALL_NEW)), 1)
    stat['build'] = 1

# ── 5. 替换句：只挂骨架句 ───────────────────────────────────────────────
SWAP_ADD = '''

    # ══════════ 2027 预测新题 NO43–NO50：只挂骨架句，血肉句不挂 ══════════
    43: [
        {'match': 'The bar chart above clearly illustrates the changes in the proportion',
         'tag': '第一段·图表引入',
         'tips': '同一段数据的另一种说法，不丢 2022–2025 时间范围',
         'alts': [
             {'en': 'The bar chart above clearly illustrates how the share of Chinese citizens meeting the national scientific standard changed between 2022 and 2025.',
              'cn': '上述柱状图清晰地展示了 2022 至 2025 年间达到国家科学素质标准的中国公民比例的变化。'},
         ]},
        {'match': 'Considering the evidence before making a choice is a habit worth developing.',
         'tag': '第三段·立场句',
         'tips': '换一种说法强调「先验证再决定」，不抢学校建议那句',
         'alts': [
             {'en': 'Checking the evidence before deciding is a habit worth building.',
              'cn': '做决定前核对证据，是值得养成的习惯。'},
         ]},
    ],
    44: [
        {'match': 'In my view, a useful first step would be to reserve some court time',
         'tag': '第三段·建议句',
         'tips': '两条都落在具体动作上，别写成空泛的「加强锻炼」',
         'alts': [
             {'en': 'In my view, a useful first step would be to open the courts between classes and lend gear at the door.',
              'cn': '在我看来，实用的第一步是课间开放场地，并在门口提供器材借用。'},
         ]},
    ],
    45: [
        {'match': 'Regarding the English menu in our cafeteria, I would like to suggest a change',
         'tag': '来意句',
         'tips': '同一目的的不同说法，都点明代表留学生',
         'alts': [
             {'en': 'This letter concerns the English menu in our cafeteria, and I would appreciate your thoughts on a small change.',
              'cn': '这封信是关于我校食堂英文菜单的，希望能就一处小改动听听您的意见。'},
         ]},
    ],
    46: [
        {'match': "Regarding our club's repair workshop next Saturday, I would like to invite you",
         'tag': '来意句',
         'tips': '邀请演示，别丢「下周六」这个时间',
         'alts': [
             {'en': 'Our club is holding a repair workshop next Saturday, and I would like to invite you to give a short demonstration.',
              'cn': '我们社团下周六有一场维修工作坊，我想邀请你做一次简短演示。'},
         ]},
    ],
    47: [
        {'match': 'Regarding your idea for the next issue, I suggest interviewing Mr. Liu',
         'tag': '来意句',
         'tips': '推荐采访对象，别丢「下一期」这个语境',
         'alts': [
             {'en': 'For your next issue, I would recommend interviewing Mr. Liu, the night porter at our residence hall.',
              'cn': '下一期我建议采访我们宿舍楼的夜班门卫刘师傅。'},
         ]},
    ],
    48: [
        {'match': 'To help newcomers find their way around campus, the International Student Office',
         'tag': '通知·来意句',
         'tips': '两种通知开头，都点明「修订地图」',
         'alts': [
             {'en': 'The International Student Office is updating its English campus map and invites international students to report errors.',
              'cn': '国际学生办公室正在更新英文校园地图，邀请留学生报告其中的错误。'},
         ]},
    ],
    49: [
        {'match': 'Regarding your question about traditional Chinese art, I am glad you chose Peking Opera.',
         'tag': '来意句',
         'tips': '回信介绍京剧，都呼应对方的问题',
         'alts': [
             {'en': 'I was delighted to receive your email about Peking Opera, which is a fine choice for your course.',
              'cn': '很高兴收到你关于京剧的邮件，这对你的课程来说是个很好的选择。'},
         ]},
    ],
    50: [
        {'match': 'I would appreciate it if you could tell me more over lunch',
         'tag': '收尾句',
         'tips': '两种约饭说法，都保持轻松语气',
         'alts': [
             {'en': 'Let me buy you lunch when you have time to talk.',
              'cn': '等你有空聊的时候，我请你吃午饭。'},
         ]},
    ],
'''
if '2027 预测新题 NO43' not in SWAP_SRC:
    SWAP_SRC = SWAP_SRC.rstrip()
    assert SWAP_SRC.endswith('}'), 'SWAPS 文件结尾非 }'
    SWAP_SRC = SWAP_SRC[:-1].rstrip() + '\n' + SWAP_ADD + '}\n'
    stat['swap'] = 1

# ── 写盘 / dry ──────────────────────────────────────────────────────────
def dump_json(path, obj):
    with io.open(path, 'w', encoding='utf-8', newline='') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write('\n')

print('统计:', stat)
if DRY:
    print('[dry] 未写盘')
    sys.exit(0)

dump_json(EN_FILE, ORIG)
io.open(CN_FILE, 'w', encoding='utf-8', newline='').write(CN_SRC)
dump_json(YATI_FILE, Y)
io.open(BUILD_FILE, 'w', encoding='utf-8', newline='').write(BUILD_SRC)
io.open(SWAP_FILE, 'w', encoding='utf-8', newline='').write(SWAP_SRC)
print('写盘完成；下一步：复制配图 43-50.jpg，跑 build_yati_template.py')
