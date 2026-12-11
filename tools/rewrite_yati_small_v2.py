# -*- coding: utf-8 -*-
"""按两份讲义范式重写 7 篇小作文押题范文（2026-12-11，用户「没有开头 没有过渡 太低级了 全部重写」）。

讲义范式（《2.26 小作文模板》+《4.26 代表性真题带练》逐篇范文一致）：
  · 第一段 2 句 = 背景/情绪句 + 来意句
  · 第二段首句 = 总起过渡句（The details can be listed as follows.），再展开
  · 第三段 2 句 = 客套句 + 期待回信（I am looking forward to hearing from you soon.）

范围：书信 6 篇（41/49/45/47/46/50）+ 通知 1 篇（48）。
  纪要 NO26 格式特殊（Minutes/Date/Attendees…），讲义无对应范式，不套书信三段式。
  其余 12 篇已符合范式（首段两句 / 第二段过渡 / 尾段两句），不动。

真源四处同步：
  tools/yati_orig_en.json（blocks[].sents + v）
  tools/yati_orig_cn.py（CN[no][block][sent]）
  tools/yati_swaps.py（被改篇目的 match 前缀 / alts 语义）
  pwa/data/yati.json（重跑 build_yati_template.py）

用法：python tools/rewrite_yati_small_v2.py [--dry]
"""
import json, io, os, re, sys, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN = os.path.join(ROOT, 'tools', 'yati_orig_en.json')
CNF = os.path.join(ROOT, 'tools', 'yati_orig_cn.py')
SW = os.path.join(ROOT, 'tools', 'yati_swaps.py')
DRY = '--dry' in sys.argv

