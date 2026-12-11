# -*- coding: utf-8 -*-
"""把句池 p2_*_s2/s3/s4 的默认句同步成「动作句 + 效果句」（幂等，2026-12-11）。

背景：
  整信正文（letters[].rows）已由 p2_effect.py 改成动作+效果，
  但句池 banks[] 的默认句（items[0]）仍是旧单句，且是默认视图「按类型·动线」读的数据，
  用户反馈「模板句太简短、没有想要的格式」——即指此处。

做法：
  · 默认句 items[0] 直接用 p2_effect.P2_OVERRIDES[type][slot] 的 (en, cn)，单一真源
  · 其余候选句（ammo / hidden）也改成动作+效果，用不同效果措辞避免与默认句雷同
  · 只改 en/cn，不动 tier/must/freq/tag/hidden、不动数组顺序（apply_small_plan.py 数字索引）
  · cn_paras 不受影响（整信自己的字段）

用法：python tools/patch_bank_p2_effect.py [--dry]
"""
import hashlib, io, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, 'pwa', 'data', 'small_writing.json')
DRY = '--dry' in sys.argv
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from p2_effect import P2_OVERRIDES  # noqa: E402

# 默认句之外候选句的动作+效果改写：bank#idx -> (en, cn)
EXTRA = {
 # advice
 'p2_advice_s2#1': ('In particular, you are advised to {{action}} around {{topic}}. This lets you enhance {{detail}} step by step.',
                    '具体来说，建议你围绕{{topic}}来{{action}}。这能让你逐步改善{{detail}}。'),
 'p2_advice_s2#2': ('It would be wise to {{action}} regularly. Doing so will help you improve {{detail}} over time.',
                    '定期{{action}}是明智的。这样做能帮你随着时间提高{{detail}}。'),
 'p2_advice_s2#3': ('It is advisable to {{task}} before reaching a final decision. A clear mind leads to better choices.',
                    '在做最后决定前先{{task}}是明智的。头脑清醒才能做出更好的选择。'),
 # invite
 'p2_invite_s2#1': ('With regard to {{topic}}, it is my pleasure to invite you to {{join}}. This can greatly broaden {{gain}}.',
                    '关于{{topic}}，我很高兴邀请你{{join}}。这能极大拓展{{gain}}。'),
 # apology
 'p2_apology_s2#0': ('One point worth noting is that the problem with {{topic}} was due to an oversight on my part. I take full responsibility for it.',
                     '值得注意的一点是，{{topic}}的问题源于我的疏忽。我对此承担全部责任。'),
 'p2_apology_s2#1': ('As a result of {{fault}} with regard to {{topic}}, you had to face {{impact}}. This should not have happened.',
                    '由于{{topic}}方面的{{fault}}，你不得不面对{{impact}}。这本不该发生。'),
 'p2_apology_s3#0': ('Although {{cause}} partly contributed to the delay, the primary responsibility rests with me. I offer my sincere apologies.',
                    '虽然{{cause}}部分导致了延误，但主要责任在我。我致以诚挚的歉意。'),
 # congrats
 'p2_congrats_s2#1': ('As far as {{topic}} is concerned, your success in {{achievement}} is genuinely impressive. It inspires all of us.',
                      '就{{topic}}而言，你在{{achievement}}上的成功令人由衷钦佩。它激励了我们所有人。'),
 'p2_congrats_s3#0': ('To a large extent, this well-earned triumph stems from your sustained dedication. Your perseverance has truly paid off.',
                     '很大程度上，这份来之不易的成功源于你坚持不懈的付出。你的坚持得到了回报。'),
 'p2_congrats_s4#0': ('Finally, this breakthrough will propel you toward further excellence. Greater successes surely lie ahead.',
                     '最后，这一突破将推动你走向更高的卓越。更大的成功定在前方。'),
 # intro
 'p2_intro_s2#1': ('From a practical perspective, {{topic}} mainly involves {{content}}. It aims to {{purpose}} for daily use.',
                   '从实用角度看，{{topic}}主要涉及{{content}}。它旨在{{purpose}}，便于日常使用。'),
 'p2_intro_s2#2': ('More specifically, in my daily life I usually {{habit1}} and {{habit2}}. This helps me maintain {{advantage}}.',
                   '更具体地说，我日常生活中通常会{{habit1}}和{{habit2}}。这帮我保持{{advantage}}。'),
 'p2_intro_s3#0': ('One point worth noting is that it encompasses {{aspect1}}. This enables {{audience}} to {{gain1}} efficiently.',
                   '值得注意的一点是，它涵盖{{aspect1}}。这能让{{audience}}高效地{{gain1}}。'),
 'p2_intro_s4#0': ('Taken together, these compelling features render {{topic}} an ideal choice. It fully meets the needs of {{audience}}.',
                   '综合来看，这些引人注目的特点使{{topic}}成为理想之选。它充分满足{{audience}}的需求。'),
 # notice
 'p2_notice_s2#1': ('One point worth noting is that {{topic}} will take place at {{place}}. This location is convenient for all {{audience}}.',
                    '值得注意的一点是，{{topic}}将在{{place}}举行。这个地点方便全体{{audience}}前往。'),
 'p2_notice_s2#2': ('The activity is scheduled from {{time1}} to {{time2}} at {{place}}. Please plan your arrival accordingly.',
                   '活动定于{{time1}}至{{time2}}在{{place}}举行。请据此安排到达时间。'),
 'p2_notice_s3#0': ('Beyond that, the agenda centers on {{content1}}, {{content2}} and {{content3}}. These all align closely with the theme.',
                    '除此之外，议程围绕{{content1}}、{{content2}}和{{content3}}展开。这些都紧扣主题。'),
 'p2_notice_s4#0': ('Finally, all {{audience}} should abide by {{requirement}}. This ensures that {{topic}} proceeds in an orderly way.',
                    '最后，全体{{audience}}须遵守{{requirement}}。这能确保{{topic}}有序进行。'),
 # thanks
 'p2_thanks_s2#1': ('Without your generous help, I could never have made such progress in {{topic}}. Your support made all the difference.',
                    '若没有你慷慨的帮助，我不可能在{{topic}}上取得这样的进步。你的支持至关重要。'),
 'p2_thanks_s3#0': ('Beyond that, your unfailing patience and thoughtful guidance made me feel at home. I will always remember your kindness.',
                    '除此之外，你始终如一的耐心和贴心指导让我有宾至如归之感。我会一直记得你的善意。'),
 # complaint
 'p2_complaint_s2#0': ('One point worth noting is that the {{product}} I purchased has failed to function properly. It has caused me real inconvenience.',
                       '值得注意的一点是，我购买的{{product}}无法正常运转。它给我带来了实实在在的不便。'),
 'p2_complaint_s2#1': ('Specifically, {{problem}} appeared only three days after it arrived. The flaw has greatly reduced its practical value.',
                      '具体来说，{{problem}}在到货仅三天后就出现了。这一缺陷大大降低了它的实用价值。'),
 'p2_complaint_s3#0': ('In light of these facts, I would appreciate a prompt replacement or a full refund. Such a response would restore my confidence.',
                      '鉴于这些情况，如能尽快换货或全额退款，我将不胜感激。这样的处理能恢复我的信心。'),
 # inquire
 'p2_inquire_s2#1': ('More specifically, I am not sure whether my plan is practical. I would value your opinion on this point.',
                     '更具体地说，我不确定我的计划是否可行。我会很重视你在这点上的意见。'),
 'p2_inquire_s3#0': ('Given your rich experience and profound familiarity with this field, your guidance would prove indispensable. It would save me much trial and error.',
                    '鉴于你丰富的经验和对该领域的深刻了解，你的指引将不可或缺。它能让我少走很多弯路。'),
 # opinion
 'p2_opinion_s2#1': ('If I may say so, it reflects your careful observation and genuine love for life. That quality shines through every line.',
                     '恕我直言，它体现了你细致的观察和对生活的真挚热爱。这种特质在字里行间都闪耀。'),
 'p2_opinion_s3#0': ('Works of this caliber are invaluable precisely because they prompt us to rediscover beauty in everyday moments. They deserve our appreciation.',
                    '这样水准的作品弥足珍贵，正是因为它们促使我们重新发现日常瞬间中的美。它们值得我们欣赏。'),
}

