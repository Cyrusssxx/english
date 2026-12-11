# -*- coding: utf-8 -*-
"""第二段三要点「动作句 + 效果句」真源（2026-12-11 定）。

用户诉求：每个衔接词后不能只有光秃秃的动作（如 read English newspapers every day），
要紧跟一句「可能产生的影响 / 效果」。讲义同理：第二段要「讲清事实与原因」。

实现约定：
  - 只覆盖 rows[3]/[4]/[5]（三个要点行）的 en / cn；src 保持不变 → 8 句位骨架不动。
  - 一行内放两句（动作. 效果.），.sw-ls 数量不变 → 段分布仍 2/4/2。
  - 占位符沿用现有集合（task/topic/detail/gain/benefit/quality/…），不引入新占位符。
  - 单句 ≤22 词；整信 ≤140 词（用户「词数不用到 150」）。
  - cn_paras 由 patch_letter_skeleton.py 按 rows 自动重算，不必在此写。

起手固定：① One point worth noting is that  ② Equally importantly,  ③ Finally,
效果句起手轮换（By doing so / This will / 结果陈述），避免三句同头。
"""
P2_OVERRIDES = {
    'advice': [
        ('One point worth noting is that reading English articles daily can build up your vocabulary. By doing so, you grasp the key expressions faster.',
         '值得注意的一点是，每天读英语文章能积累词汇。这样你能更快掌握关键表达。'),
        ('Equally importantly, keeping a translation journal helps you notice your weak points. This will help you make steady progress.',
         '同样重要的是，坚持写翻译日记能让你发现薄弱环节。这会帮你稳步进步。'),
        ('Finally, you might as well ask your teacher for feedback. You will soon notice a real difference.',
         '最后，你不妨请老师给些反馈。你很快就能看到实实在在的变化。'),
    ],
    'invite': [
        ('One point worth noting is that {{topic}} will open with a short play by our drama club. You will have a chance to {{gain}}.',
         '值得注意的一点是，{{topic}}将以我们戏剧社的一出短剧开场。你将有机会{{gain}}。'),
        ('Equally importantly, you can {{task}} during the event. This will prove immensely beneficial to you.',
         '同样重要的是，你可以在活动中{{task}}。这会对你大有裨益。'),
        ('Finally, your presence will enrich {{topic}}. This will help you {{benefit}}.',
         '最后，你的到来会让{{topic}}更加精彩。这也能帮你{{benefit}}。'),
    ],
    'thanks': [
        ('One point worth noting is that I was deeply moved by your warm reception during my stay. It made me feel at home.',
         '值得注意的一点是，你在我逗留期间的热情感待让我深受触动。它让我有宾至如归的感觉。'),
        ('Equally importantly, your patient guidance has helped me a great deal. I have learned far more than expected.',
         '同样重要的是，你的耐心指导帮了我很大忙。我学到的远超预期。'),
        ('Finally, without your timely support, I could never have overcome the difficulties in {{topic}}. Your kindness will stay with me.',
         '最后，没有你的及时支持，我不可能克服{{topic}}中的困难。你的善意我会一直记在心里。'),
    ],
    'congrats': [
        ('One point worth noting is that your achievement in {{topic}} bears witness to your exceptional {{quality}}. It is well deserved.',
         '值得注意的一点是，你在{{topic}}上的成就证明了你出众的{{quality}}。这是实至名归的。'),
        ('Equally importantly, your milestone in {{achievement}} is truly inspiring. It encourages all of us to strive harder.',
         '同样重要的是，你在{{achievement}}上的里程碑式成就令人鼓舞。它激励我们所有人更加努力。'),
        ('Finally, this breakthrough will propel you toward greater excellence. More successes surely lie ahead.',
         '最后，这一突破将推动你走向更高的卓越。更大的成功定在前方。'),
    ],
    'apology': [
        ('One point worth noting is that the problem with {{topic}} was due to an oversight on my part. I take full responsibility for it.',
         '值得注意的一点是，{{topic}}的问题源于我的疏忽。我对此承担全部责任。'),
        ('Equally importantly, you were put to considerable trouble. This was entirely contrary to my intentions.',
         '同样重要的是，这给你带来了不小的麻烦。这完全违背了我的本意。'),
        ('Finally, I will take immediate steps to prevent any recurrence. Your understanding would mean a great deal to me.',
         '最后，我会立即采取措施避免类似情况再次发生。你的理解对我意义重大。'),
    ],
    'complaint': [
        ('One point worth noting is that the {{product}} I purchased has failed to function properly. It has caused me real inconvenience.',
         '值得注意的一点是，我购买的{{product}}无法正常运转。它给我带来了实实在在的不便。'),
        ('Equally importantly, a flaw concerning {{problem}} appeared three days after delivery. Its practical value is greatly impaired.',
         '同样重要的是，交付三天后就出现了{{problem}}方面的缺陷。它的实用价值大打折扣。'),
        ('Finally, I would appreciate a prompt replacement or a full refund. Such a response would restore my confidence.',
         '最后，如能尽快换货或全额退款，我将不胜感激。这样的处理能恢复我的信心。'),
    ],
    'intro': [
        ('One point worth noting is that {{topic}} is a showcase of {{feature}}. It offers a close look at traditional crafts.',
         '值得注意的一点是，{{topic}}是展示{{feature}}的窗口。它能让人近距离观赏传统工艺。'),
        ('Equally importantly, it covers {{aspect1}}, which enables {{audience}} to {{gain1}} efficiently. This makes the visit truly worthwhile.',
         '同样重要的是，它涵盖{{aspect1}}，能让{{audience}}高效实现{{gain1}}。这让参观变得很值得。'),
        ('Finally, these features make {{topic}} an ideal choice for {{audience}}. It can fully meet your needs.',
         '最后，这些特点使{{topic}}成为{{audience}}的理想选择。它能充分满足你的需求。'),
    ],
    'notice': [
        ('One point worth noting is that {{topic}} will take place on {{time}}. All {{audience}} are expected to be present.',
         '值得注意的一点是，{{topic}}将在{{time}}举行。全体{{audience}}均须出席。'),
        ('Equally importantly, the agenda covers {{content1}}, {{content2}} and {{content3}}. These align closely with the theme.',
         '同样重要的是，议程涵盖{{content1}}、{{content2}}和{{content3}}。这些都紧扣主题。'),
        ('Finally, all {{audience}} should abide by {{requirement}}. This ensures that {{topic}} proceeds in an orderly way.',
         '最后，全体{{audience}}须遵守{{requirement}}。这能确保{{topic}}有序进行。'),
    ],
    'inquire': [
        ('One point worth noting is that I am eager to know how to adapt to local customs. Concrete examples from your experience would make things much clearer.',
         '值得注意的一点是，我很想知道如何适应当地风俗。你经历中的具体例子会让事情清楚很多。'),
        ('Equally importantly, I wonder whether my plan is practically feasible. A quick look at my itinerary would save me from costly mistakes.',
         '同样重要的是，我想知道我的计划是否切实可行。帮我看一下行程能让我少犯代价高的错误。'),
        ('Finally, your experience in this field is widely recognized. Tips on local etiquette would help me fit in quickly.',
         '最后，你在此领域的经验广受认可。本地礼仪方面的建议能帮我很快融入。'),
    ],
    'opinion': [
        ('One point worth noting is that I was impressed by the emotional nuance in your narrative, especially {{detail}}. It moved me deeply.',
         '值得注意的一点是，你叙事中的细腻情感打动了我，尤其是{{detail}}。它让我深受触动。'),
        ('Equally importantly, this work shows keen observation and genuine love for life. It deserves our appreciation.',
         '同样重要的是，这部作品展现了敏锐的观察和对生活的真挚热爱。它值得我们欣赏。'),
        ('Finally, works of this caliber are truly invaluable. They remind us to find beauty in everyday moments.',
         '最后，这样水准的作品弥足珍贵。它们提醒我们在日常瞬间中发现美。'),
    ],
}