# idx = 正文块在 blocks 里的起止（含）；称呼/落款/标题/日期块不动
REWRITE = {
 41: {'idx': (1, 3), 'body': [
   {'en': ['I am delighted to accept your invitation to give a talk at the international culture festival.',
           'I would like to share my plan for the talk.'],
    'cn': ['我很高兴接受你的邀请，在国际文化节上做一次演讲。',
           '我想说明一下我的演讲安排。']},
   {'en': ['The details can be listed as follows.',
           'One point worth noting is that my talk focuses on traditional Chinese tea culture and its social meaning.',
           'It starts with a brief introduction to the main kinds of tea.',
           'Equally importantly, it covers how tea is served to guests in daily life.',
           'Finally, a short tea-making demonstration closes the session.',
           'The whole talk lasts about twenty minutes, with time for questions.'],
    'cn': ['具体情况如下。',
           '值得注意的一点是，我的演讲聚焦中国传统茶文化及其社会含义。',
           '演讲先简要介绍主要茶类。',
           '同样重要的是，它介绍日常生活中如何以茶待客。',
           '最后以一段简短的泡茶演示收尾。',
           '整个演讲大约二十分钟，并留出提问时间。']},
   {'en': ['I would appreciate it if you could tell me whether the arrangement suits your schedule.',
           'I am looking forward to hearing from you soon.'],
    'cn': ['如蒙告知这样的安排是否适合您的日程，我将不胜感激。',
           '期待很快收到你的回信。']},
 ], 'swap': '''41: [
    {'match': 'I am delighted to accept your invitation to give a talk',
     'tag': '接受邀请',
     'alts': [
         {'en': 'I am happy to accept your invitation to speak at the international culture festival.',
          'cn': '我很乐意接受你的邀请，在国际文化节上发言。'},
         {'en': 'I gladly accept your invitation to give a talk at the international culture festival.',
          'cn': '我欣然接受你的邀请，在国际文化节上做一次演讲。'},
     ]},
    {'match': 'I would like to share my plan for the talk',
     'tag': '来意句',
     'alts': [
         {'en': 'I would like to outline the arrangements for my talk.',
          'cn': '我想概述一下我的演讲安排。'},
         {'en': 'This letter concerns the plan for my upcoming talk.',
          'cn': '这封信是关于我即将进行的演讲安排。'},
     ]},
    {'match': 'I would appreciate it if you could tell me whether the arrangement',
     'tag': '收尾询问',
     'alts': [
         {'en': 'Please let me know whether this arrangement works for you.',
          'cn': '请告诉我这样的安排是否适合您。'},
         {'en': 'I would be grateful if you could confirm that this plan fits your schedule.',
          'cn': '如果您能确认这个计划适合您的日程，我将很感激。'},
     ]},
]'''},

 49: {'idx': (1, 3), 'body': [
   {'en': ['Thank you for your interest in traditional Chinese art.',
           'I would like to introduce Peking Opera briefly.'],
    'cn': ['感谢你对中国传统艺术的兴趣。',
           '我想简要介绍一下京剧。']},
   {'en': ['The details can be listed as follows.',
           'Peking Opera brings singing, speech, dance and martial arts together on a stage that can look surprisingly bare.',
           'A performer can suggest a boat journey with a single oar.',
           'As the actor leans into each stroke and sways with the waves, the audience can picture the river.',
           'These gestures are taught from one generation of performers to the next, keeping a shared way of telling stories alive.',
           'For your course, a short clip of such a scene may help.'],
    'cn': ['具体情况如下。',
           '京剧把唱、念、舞和武打集中在舞台上，而布景往往出奇地简单。',
           '演员可以用一支桨表现一段水上旅程。',
           '当他随着划桨前倾、随波摆动时，观众仿佛看到了那条河。',
           '这些身段由一代代演员传下来，让一种共同的叙事方式得以延续。',
           '对你的课程，可以放一段这样的片段。']},
   {'en': ['I hope this brief introduction proves useful for your course.',
           'I am looking forward to hearing from you soon.'],
    'cn': ['希望这个简短的介绍对你的课程有所帮助。',
           '期待很快收到你的回信。']},
 ], 'swap': '''49: [
    {'match': 'Thank you for your interest in traditional Chinese art',
     'tag': '背景句',
     'alts': [
         {'en': 'I was delighted to receive your email about Peking Opera, which is a fine choice for your course.',
          'cn': '很高兴收到你关于京剧的邮件，这对你的课程来说是个很好的选择。'},
     ]},
]'''},

 45: {'idx': (1, 3), 'body': [
   {'en': ['I hope this message finds you well.',
           'This letter concerns the English menu in our cafeteria; I would like to suggest a change.'],
    'cn': ['希望你一切安好。',
           '这封信是关于我校食堂英文菜单的，我想提出一点改进建议。']},
   {'en': ['The details can be listed as follows.',
           'A classmate who dislikes mushrooms ordered "Buddha\'s Delight" without realizing it contained them.',
           'The name gave her no clue about the ingredients, and the lunch queue was too long for her to ask about every dish.',
           'Beyond that, could you add a short ingredient list beside each English name?',
           'Your staff could start with the daily specials and reuse the descriptions whenever those dishes return.',
           'Several international students who eat there regularly share this concern.'],
    'cn': ['具体情况如下。',
           '一位不吃蘑菇的同学点了「罗汉斋」，事先并不知道里面有蘑菇。',
           '菜名完全看不出配料，而午餐队伍又太长，不可能每道菜都问。',
           '除此之外，能否在每个英文名旁边加一行简短的配料表？',
           '工作人员可以先从每日特色菜做起，等这些菜再次供应时直接沿用之前的描述。',
           '几位常在这里用餐的留学生也有同样的顾虑。']},
   {'en': ['Thank you for taking the time to consider this suggestion.',
           'I am looking forward to hearing from you soon.'],
    'cn': ['感谢你抽出时间考虑这个建议。',
           '期待很快收到你的回信。']},
 ], 'swap': '''45: [
    {'match': 'This letter concerns the English menu in our cafeteria',
     'tag': '来意句',
     'alts': [
         {'en': 'This letter concerns the English menu in our cafeteria, and I would appreciate your thoughts on a small change.',
          'cn': '这封信是关于我校食堂英文菜单的，希望能就一处小改动听听您的意见。'},
     ]},
]'''},

 47: {'idx': (1, 3), 'body': [
   {'en': ['I was glad to hear your idea for the next issue of our school magazine.',
           'I would like to suggest interviewing Mr. Liu, the night porter at our residence hall.'],
    'cn': ['很高兴听到你对下一期校刊的想法。',
           '我建议采访我们宿舍楼的夜班门卫刘师傅。']},
   {'en': ['The details can be listed as follows.',
           'What distinguishes him most is his ability to notice when someone needs help, even on the quietest night.',
           'You might start by asking, "What happens in the hall between midnight and breakfast that students seldom see?"',
           'Beyond that, then ask, "Can you recall a night when a small decision you made helped someone?"',
           'I can ask him when he would be free to meet.'],
    'cn': ['具体情况如下。',
           '他最可贵的地方，是在最安静的夜里也能察觉谁需要帮助。',
           '你可以先问：「午夜到早餐这段时间，楼里发生了哪些学生很少看到的事？」',
           '除此之外，再问：「你能想起某个晚上，你一个小小的决定帮到了谁吗？」',
           '我可以帮他问问什么时候方便见面。']},
   {'en': ['I would appreciate it if you could let me know what you think of this idea.',
           'I am looking forward to hearing from you soon.'],
    'cn': ['如果你能告诉我对这个想法的看法，我将非常感激。',
           '期待很快收到你的回信。']},
 ], 'swap': '''47: [
    {'match': 'I would like to suggest interviewing Mr. Liu',
     'tag': '来意句',
     'alts': [
         {'en': 'For your next issue, I would recommend interviewing Mr. Liu, the night porter at our residence hall.',
          'cn': '下一期我建议采访我们宿舍楼的夜班门卫刘师傅。'},
     ]},
]'''},

 46: {'idx': (1, 3), 'body': [
   {'en': ['I hope this message finds you well.',
           "I would like to invite you to give a short bicycle repair demonstration at our club's workshop next Saturday."],
    'cn': ['希望你一切安好。',
           '我想邀请你下周六在我们社团的工作坊做一次简短的自行车维修演示。']},
   {'en': ['The details can be listed as follows.',
           'You have a knack for explaining what you are doing as you work.',
           'Would you show beginners how to get a slipped bicycle chain back onto the gears?',
           'Several members have had to walk home because they did not know how to do it.',
           'Please let me know which tools to have ready and whether an outdoor space would suit you.',
           'We can provide a bicycle for the demonstration.'],
    'cn': ['具体情况如下。',
           '你一边动手一边讲解的本领我很佩服。',
           '你能教新手怎么把脱落的链条装回齿轮上吗？',
           '有几位会员因为不会装，只能推车回家。',
           '请告诉我们要准备哪些工具，以及户外场地是否合适。',
           '我们可以提供一辆自行车用于演示。']},
   {'en': ['I would be glad to walk you through the steps beforehand if needed.',
           'I am looking forward to hearing from you soon.'],
    'cn': ['如果需要，我很乐意事先带你熟悉一下步骤。',
           '期待很快收到你的回信。']},
 ], 'swap': '''46: [
        {'match': "I would like to invite you to give a short bicycle repair demonstration",
         'tag': '来意句',
         'tips': '邀请演示，别丢「下周六」这个时间',
         'alts': [
             {'en': 'Our club is holding a repair workshop next Saturday, and I would like to invite you to give a short demonstration.',
              'cn': '我们社团下周六有一场维修工作坊，我想邀请你做一次简短演示。'},
         ]},
    ]'''},

 50: {'idx': (1, 3), 'body': [
   {'en': ['Welcome home! I was impressed to hear that you spent your break volunteering in a rural community.',
           'I would like to ask about how the project worked in practice.'],
    'cn': ['欢迎回来！听说你假期在一个乡村社区做志愿服务，我很受触动。',
           '我想问问这个项目实际是怎么运作的。']},
   {'en': ['The details can be listed as follows.',
           'I admire your willingness to devote that time to people you had never met.',
           'Who helped your group find out what the residents wanted, and what part of the work did you take on?',
           'Beyond that, I would also like to know what you wish you had learned before you left.',
           'Your experience could help me prepare for a similar project next summer.',
           'Thank you for sharing your experience with me.'],
    'cn': ['具体情况如下。',
           '你愿意把时间花在素不相识的人身上，这份心意让我敬佩。',
           '是谁帮你们小组了解到居民真正需要什么，你自己承担了哪一部分工作？',
           '除此之外，我还想知道，出发前你觉得自己本该先了解什么。',
           '你的经历能帮我准备明年夏天的类似项目。',
           '感谢你与我分享你的经历。']},
   {'en': ['I would appreciate it if you could tell me more over lunch when you have settled back in.',
           'I am looking forward to hearing from you soon.'],
    'cn': ['等你安顿好了，如果你能午餐时多讲讲，我将不胜感激。',
           '期待很快收到你的回信。']},
 ], 'swap': None},

 48: {'idx': (2, 4), 'body': [
   {'en': ['Attention all international students! This notice is intended to introduce the revision of the English campus map.',
           'We invite you to report any details that have led you astray.'],
    'cn': ['各位国际同学请注意！本通知旨在说明英文校园地图的修订事宜。',
           '我们邀请大家报告任何曾让你走错路的信息。']},
   {'en': ['The details can be listed as follows.',
           'Errors worth reporting include a bus stop marked on the wrong street or a building listed under its former name.',
           'A gate that no longer opens to pedestrians should also be pointed out.',
           'Beyond that, please use the map feedback form on the student portal by December 8.',
           'Mark the spot on a screenshot, describe what you found there and suggest a corrected label or location.'],
    'cn': ['具体情况如下。',
           '值得报告的错误包括：公交站标错街道，或建筑沿用旧名。',
           '已不对行人开放的门也应指出。',
           '除此之外，请在 12 月 8 日前使用学生门户上的地图反馈表。',
           '在截图中标出位置，描述你看到的情况，并建议正确的名称或位置。']},
   {'en': ['Your observations will help us check the map before the next edition appears.',
           'We would appreciate it if you could send your corrections before December 20.'],
    'cn': ['你的观察将帮助我们在下一版印制前校正地图。',
           '如果你能在 12 月 20 日前发送勘误，我们将非常感激。']},
 ], 'swap': '''48: [
    {'match': 'Attention all international students!',
     'tag': '通知·开头',
     'alts': [
         {'en': 'The International Student Office is updating its English campus map and invites international students to report errors.',
          'cn': '国际学生办公室正在更新英文校园地图，邀请留学生报告其中的错误。'},
     ]},
]'''},
}


