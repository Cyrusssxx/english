#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把讲义「小作文第二段 50 个高频句」按项目口径改写并落到 small_writing.json。

来源：4.27 小作文讲义（Po 12–18）50 句，用户 2026-12-14 要求「按适合我的方法改写，
并把页面上的 24 句必背删掉替换成这个」。
改写口径：统一占位符（{{topic}} {{place}} {{time}} {{time1}} {{time2}} {{theme}}
{{session}} {{audience}} {{field}} {{quality}} {{gain}} {{subject}} …）、去中式
commencing/convened 一类书面腔、单句尽量 ≤20 词、中文中性直译不夹英文。
分组沿用讲义 9 个小标题，脚本幂等（每次整块覆盖 sentence50）。
"""
import io
import json

PATH = 'pwa/data/small_writing.json'

G = [
    ('活动的基本信息', 1, [
        ('{{topic}} will be held at {{place}} at {{time1}} on {{time}}.',
         '{{topic}}将于{{time}}{{time1}}在{{place}}举行。'),
        ('{{topic}} is scheduled to take place at {{place}} from {{time1}} to {{time2}}.',
         '{{topic}}定于{{time1}}至{{time2}}在{{place}}举行。'),
        ('The opening ceremony for {{topic}} will be held at {{place}} at {{time1}}.',
         '{{topic}}的开幕式将于{{time1}}在{{place}}举行。'),
        ('On {{time}}, {{topic}} will be held at {{place}}, starting at {{time1}}.',
         '{{time}}，{{topic}}将在{{place}}举行，{{time1}}开始。'),
    ]),
    ('活动的主题目的', 5, [
        ('The theme of {{topic}} is {{theme}}.',
         '{{topic}}的主题是{{theme}}。'),
        ('The purpose of {{topic}} is to {{purpose}}.',
         '{{topic}}的目的是{{purpose}}。'),
        ('{{topic}} aims to promote an in-depth discussion on {{theme}}.',
         '{{topic}}旨在促进关于{{theme}}的深入讨论。'),
        ('{{topic}} is held under the theme of "{{theme}}".',
         '{{topic}}在“{{theme}}”的主题下举行。'),
    ]),
    ('活动的参与范围', 9, [
        ('{{topic}} is expected to draw wide participation from {{audience}}.',
         '预计{{topic}}将吸引{{audience}}的广泛参与。'),
        ('Students of all grades are eligible for {{topic}}, including international students.',
         '所有年级的学生都有资格参加{{topic}}，包括留学生。'),
        ('We have invited leading figures from various fields, including {{audience}}.',
         '我们邀请了各领域的领军人物，包括{{audience}}。'),
        ('{{topic}} will welcome a host of distinguished guests, including leading experts in {{field}}.',
         '{{topic}}将迎来众多贵宾，包括{{field}}领域的顶尖专家。'),
    ]),
    ('活动的流程环节', 13, [
        ('Activities such as {{session1}} and {{session2}} will be held to inspire enthusiasm for {{theme}}.',
         '将举办{{session1}}、{{session2}}等活动，以激发大家对{{theme}}的热情。'),
        ('Participants will be divided into teams for a challenge designed to build teamwork.',
         '参与者将分成小组，参加以培养团队协作为目的的挑战。'),
        ('{{topic}} will open with {{session1}}, followed by {{session2}} and a closing discussion.',
         '{{topic}}将以{{session1}}开场，随后是{{session2}}和闭幕讨论。'),
        ('After the opening ceremony, {{topic}} will feature {{session1}} and {{session2}}.',
         '开幕式之后，{{topic}}将安排{{session1}}和{{session2}}。'),
    ]),
    ('活动的奖品收获', 17, [
        ('The experience will be memorable, and the prize will be worth keeping.',
         '这段经历将令人难忘，奖品也值得珍藏。'),
        ('The top three will receive awards and trophies, and all shortlisted participants will receive bonus points.',
         '前三名将获得奖状和奖杯，所有入围者将获得加分。'),
        ('During {{topic}}, you will meet like-minded people and enjoy a great time together.',
         '在{{topic}}期间，你将结识志同道合的人，一起度过愉快时光。'),
        ('{{topic}} will let you contribute to our university while gaining experience in {{field}}.',
         '{{topic}}将使你为学校作出贡献，同时获得{{field}}方面的经验。'),
    ]),
    ('推荐对象', 21, [
        ('Located in {{place}}, {{subject}} is one of the most popular sites in the world.',
         '{{subject}}位于{{place}}，是世界上最受欢迎的景点之一。'),
        ('Written by {{organizer}}, {{subject}} is one of the most popular books in the world.',
         '{{subject}}由{{organizer}}所著，是世界上最受欢迎的书之一。'),
        ('Shen Kuo, an ancient Chinese scientist, achieved remarkable accomplishments in many fields.',
         '中国古代科学家沈括在许多领域都取得了卓越成就。'),
        ('Planned by {{organizer}}, {{topic}} is one of the most popular activities in our university.',
         '{{topic}}由{{organizer}}策划，是我校最受欢迎的活动之一。'),
        ('While {{topic}} has advantages in {{field}}, {{subject}} offers a deeper experience.',
         '虽然{{topic}}在{{field}}方面有优势，但{{subject}}能带来更深刻的体验。'),
        ('I would highly recommend {{subject}} for its {{advantage}} and {{quality}}.',
         '我强烈推荐{{subject}}，因为它具有{{advantage}}和{{quality}}。'),
        ('What makes {{subject}} worth recommending is the unique experience it offers, including {{session}}.',
         '{{subject}}值得推荐之处，在于它提供的独特体验，其中包括{{session}}。'),
    ]),
    ('能力展示和要求', 28, [
        ('Over the past few years, I have excelled in my role, as shown by the awards I have received.',
         '过去几年我一直在岗位上表现出色，所获奖项可以证明这一点。'),
        ('I am self-motivated and can stay focused in a fast-paced environment.',
         '我自律性强，能在快节奏环境中保持专注。'),
        ('I work well in teams and often help integrate different viewpoints.',
         '我善于团队合作，常帮助整合不同观点。'),
        ('Selected candidates will assist in conducting surveys and analyzing data on {{theme}}.',
         '入选者将协助开展{{theme}}方面的调查，并对数据加以分析。'),
        ('The role requires the ability to analyze problems and carry out practical solutions.',
         '该岗位要求具备分析问题和落实可行方案的能力。'),
        ('Candidates should be enthusiastic about {{theme}} and have sound organizational skills.',
         '候选人应对{{theme}}有热情，并具备良好的组织能力。'),
    ]),
    ('感谢和道歉', 34, [
        ('I am grateful to you for your generous help during {{time}}.',
         '感谢你在{{time}}期间给予我的慷慨帮助。'),
        ('It was your {{quality}} that enabled me to {{gain}}.',
         '正是你的{{quality}}让我能够{{gain}}。'),
        ('Without your generous help, I would not have made such progress in {{field}}.',
         '没有你的慷慨帮助，我不会在{{field}}方面取得这样的进步。'),
        ('Without your generous help, I would not have had such a wonderful experience.',
         '没有你的慷慨帮助，我不会拥有如此美好的经历。'),
        ('All of us hope to improve our ability under your guidance.',
         '我们都希望在您的指导下提升自己的能力。'),
        ('To make up for it, I am ready to correct the mistake at once.',
         '为了弥补，我准备立即纠正这个错误。'),
        ('I assure you that I have learned a lesson and will take steps to prevent a repeat.',
         '我向你保证，我已从中吸取教训，并将采取措施防止此类事情再次发生。'),
    ]),
    ('通用型', 41, [
        ('We are in great need of {{subject}}, which can help us {{gain}}.',
         '我们急需{{subject}}，它能帮助我们{{gain}}。'),
        ('Due to {{cause}}, it is hard for us to {{task}}.',
         '由于{{cause}}，我们很难{{task}}。'),
        ('I wonder if you could {{expect}} so that I can {{gain}}.',
         '我想知道你能否{{expect}}，以便我{{gain}}。'),
        ('We could have more chances to {{gain}} if you improve {{topic}}.',
         '如果你改进{{topic}}，我们就能有更多机会{{gain}}。'),
        ('It is advisable to {{action}}, which can help you {{benefit}}.',
         '{{action}}是明智的，这能帮你{{benefit}}。'),
        ('Given the fact that {{cause}}, it would be wise for us to {{action}}.',
         '鉴于{{cause}}这一事实，我们{{action}}才是明智的。'),
        ('{{topic}} provides a unique opportunity to explore your creativity.',
         '{{topic}}提供了一个探索创造力的独特机会。'),
        ('Everyone agrees that your {{quality}} is the key to a satisfactory outcome.',
         '大家都认为你的{{quality}}是取得满意结果的关键。'),
        ('{{topic}} allows you to experience different cultures and social customs.',
         '{{topic}}能让你体验不同的文化和社会习俗。'),
        ('I am confident that students will not only learn from you but also draw inspiration from your example.',
         '我相信学生们不仅会向您学习，还会从您的榜样中汲取灵感。'),
    ]),
]


def main():
    with io.open(PATH, encoding='utf-8') as f:
        d = json.load(f)

    groups = []
    n = 0
    for title, start, rows in G:
        items = []
        for k, (en, cn) in enumerate(rows):
            items.append({'no': start + k, 'en': en, 'cn': cn})
            n += 1
        groups.append({'title': title, 'from': start, 'items': items})

    # 讲义 1~50 连续性自检
    nos = [it['no'] for g in groups for it in g['items']]
    assert nos == list(range(1, 51)), '句号不连续: %s' % nos

    d['sentence50'] = {'title': '第二段 50 个高频句（讲义）', 'groups': groups}
    with io.open(PATH, 'w', encoding='utf-8', newline='\r\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print('写入 %d 句 / %d 组' % (n, len(groups)))


if __name__ == '__main__':
    main()