# 场景范文（推荐信 / 招募志愿者）：同样三要点，具体词已填，不再用占位符。
P2_VARIANT_OVERRIDES = {
    ('notice', 'recruit'): [
        ('One point worth noting is that the volunteer training will take place at the Student Center. It is convenient for all volunteers.',
         '值得注意的一点是，志愿者培训将在学生活动中心举行。全体志愿者前往都很方便。'),
        ('Equally importantly, the agenda covers camp guidance, team activities and daily care. These align with our overall goal.',
         '同样重要的是，议程涵盖营地引导、团队活动和日常照护。这些都紧扣总体目标。'),
        ('Finally, all volunteers should abide by the camp rules. This ensures the program proceeds smoothly.',
         '最后，全体志愿者须遵守营地规定。这能确保活动顺利进行。'),
    ],
    ('intro', 'recommend'): [
        ('One point worth noting is that the novel has a simple plot and plain language. It leaves readers a lasting impression.',
         '值得注意的一点是，这部小说情节简单、语言平实。它给读者留下持久的印象。'),
        ('Equally importantly, it tells the story of an old fisherman. It deepens readers\' understanding of perseverance.',
         '同样重要的是，它讲述了一位老渔夫的故事。它加深了读者对坚持的理解。'),
        ('Finally, these features make the novel an ideal choice. It suits readers hoping to rebuild their confidence.',
         '最后，这些特点使这部小说成为理想之选。它适合希望重建信心的读者。'),
    ],
}
