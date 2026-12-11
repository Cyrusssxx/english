# -*- coding: utf-8 -*-
"""19 篇小作文押题范文第二段改成「动作句 + 效果句」（2026-12-11，用户「19 篇都改」）。

范式（与整信模板 p2_effect.py 一致）：
  · 三个固定衔接词 One point worth noting is that / Equally importantly, / Finally,
  · 每个衔接词后两句：动作句 + 效果句（复用现有高频效果，不造新词）
  · 单句 ≤22 词，整篇词数 85-140

分层（用户拍板三点）：
  A 标准书信 14 篇：idx=(1,3)，三要点全改成动作+效果，统一三衔接词
  B 段落异常 2 篇（22/23）：只改句子不动块结构；23 idx=(1,2) 主体 8 句压成 6 句
  C 通知 2 篇（48/25）：保持通知口径（The details can be listed as follows. / Beyond that），要点补效果
  D 纪要 1 篇（26）：保持 Minutes 格式，只优化段首和效果句

真源四处同步：
  tools/yati_orig_en.json（blocks[].sents + v）
  tools/yati_orig_cn.py（CN[no][block][sent]）
  tools/yati_swaps.py（改正文导致 match 前缀失效的篇目，同步首尾句前缀）
  pwa/data/yati.json（重跑 build_yati_template.py）

用法：python tools/rewrite_yati_p2_effect.py [--dry]
"""
import json, io, os, re, sys, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN = os.path.join(ROOT, 'tools', 'yati_orig_en.json')
CNF = os.path.join(ROOT, 'tools', 'yati_orig_cn.py')
SW = os.path.join(ROOT, 'tools', 'yati_swaps.py')
DRY = '--dry' in sys.argv


def w(s):
    return len([x for x in re.split(r'\s+', (s or '').strip()) if re.search(r'[A-Za-z0-9]', x)])