SLOT = {'s2': 0, 's3': 1, 's4': 2}  # P2_OVERRIDES[type] 的索引 -> 句位


def main():
    with io.open(JSON_PATH, encoding='utf-8') as f:
        data = json.load(f)
    banks = {b['id']: b for b in data['banks']}

    # 默认句：从 p2_effect 单一真源取
    plan = {}
    for t, sents in P2_OVERRIDES.items():
        for si, slot in enumerate(('s2', 's3', 's4')):
            key = 'p2_%s_%s' % (t, slot)
            if key not in banks or si >= len(sents):
                continue
            plan[key + '#0'] = sents[si]
    plan.update(EXTRA)

    # 前置断言：所有 key 存在、索引合法
    errs = []
    for key, (en, cn) in sorted(plan.items()):
        bid, idx = key.rsplit('#', 1)
        if bid not in banks:
            errs.append('缺池 %s' % bid)
            continue
        if int(idx) >= len(banks[bid]['items']):
            errs.append('%s 索引越界' % key)
            continue
        # 单句 ≤22 词（按句子边界拆）
        import re
        for sent in re.split(r'(?<=[.!?])\s+', en):
            n = len([x for x in re.split(r'\s+', sent) if re.search(r'[A-Za-z0-9]', x)])
            if n > 22:
                errs.append('%s 单句超22词(%d): %s' % (key, n, sent[:50]))
    if errs:
        for e in errs:
            print('  FAIL ' + e)
        raise SystemExit('预检未通过')
    print('预检通过：%d 条句池句子，全部单句 ≤22 词' % len(plan))

    if DRY:
        print('DRY-RUN 未写盘')
        return

    # 非目标块 md5 断言
    def digest(o):
        return hashlib.md5(json.dumps(o, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    before = {b['id']: digest(b['items']) for b in data['banks']}

    changed = 0
    for key, (en, cn) in sorted(plan.items()):
        bid, idx = key.rsplit('#', 1)
        item = banks[bid]['items'][int(idx)]
        if item['en'] != en or item['cn'] != cn:
            item['en'] = en
            item['cn'] = cn
            changed += 1

    for b in data['banks']:
        if b['id'] in {k.rsplit('#', 1)[0] for k in plan}:
            continue
        if digest(b['items']) != before[b['id']]:
            raise SystemExit('非目标块被改动: %s' % b['id'])

    text = json.dumps(data, ensure_ascii=False, indent=1).replace('\n', '\r\n')
    with io.open(JSON_PATH, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    print('OK 已同步 %d 条句池句子（%d 条计划）' % (changed, len(plan)))


if __name__ == '__main__':
    main()