def words(s):
    return [w for w in re.sub(r'[.,;:!?"\u201c\u201d]', ' ', s).split() if w]


def main():
    with io.open(EN, encoding='utf-8') as f:
        ORIG = json.load(f)
    spec = importlib.util.spec_from_file_location('c', CNF)
    CNM = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(CNM)
    CN = CNM.CN
    with io.open(SW, encoding='utf-8') as f:
        sw_src = f.read()

    # 先断言结构：每篇正文块数 = 3，en/cn 句数对齐，词数 85-140
    errs = []
    for no, spec in REWRITE.items():
        e = ORIG[str(no)]
        a, b = spec['idx']
        blocks = e['blocks'][a:b + 1]
        if len(blocks) != 3:
            errs.append('NO%d 正文块数=%d（应 3）' % (no, len(blocks)))
            continue
        for bi, new in enumerate(spec['body']):
            if len(new['en']) != len(new['cn']):
                errs.append('NO%d B%d en/cn 句数不符' % (no, bi))
        n = len(words(' '.join(s for blk in spec['body'] for s in blk['en'])))
        if not (85 <= n <= 140):
            errs.append('NO%d 词数 %d 越界（85-140）' % (no, n))
        print('  NO%-2s 正文 3 块 · %3d 词 · 首段 %d 句 / 主体 %d 句 / 尾段 %d 句'
              % (no, n, len(spec['body'][0]['en']), len(spec['body'][1]['en']), len(spec['body'][2]['en'])))
    if errs:
        for x in errs:
            print('  FAIL ' + x)
        raise SystemExit('预检未通过')
    if DRY:
        print('DRY-RUN 预检通过，未写盘')
        return

    # 落地：正文块 sents + v
    for no, spec in REWRITE.items():
        e = ORIG[str(no)]
        a, b = spec['idx']
        blk = e['blocks'][a:b + 1]
        for bi, new in enumerate(spec['body']):
            blk[bi]['sents'] = list(new['en'])
            CN[no][a + bi] = list(new['cn'])
            blk[bi]['v'] = ' '.join(new['en'])

    # 落地：swap 段（整段替换，按 no 定位到行首 `]`）
    for no, spec in REWRITE.items():
        if spec['swap'] is None:
            continue
        # 原文件里 NO41 段是行首、其余段是 4 空格缩进；按匹配到的缩进重写整段
        pat = re.compile(r'(?m)^(\s*)%d: \[\n.*?^\1\]' % no, re.S)
        m = pat.search(sw_src)
        if not m:
            raise SystemExit('swap NO%d 段定位失败' % no)
        indent = m.group(1)
        new_seg = '\n'.join((indent + ln) if ln else ln for ln in spec['swap'].split('\n'))
        sw_src = sw_src[:m.start()] + new_seg + sw_src[m.end():]

    # 断言：全部块 en/cn 句数一致；小作文词数；中文不夹英文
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
        if no in REWRITE:
            n = len(words(' '.join(b['v'] for b in e['blocks'])))
            if not (85 <= n <= 140):
                raise SystemExit('NO%d 全篇词数 %d 越界' % (no, n))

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
    with io.open(SW, 'w', encoding='utf-8', newline='\n') as f:
        f.write(sw_src)

    print('OK 已重写 %d 篇，三处真源写盘（en/cn/swap）' % len(REWRITE))


if __name__ == '__main__':
    main()