# idx = 正文块起止（含）。body 每项 = {'en': [...], 'cn': [...]}，只需写要改的主体块。
# 只列 P2 主体块；首段/尾段不动（原数据保留）。key=no，value=(block_idx, en_lines, cn_lines)
P2 = {
 # ---------------- A 标准书信 14 篇 ----------------
 39: (2, [
     'One point worth noting is that the English Corner meets every Thursday evening in the student center. Students discuss a chosen topic in small groups for about an hour.',
     'Equally importantly, this term we focus on everyday topics such as travel, food and campus life. Such topics let you practice naturally and build confidence.',
     'Finally, a short free talk by a visiting teacher is arranged at the end. Your presence would give us valuable guidance and make the evening memorable.',
 ], [
     '值得注意的一点是，英语角每周四晚上在学生活动中心举行。大家分组围绕选定话题讨论约一小时。',
     '同样重要的是，这学期我们聚焦旅行、饮食和校园生活等日常话题。这些话题能让你自然练习并建立信心。',
     '最后，结束时还安排了外教简短的自由交流。你的到来会给我们宝贵的指导，让这个夜晚更难忘。',
 ]),
 19: (2, [
     'One point worth noting is that the program offers the following activities. Each new student is paired with a senior student for advice on courses and campus life.',
     'Equally importantly, weekly meetings provide opportunities to discuss study methods and share experiences. These sessions help you settle in quickly.',
     'Finally, group activities help you make friends and become familiar with university services. You will feel at home from the very start.',
 ], [
     '值得注意的一点是，该项目提供以下活动。每位新生会配一名高年级同学，就课程和校园生活提供建议。',
     '同样重要的是，每周聚会提供讨论学习方法、交流经验的机会。这些活动能帮你快速适应。',
     '最后，团体活动帮你交朋友、熟悉学校各项服务。你会从一开始就感到宾至如归。',
 ]),
 49: (2, [
     'The details can be listed as follows. One point worth noting is that Peking Opera brings singing, speech, dance and martial arts together on one stage. This combination makes each performance vivid and layered.',
     'Equally importantly, a performer can suggest a boat journey with a single oar. Such gestures let the audience picture the river through imagination.',
     'Finally, these gestures are passed down from one generation to the next. A short clip of such a scene may help your course greatly.',
 ], [
     '具体情况如下。值得注意的一点是，京剧把唱、念、做、打集于一台。这种结合让每场演出生动而有层次。',
     '同样重要的是，演员仅用一支桨就能暗示行船。这样的身段让观众凭想象看到江水。',
     '最后，这些身段代代相传。一段这样的视频片段会对你的课程大有帮助。',
 ]),
 32: (2, [
     'One point worth noting is that you should make a simple daily plan and put the hardest task first. This stops assignments from piling up until late at night.',
     'Equally importantly, set a fixed time to stop work and keep it as strictly as a class. That leaves room for exercise and proper rest.',
     'Finally, break large assignments into small parts and finish one part each day. Steady progress beats a last-minute rush.',
 ], [
     '值得注意的一点是，你应制定简单的每日计划，把最难的任务放在首位。这能避免作业拖到深夜堆积。',
     '同样重要的是，设定固定的停止时间，并像上课一样严格遵守。这样才有时间锻炼和好好休息。',
     '最后，把大任务拆成小块，每天完成一块。稳步前进胜过临时突击。',
 ]),
 20: (2, [
     'One point worth noting is that I would highly recommend Chinese tea culture for its rich history. It offers far more than a simple drink.',
     'Equally importantly, you could explain how serving tea expresses hospitality. Sharing a personal story would make your talk warm and memorable.',
     'Finally, pictures of tea sets would make your speech more engaging. A short story about a family tea ceremony would make it even more vivid.',
 ], [
     '值得注意的一点是，我强烈推荐中国茶文化，因为它历史悠久。它提供的远不止一种饮品。',
     '同样重要的是，你可以讲讲敬茶如何表达好客。分享一个亲身故事会让你的演讲温暖而难忘。',
     '最后，茶具图片能让你的演讲更有吸引力。一个关于家庭茶礼的小故事会让它更加生动。',
 ]),
 21: (2, [
     'One point worth noting is that it is flexible and interactive, which makes it useful for independent study. You can learn at your own pace.',
     'Equally importantly, you could ask it to explain difficult concepts or generate practice questions. These uses deepen your understanding step by step.',
     'Finally, follow-up questions help you clarify points you do not understand. It is available at any time and adapts to your pace.',
 ], [
     '值得注意的一点是，它灵活且有互动性，因此适合自主学习。你可以按自己的节奏学习。',
     '同样重要的是，你可以让它解释难懂的概念或生成练习题。这些用途能逐步加深你的理解。',
     '最后，追问能帮你弄懂不明白的地方。它随时可用，并且适应你的节奏。',
 ]),
 45: (2, [
     'The details can be listed as follows. One point worth noting is that a classmate who dislikes mushrooms ordered "Buddha\'s Delight" without realizing it contained them. The name gave her no clue about the ingredients.',
     'Equally importantly, the lunch queue was too long for her to ask about the dish. A short ingredient list beside each English name would solve this.',
     'Finally, your staff could start with the daily specials and reuse the descriptions. Several international students who eat there regularly share this concern.',
 ], [
     '具体情况如下。值得注意的一点是，一位不喜欢蘑菇的同学点了“罗汉斋”，却不知道里面有蘑菇。菜名完全没有提示配料。',
     '同样重要的是，午餐队伍太长，她来不及询问这道菜。在每个英文名旁加一份简短配料表就能解决。',
     '最后，工作人员可以先从每日特色菜做起，并重复使用这些描述。几位常在那里吃饭的留学生也有同样的顾虑。',
 ]),
 47: (2, [
     'The details can be listed as follows. One point worth noting is that what distinguishes him most is his ability to notice when someone needs help. He notices it even on the quietest night shift.',
     'Equally importantly, you might start by asking what happens in the hall between midnight and breakfast. This opens the conversation naturally.',
     'Finally, then ask whether he recalls a night when a small decision helped someone. His answer will give your interview real depth.',
 ], [
     '具体情况如下。值得注意的一点是，他最出众的是能察觉别人何时需要帮助。即便在最安静的夜班，他也能注意到。',
     '同样重要的是，你可以先问午夜到早餐之间大厅里发生了什么。这能自然地开启对话。',
     '最后，再问他是否记得某个小小的决定帮助了别人的夜晚。他的回答会让你的采访更有深度。',
 ]),
 41: (2, [
     'The details can be listed as follows. One point worth noting is that my talk focuses on traditional Chinese tea culture and its social meaning.',
     'Equally importantly, it starts with a brief introduction to the main kinds of tea. It then covers how tea is served to guests in daily life.',
     'Finally, a short tea-making demonstration closes the session. The whole talk lasts about twenty minutes, with time for questions.',
 ], [
     '具体情况如下。值得注意的一点是，我的演讲聚焦中国茶文化及其社会意义。',
     '同样重要的是，演讲先简要介绍主要的茶类。接着讲日常生活中如何以茶待客。',
     '最后，以简短的泡茶演示收尾。整场演讲约二十分钟，并留出提问时间。',
 ]),
 46: (2, [
     'The details can be listed as follows. You have a knack for explaining what you are doing as you work. beginners would learn a great deal from your demonstration.',
     'Equally importantly, would you show beginners how to get a slipped bicycle chain back onto the gears? Several members have had to walk home because they did not know how.',
     'Finally, please let me know which tools to have ready and whether an outdoor space would suit you. We can provide a bicycle for the demonstration.',
 ], [
     '具体情况如下。你很擅长边做边讲解。新手会从你的演示中学到很多。',
     '同样重要的是，你能否向新手演示如何把脱落的自行车链条装回齿轮？几位会员因为不会，只能步行回家。',
     '最后，请告诉我需要准备哪些工具，以及户外场地是否适合你。我们可以提供一辆自行车用于演示。',
 ]),
 42: (2, [
     'One point worth noting is that the time and place work well for me. The city park is easy to reach from campus, and nine in the morning suits me fine.',
     'Equally importantly, a short picnic afterwards sounds enjoyable. I will bring a favorite dish so that everyone can share it.',
     'Finally, we should bring water and wear comfortable shoes, since the walk may take a while. Meeting at the park gate would keep everyone from getting lost.',
 ], [
     '值得注意的一点是，时间和地点对我都很合适。城市公园从校园很容易到达，上午九点也很合适。',
     '同样重要的是，之后的小野餐听起来很愉快。我会带一道拿手菜，让大家一起分享。',
     '最后，我们该带水、穿舒适的鞋，因为步行可能较久。在公园门口集合能避免有人迷路。',
 ]),
 50: (2, [
     'The details can be listed as follows. I admire your willingness to devote that time to people you had never met. Such generosity sets a fine example.',
     'Equally importantly, who helped your group find out what the residents wanted? Your own part in the work would be valuable to hear about.',
     'Finally, what do you wish you had learned before you left? Your experience could help me prepare for a similar project next summer.',
 ], [
     '具体情况如下。我很敬佩你愿意把时间献给素不相识的人。这样的慷慨树立了很好的榜样。',
     '同样重要的是，是谁帮你们小组了解到居民真正的需求？你自己在工作中承担的部分值得听听。',
     '最后，出发前你觉得自己本该先了解什么？你的经历能帮我准备明年夏天的类似项目。',
 ]),
 40: (2, [
     'One point worth noting is that many seats have been taken by bags and books left overnight. As a result, students who arrive early still find no place to sit.',
     'Equally importantly, this habit wastes public space and causes arguments among readers. Clear rules posted near the entrance would help.',
     'Finally, unattended items could then be removed after a fixed period of time. A simple notice system would also help everyone share the room fairly.',
 ], [
     '值得注意的一点是，许多座位被过夜留下的书包和书本占用。结果，早到的同学仍然找不到座位。',
     '同样重要的是，这种做法浪费公共空间，还引发读者间的争执。在入口附近张贴明确规定会有帮助。',
     '最后，无人看管的物品可在固定时间后移走。一个简单的告示制度也能帮助大家公平使用阅览室。',
 ]),
 24: (2, [
     'One point worth noting is that I believe I am well qualified for this position. My good command of English allows me to communicate with international visitors.',
     'Equally importantly, I have helped organize cultural activities on campus. This experience has taught me how to work with people from different backgrounds.',
     'Finally, I am patient, responsible and enthusiastic about promoting mutual understanding. These qualities suit the demands of this role well.',
 ], [
     '值得注意的一点是，我认为自己完全胜任这个职位。我良好的英语能力使我能与国际访客交流。',
     '同样重要的是，我曾协助组织校园文化活动。这段经历让我懂得如何与不同背景的人合作。',
     '最后，我有耐心、有责任心，并热衷于促进相互理解。这些特质很符合这个岗位的要求。',
 ]),
 # ---------------- B 段落异常 2 篇：只改句子不动块 ----------------
 22: (1, [  # 道歉信：B1 主体 6 句已是动作+效果雏形，补强为完整两句
     'It is with great regret that I write to apologize for being unable to pick you up at the airport. I have just learned that I have a compulsory examination that morning.',
     'Equally importantly, to make sure your arrival goes smoothly, I have asked my roommate to meet you. He will wait at the arrivals exit with a sign bearing your name and take you to your hotel.',
     'Finally, I will send you his phone number and confirm your flight details. You could then contact him as soon as you arrive.',
 ], [
     '很遗憾，我写信是想为无法去机场接你道歉。我刚得知那天上午有一场必修考试。',
     '同样重要的是，为确保你顺利到达，我已请室友去接你。他会在到达出口举着写有你名字的牌子等候，并送你到酒店。',
     '最后，我会把他的号码发给你并确认你的航班信息。你一到就可以联系他。',
 ]),
 23: (2, [  # 感谢信：B2 主体 8 句（含尾段2句），三要点改动作+效果，尾段句保留
     'One point worth noting is that your advice on my research and your help with library resources were invaluable. Without your generous help, I could not have had such a wonderful experience.',
     'Equally importantly, I learned a great deal from our discussions about different cultures. Your guidance has given me confidence in my future studies.',
     'Finally, I wonder if you could visit China during your next holiday. I would be glad to show you some historical sites and introduce you to local traditions.',
     'I am looking forward to hearing from you soon. Thank you again for your support.',
 ], [
     '值得注意的一点是，你对我研究的建议和在图书馆资源方面的帮助极为宝贵。若没有你的慷慨相助，我不可能有如此美好的经历。',
     '同样重要的是，我从我们关于不同文化的讨论中学到很多。你的指导让我对今后的学习更有信心。',
     '最后，不知你下次假期能否来中国。我很乐意带你看看一些历史遗迹，并介绍当地传统。',
     '期待很快收到你的回信。再次感谢你的支持。',
 ]),
 # ---------------- C 通知 2 篇：保持通知口径，给要点补效果 ----------------
 48: (3, [  # 通知：B3 主体 5 句，保持 The details... / Beyond that 口径
     'The details can be listed as follows. Report a bus stop marked on the wrong street or a building under its former name. Such mistakes often mislead newcomers.',
     'A gate that no longer opens to pedestrians should also be pointed out. Your report will save others a wasted trip.',
     'Beyond that, please use the map feedback form by December 8. Mark the spot on a screenshot and suggest a corrected label or location.',
 ], [
     '具体情况如下。请报告标错街道的公交站或沿用旧名的建筑。这类错误常让新生走错路。',
     '已不对行人开放的门也应指出。你的报告能让别人少跑冤枉路。',
     '除此之外，请在 12 月 8 日前使用地图反馈表。在截图中标出位置，并建议正确的名称或地点。',
 ]),
 25: (3, [  # 招募通知：B3 主体 5 句，保持 One point/Beyond that/Finally 口径
     'One point worth noting is that applicants ought to be interested in local culture and communicate well. These qualities help volunteers guide visitors with confidence.',
     'Beyond that, selected volunteers will guide visitors, introduce cultural attractions and assist at events. The work is varied and never dull.',
     'Finally, volunteers will work from 9 a.m. to noon every Saturday in December. Applications from first-year students are also welcome.',
     'Training will be provided before the first shift so that everyone feels prepared.',
 ], [
     '值得注意的一点是，申请者应对当地文化有兴趣、善于沟通。这些特质能帮助志愿者自信地引导访客。',
     '除此之外，入选志愿者将引导访客、介绍文化景点并协助活动。工作内容多样，不会枯燥。',
     '最后，志愿者将在 12 月每周六上午 9 点至中午工作。也欢迎大一学生申请。',
     '首次值班前会提供培训，让每个人都有充分准备。',
 ]),
 # ---------------- D 纪要 1 篇：保持 Minutes 格式，给要点补效果 ----------------
 26: (6, [  # B6 主体 3 句，保持纪要陈述口径
     'The meeting aimed to discuss food waste and find practical solutions. Members shared examples from their dining habits.',
     'One point worth noting is that participants identified oversized portions and needless purchases as the main causes. Naming them made the discussion focused.',
     'Everyone agreed that smaller portions should be served in the canteen. This simple change could cut waste at its source.',
 ], [
     '会议旨在讨论日常生活中的食物浪费并寻找可行的解决办法。成员们分享了自己用餐习惯中的例子。',
     '值得注意的一点是，与会者认为份量过大和不必要的购买是主要原因。明确了原因，讨论就更聚焦。',
     '大家一致认为食堂应提供小份菜品。这一简单改变能从源头减少浪费。',
 ]),
}


def main():
    with io.open(EN, encoding='utf-8') as f:
        ORIG = json.load(f)
    spec = importlib.util.spec_from_file_location('c', CNF)
    CNM = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(CNM)
    CN = CNM.CN
    with io.open(SW, encoding='utf-8') as f:
        sw_src = f.read()

    errs = []
    for no, (bi, ens, cns) in sorted(P2.items()):
        e = ORIG[str(no)]
        if len(ens) != len(cns):
            errs.append('NO%d en/cn 句数不符' % no)
            continue
        for s in ens:
            # 一行内有两句（动作. 效果.），按句子边界拆开逐句校验
            for sent in re.split(r'(?<=[.!?])\s+', s):
                if w(sent) > 22:
                    errs.append('NO%d 单句超22词(%d): %s' % (no, w(sent), sent[:60]))
        n = w(' '.join(s for b in e['blocks'] for s in b['sents']))
        # 用新主体替换后重算
        newn = n - w(' '.join(e['blocks'][bi]['sents'])) + w(' '.join(ens))
        if not (85 <= newn <= 140):
            errs.append('NO%d 词数 %d 越界' % (no, newn))
        print('  NO%-2s B%d  %d句  全篇%3d→%3d词' % (no, bi, len(ens), n, newn))
    if errs:
        for x in errs:
            print('  FAIL ' + x)
        raise SystemExit('预检未通过')
    if DRY:
        print('DRY-RUN 预检通过，未写盘（%d 篇）' % len(P2))
        return

    for no, (bi, ens, cns) in sorted(P2.items()):
        e = ORIG[str(no)]
        e['blocks'][bi]['sents'] = list(ens)
        CN[no][bi] = list(cns)
        e['blocks'][bi]['v'] = ' '.join(ens)

    # 断言全量
    for no_s, e in ORIG.items():
        no = int(no_s)
        if len(CN[no]) != len(e['blocks']):
            raise SystemExit('NO%d 块数不符' % no)
        for bi, b in enumerate(e['blocks']):
            if len(CN[no][bi]) != len(b['sents']):
                raise SystemExit('NO%d B%d 句数不符' % (no, bi))
            for s in b['sents']:
                if not s.strip():
                    raise SystemExit('NO%d B%d 空句' % (no, bi))

    with io.open(EN, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(ORIG, ensure_ascii=False, indent=1) + '\n')
    with io.open(CNF, 'w', encoding='utf-8', newline='\n') as f:
        f.write('# -*- coding: utf-8 -*-\n"""押题范文逐句中文译文（真源之一）。\n\n')
        f.write('对应 tools/yati_orig_en.json 的分句骨架：CN[no][block_idx][sent_idx] = 中文。\n')
        f.write('逐句中文供「点句看译文 / 整篇中文对照」使用。\n')
        f.write('中文要求：准确、完整、自然，不夹英文，不残留占位符。\n"""\n\nCN = {\n')
        for no in sorted(CN):
            f.write(' %d: [\n' % no)
            for b in CN[no]:
                f.write('  [\n')
                for sent in b:
                    f.write('   %s,\n' % json.dumps(sent, ensure_ascii=False))
                f.write('  ],\n')
            f.write(' ],\n')
        f.write('}\n')
    # swap：4 条 match 指向被改写的主体句，需同步前缀（幂等：旧前缀存在才换）
    # 注：一行两句时 startswith 匹配整行开头，故 NO23/39 用整行首句作前缀
    SWAP_FIX = [
        ("'match': 'Without your generous help, I would not have had such a wonderful experience'",
         "'match': 'One point worth noting is that your advice on my research and your help with library'"),
        ("'match': 'Without your generous help, I could not have had such a wonderful experience'",
         "'match': 'One point worth noting is that your advice on my research and your help with library'"),
        ("'match': 'Your presence would give us valuable guidance and make the evening more memorable'",
         "'match': 'Finally, a short free talk by a visiting teacher is arranged at the end'"),
        ("'match': 'Your presence would give us valuable guidance and make the evening memorable'",
         "'match': 'Finally, a short free talk by a visiting teacher is arranged at the end'"),
        ("'match': 'I sincerely hope that clear rules can be posted near the entrance'",
         "'match': 'Finally, unattended items could then be removed after a fixed period of time'"),
        ("'match': 'As for suggestions, we ought to bring water and wear comfortable shoes'",
         "'match': 'Finally, we should bring water and wear comfortable shoes'"),
    ]
    for old, new in SWAP_FIX:
        if old in sw_src and old != new:
            sw_src = sw_src.replace(old, new, 1)
    # NO40 的「提出建议」alts 语义从「张贴规定」改为「清理无人物品」，与新 match 对齐
    if "'match': 'Finally, unattended items could then be removed after a fixed period of time'" in sw_src:
        sw_src = sw_src.replace(
            "'en': 'I hope that clear rules can be put up where everyone can see them.',\n"
            "          'cn': '我希望能把明确的规定张贴在大家都能看到的地方。'},",
            "'en': 'Clearly marked rules near the entrance would also help to share seats fairly.',\n"
            "          'cn': '入口处张贴明确的规定，也有助于公平使用座位。'},", 1)
        sw_src = sw_src.replace(
            "'en': 'It would be helpful if clear rules were posted at the entrance.',\n"
            "          'cn': '如果在入口处张贴明确规定，会很有帮助。'},",
            "'en': 'It would be helpful if unattended items were cleared after a set time.',\n"
            "          'cn': '若在固定时间后清理无人看管的物品，会很有帮助。'},", 1)
    with io.open(SW, 'w', encoding='utf-8', newline='\n') as f:
        f.write(sw_src)
    print('OK 已改 %d 篇主体，en/cn/swap 写盘' % len(P2))


if __name__ == '__main__':
    main()
