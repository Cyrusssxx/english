# -*- coding: utf-8 -*-
"""小作文整信「统一 8 句位骨架」真源（2026-12-10 定）。

背景：核实《26 考研英语小作文模板（英一英二通用）》后确认——讲义的核心是
「弱化题型区分、强化功能表达」，10 种信型只分私人 / 公务，一三段分类记忆、
第二段合并学习。而本站原先是 10 套各自独立的骨架（80 句里仅 2 句跨型复用、
骨架 5 种变体、第二段衔接词散成十几种），考前背诵量翻倍。

本模块把 10 型整信统一成同一套 8 句位骨架：

    ① p1s1  背景 / 问候句        全题型共用（通知用「通知致谢句」）
    ② p1s2  来意句               按题型换（唯一必须按题型记的句子）
    ③ p2s1  过渡句               全题型共用
    ④ 要点①  One point worth noting is that ...   固定衔接
    ⑤ 要点②  Equally importantly, ...             固定衔接
    ⑥ 要点③  Finally, ...                         固定衔接
    ⑦ p3    收尾①               全题型共用池
    ⑧ p3    收尾②               全题型共用池

「题型只决定填什么，不决定句子长什么样」——这是本次改造的唯一目标。

真源约定：
  - 本文件是 letters / variants 的唯一真源；small_writing_extra.py 末尾 import 覆盖
    LETTERS / LETTER_VARIANTS，patch_letter_skeleton.py 从这里定点写进 JSON。
  - **不要重跑 tools/build_small_writing.py**：源 md 已漂移，重跑会把
    「I am writing to」等已清理的写法写回 banks（2026-12-10 实测回退 7 处）。
"""
import io
import json
import os

# ---------------------------------------------------------------- 统一骨架
SKELETON_LETTERS = {
    'advice': {
        'rows': [
            ['p1s1#0', 'I hope you are finding your studies rewarding.', '希望你近来学习顺利。'],
            ['p1s2#9', 'I would like to offer several suggestions on {{topic}}, which I hope may be of use to you.', '我想就{{topic}}提几点建议，希望能对你有用。'],
            ['p2s1#1', 'To put these ideas into concrete terms, the proposed measures are outlined below.', '为将这些想法落到实处，具体举措列述如下。'],
            ['p2_advice_s2#0', 'One point worth noting is that {{ving}} {{topic}} into practice could help you grasp {{detail}} better.', '值得注意的一点是，把{{ving}}{{topic}}付诸实践能帮你更好地理解{{detail}}。'],
            ['p2_advice_s3#0', 'Equally importantly, it is advisable to {{task}} regularly, so that you can make steady progress.', '同样重要的是，建议定期{{task}}，这样你就能稳步进步。'],
            ['p2_advice_s4#0', 'Finally, establishing a regular habit of {{task}} will undoubtedly yield substantial benefits in the long run.', '最后，养成{{task}}的良好习惯，从长远来看必将带来实实在在的助益。'],
            ['p3#0', 'I would appreciate it very much if you could take these points into consideration by {{deadline}}.', '如果你能在{{deadline}}之前考虑这些建议，我将不胜感激。'],
            ['p3#2', 'Thank you for your time and attention, and I look forward to your positive response.', '感谢你的关注与时间，期待你的回复。'],
        ],
        'cn_paras': [
            '希望你近来学习顺利。我想就{{topic}}提几点建议，希望能对你有用。',
            '为将这些想法落到实处，具体举措列述如下。值得注意的一点是，把{{ving}}{{topic}}付诸实践能帮你更好地理解{{detail}}。同样重要的是，建议定期{{task}}，这样你就能稳步进步。最后，养成{{task}}的良好习惯，从长远来看必将带来实实在在的助益。',
            '如果你能在{{deadline}}之前考虑这些建议，我将不胜感激。感谢你的关注与时间，期待你的回复。',
        ],
    },
    'invite': {
        'rows': [
            ['p1s1#0', 'I hope this letter finds you in good spirits.', '希望你收到这封信时心情愉快。'],
            ['p1s2#6', 'It gives me great pleasure to invite you to {{topic}}.', '很高兴邀请你参加{{topic}}。'],
            ['p2s1#2', 'As for the planned event, the main arrangements are as follows.', '至于本次活动，具体安排如下。'],
            ['p2_invite_s2#0', 'One point worth noting is that I would be delighted to invite you to {{join}} {{topic}}, which will provide you with {{gain}}.', '值得注意的一点是，我非常高兴邀请你{{join}}{{topic}}，这将为你带来{{gain}}。'],
            ['p2_invite_s3#0', 'Equally importantly, by {{task}} during {{topic}}, you will be able to {{gain}}, which will prove immensely beneficial to you.', '同样重要的是，在{{topic}}期间{{task}}，你将能够{{gain}}，这会对你大有裨益。'],
            ['p2_invite_s4#0', 'Finally, your distinguished presence will enrich {{topic}} and enable you to {{benefit}} to the fullest.', '最后，你的莅临将使{{topic}}增色不少，也能让你充分享受{{benefit}}。'],
            ['p3#4', 'I sincerely hope that your schedule allows you to attend this meaningful gathering.', '我由衷期待你的日程安排允许你出席这场有意义的聚会。'],
            ['p3#0', 'I would appreciate it very much if you could confirm your attendance by {{deadline}}.', '如果你能在{{deadline}}之前确认能否出席，我将不胜感激。'],
        ],
        'cn_paras': [
            '希望你收到这封信时心情愉快。很高兴邀请你参加{{topic}}。',
            '至于本次活动，具体安排如下。值得注意的一点是，我非常高兴邀请你{{join}}{{topic}}，这将为你带来{{gain}}。同样重要的是，在{{topic}}期间{{task}}，你将能够{{gain}}，这会对你大有裨益。最后，你的莅临将使{{topic}}增色不少，也能让你充分享受{{benefit}}。',
            '我由衷期待你的日程安排允许你出席这场有意义的聚会。如果你能在{{deadline}}之前确认能否出席，我将不胜感激。',
        ],
    },
    'thanks': {
        'rows': [
            ['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],
            ['p1s2#5', 'Please allow me to express my profound gratitude for the generous assistance you have extended to me.', '请允许我对你给予我的无私帮助表达由衷的谢意。'],
            ['p2s1#0', 'To be more specific, several aspects of your kindness warrant my particular appreciation.', '具体而言，你的多方面善意格外值得我由衷感激。'],
            ['p2_thanks_s2#0', 'One point worth noting is that I was deeply moved by the warm and gracious reception you accorded me during my stay.', '值得注意的一点是，在我逗留期间你所给予的热情款待让我深受触动。'],
            ['p2_thanks_s3#0', 'Equally importantly, your unfailing patience and thoughtful guidance genuinely made me feel at home.', '同样重要的是，你始终如一的耐心与悉心指引，真正让我感到如在家般温暖。'],
            ['p2_thanks_s2#1', 'Finally, without your timely support, I could never have overcome the formidable obstacles in {{topic}}.', '最后，若没有你的及时支持，我绝不可能克服{{topic}}中的重重障碍。'],
            ['', 'Once again, please accept my heartfelt appreciation, and I earnestly hope we can maintain close contact.', '再次向你致以诚挚的谢意，并衷心希望我们能保持密切联系。'],
            ['p3#2', 'Thank you for your time and continued goodwill, and I wish you all the very best.', '感谢你的宝贵时间与长久善意，祝你一切顺遂。'],
        ],
        'cn_paras': [
            '希望收到此信时你一切安好。请允许我对你给予我的无私帮助表达由衷的谢意。',
            '具体而言，你的多方面善意格外值得我由衷感激。值得注意的一点是，在我逗留期间你所给予的热情款待让我深受触动。同样重要的是，你始终如一的耐心与悉心指引，真正让我感到如在家般温暖。最后，若没有你的及时支持，我绝不可能克服{{topic}}中的重重障碍。',
            '再次向你致以诚挚的谢意，并衷心希望我们能保持密切联系。感谢你的宝贵时间与长久善意，祝你一切顺遂。',
        ],
    },
    'congrats': {
        'rows': [
            ['p1s1#0', 'I trust this message reaches you in high spirits.', '相信你读到这封信时正意气风发。'],
            ['p1s2#7', 'Please allow me to extend my warmest congratulations on your remarkable success.', '请允许我对你取得的骄人成绩致以最热烈的祝贺。'],
            ['p2s1#0', 'To be more specific, several aspects of this matter warrant your attention.', '具体而言，此事有几个方面值得你关注。'],
            ['p2_congrats_s2#0', 'One point worth noting is that your outstanding achievement in {{topic}} bears clear testimony to your exceptional {{quality}}.', '值得注意的一点是，你在{{topic}}方面的优异成就充分见证了你过人的{{quality}}。'],
            ['p2_congrats_s2#1', 'Equally importantly, your milestone in {{achievement}} is not only thoroughly deserved but also profoundly inspiring to all of us.', '同样重要的是，你在{{achievement}}上取得的里程碑不仅实至名归，也极大地鼓舞了我们所有人。'],
            ['p2_congrats_s4#0', 'Finally, this breakthrough will surely propel you toward further excellence in your subsequent endeavors.', '最后，这一重大突破必将推动你在后续的进取之路上迈向更高峰。'],
            ['p3#4', 'I sincerely hope that you will celebrate this accomplishment to the fullest while seizing new opportunities.', '我衷心希望你能尽情庆祝这一成果，同时把握新的机遇。'],
            ['p3#2', 'May you continue to achieve even greater distinctions in all your future pursuits.', '愿你在未来的各项追求中继续斩获更辉煌的成就。'],
        ],
        'cn_paras': [
            '相信你读到这封信时正意气风发。请允许我对你取得的骄人成绩致以最热烈的祝贺。',
            '具体而言，此事有几个方面值得你关注。值得注意的一点是，你在{{topic}}方面的优异成就充分见证了你过人的{{quality}}。同样重要的是，你在{{achievement}}上取得的里程碑不仅实至名归，也极大地鼓舞了我们所有人。最后，这一重大突破必将推动你在后续的进取之路上迈向更高峰。',
            '我衷心希望你能尽情庆祝这一成果，同时把握新的机遇。愿你在未来的各项追求中继续斩获更辉煌的成就。',
        ],
    },
    'apology': {
        'rows': [
            ['p1s1#0', 'I hope this finds you well.', '希望你一切都好。'],
            ['p1s2#3', 'Please accept my sincere apology for any inconvenience and trouble that {{topic}} has brought you.', '请接受我为{{topic}}给你带来的不便和麻烦所作的诚挚道歉。'],
            ['p2s1#0', 'To provide you with a candid account, the circumstances are detailed as follows.', '为向你如实说明情况，具体缘由详陈如下。'],
            ['p2_apology_s2#0', 'One point worth noting is that the unforeseen complications regarding {{topic}} were primarily due to an oversight on my part.', '值得注意的一点是，关于{{topic}}出现的意外疏漏主要源自我的疏忽大意。'],
            ['p2_apology_s2#1', 'Equally importantly, you were subjected to {{impact}}, an outcome that was entirely contrary to my intentions.', '同样重要的是，你因此蒙受了{{impact}}，这完全有违我的本意。'],
            ['p2_apology_s3#0', 'Finally, although {{cause}} partly contributed to the delay, the primary accountability undoubtedly rests with me.', '最后，尽管{{cause}}在一定程度上导致了延误，但主要责任毫无疑问在我。'],
            ['', 'Please let me know how I can make it up to you.', '请告诉我该如何弥补。'],
            ['p3#2', 'I earnestly request your kind understanding, and I remain at your disposal for any necessary remedy.', '我由衷祈求你的谅解，并随时准备配合进行任何必要的补救。'],
        ],
        'cn_paras': [
            '希望你一切都好。请接受我为{{topic}}给你带来的不便和麻烦所作的诚挚道歉。',
            '为向你如实说明情况，具体缘由详陈如下。值得注意的一点是，关于{{topic}}出现的意外疏漏主要源自我的疏忽大意。同样重要的是，你因此蒙受了{{impact}}，这完全有违我的本意。最后，尽管{{cause}}在一定程度上导致了延误，但主要责任毫无疑问在我。',
            '请告诉我该如何弥补。我由衷祈求你的谅解，并随时准备配合进行任何必要的补救。',
        ],
    },
    'complaint': {
        'rows': [
            ['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],
            ['p1s2#10', 'It is with great regret that I write to lodge a formal complaint regarding recent defects in {{topic}}.', '非常遗憾，我不得不就近期{{topic}}中存在的缺陷提出正式投诉。'],
            ['p2s1#0', 'To present the matter clearly, the relevant details are outlined below.', '为清楚陈述此事，相关细节列述如下。'],
            ['p2_complaint_s2#0', 'One point worth noting is that the {{product}} I purchased from your store has failed to function properly.', '值得注意的一点是，我从贵店购买的{{product}}未能正常运转。'],
            ['p2_complaint_s2#1', 'Equally importantly, a critical flaw concerning {{problem}} manifested itself merely three days after delivery, severely impairing its utility.', '同样重要的是，交付仅三天后就出现了有关{{problem}}的重大缺陷，严重损害了其实用性。'],
            ['p2_complaint_s3#0', 'Finally, in light of these facts, I would appreciate it if you could arrange an immediate replacement or a full refund.', '最后，鉴于上述事实，如能尽快安排换货或全额退款，我将不胜感激。'],
            ['p3#1', 'Your prompt intervention is urgently required so that this issue can be resolved in a fair and professional manner.', '亟需你方迅速介入，以便此问题能够以公正、专业的方式得以妥善解决。'],
            ['p3#2', 'Thank you for your attention to this serious matter, and I look forward to your speedy resolution.', '感谢你对此严肃事宜的重视，期待你方的迅速解决。'],
        ],
        'cn_paras': [
            '希望收到此信时你一切安好。非常遗憾，我不得不就近期{{topic}}中存在的缺陷提出正式投诉。',
            '为清楚陈述此事，相关细节列述如下。值得注意的一点是，我从贵店购买的{{product}}未能正常运转。同样重要的是，交付仅三天后就出现了有关{{problem}}的重大缺陷，严重损害了其实用性。最后，鉴于上述事实，如能尽快安排换货或全额退款，我将不胜感激。',
            '亟需你方迅速介入，以便此问题能够以公正、专业的方式得以妥善解决。感谢你对此严肃事宜的重视，期待你方的迅速解决。',
        ],
    },
    'intro': {
        'rows': [
            ['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],
            ['p1s2#4', 'In this letter, I would like to introduce {{topic}} to you as an exceptional option worthy of your attention.', '在这封信里，我想把{{topic}}作为一个极具价值的绝佳选项介绍给你。'],
            ['p2s1#0', 'To be more specific, several aspects of this matter warrant your attention.', '具体而言，此事有几个方面值得你关注。'],
            ['p2_intro_s2#0', 'One point worth noting is that {{topic}} represents {{subject}}, a concept distinguished by its distinctive {{feature}}.', '值得注意的一点是，{{topic}}代表着{{subject}}，这一事物以其独特的{{feature}}而著称。'],
            ['p2_intro_s3#0', 'Equally importantly, it encompasses {{aspect1}}, thereby empowering {{audience}} to {{gain1}} with high efficiency.', '同样重要的是，它涵盖了{{aspect1}}，从而赋能{{audience}}高效地实现{{gain1}}。'],
            ['p2_intro_s4#0', 'Finally, these compelling features render {{topic}} an ideal candidate for {{audience}} striving to {{need}}.', '最后，这些引人注目的特质使{{topic}}成为追求{{need}}的{{audience}}的理想之选。'],
            ['p3#4', 'I sincerely hope that you will explore this opportunity and experience its distinct advantages.', '我由衷希望你能探究这一机会，亲自体验其独特优势。'],
            ['', 'Please do not hesitate to contact me should you require any additional information or guidance.', '若需要任何进一步的信息或指引，请随时与我联系。'],
        ],
        'cn_paras': [
            '希望收到此信时你一切安好。在这封信里，我想把{{topic}}作为一个极具价值的绝佳选项介绍给你。',
            '具体而言，此事有几个方面值得你关注。值得注意的一点是，{{topic}}代表着{{subject}}，这一事物以其独特的{{feature}}而著称。同样重要的是，它涵盖了{{aspect1}}，从而赋能{{audience}}高效地实现{{gain1}}。最后，这些引人注目的特质使{{topic}}成为追求{{need}}的{{audience}}的理想之选。',
            '我由衷希望你能探究这一机会，亲自体验其独特优势。若需要任何进一步的信息或指引，请随时与我联系。',
        ],
    },
    'notice': {
        'rows': [
            ['p1s1#2', 'Please be informed of the following arrangements concerning {{topic}}.', '现将与{{topic}}有关的具体安排通知如下。'],
            ['p1s2#2', 'In order to further promote {{topic}}, our school has decided to issue the following notice.', '为进一步推动{{topic}}，学校决定发布以下通知。'],
            ['p2s1#2', 'As for the planned event, the main arrangements are as follows.', '现将本次活动的具体安排通知如下。'],
            ['p2_notice_s2#0', 'One point worth noting is that {{time}} has been designated as the official schedule for {{topic}}, and all {{audience}} are expected to be present punctually.', '值得注意的一点是，{{time}}已被指定为{{topic}}的正式时间，届时全体{{audience}}均须准时出席。'],
            ['p2_notice_s3#0', 'Equally importantly, the core agenda of {{topic}} will center around {{content1}}, {{content2}} and {{content3}}, all of which align closely with the overarching theme.', '同样重要的是，{{topic}}的核心议程将围绕{{content1}}、{{content2}}和{{content3}}展开，均与总体主题高度契合。'],
            ['p2_notice_s4#0', 'Finally, all {{audience}} are requested to strictly abide by {{requirement}}, thereby ensuring that {{topic}} proceeds in an orderly way.', '最后，全体{{audience}}须严格遵守{{requirement}}，从而确保{{topic}}有序进行。'],
            ['p3#1', 'You are kindly requested to {{expect}} so that {{topic}} can be properly arranged.', '请你{{expect}}，以便{{topic}}能够得到妥善安排。'],
            ['p3#5', 'Please review this notice with care and convey the relevant particulars to all individuals concerned.', '请仔细查阅本通知，并将有关详情转告给所有相关人员。'],
        ],
        'cn_paras': [
            '现将与{{topic}}有关的具体安排通知如下。为进一步推动{{topic}}，学校决定发布以下通知。',
            '现将本次活动的具体安排通知如下。值得注意的一点是，{{time}}已被指定为{{topic}}的正式时间，届时全体{{audience}}均须准时出席。同样重要的是，{{topic}}的核心议程将围绕{{content1}}、{{content2}}和{{content3}}展开，均与总体主题高度契合。最后，全体{{audience}}须严格遵守{{requirement}}，从而确保{{topic}}有序进行。',
            '请你{{expect}}，以便{{topic}}能够得到妥善安排。请仔细查阅本通知，并将有关详情转告给所有相关人员。',
        ],
    },
    'inquire': {
        'rows': [
            ['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],
            ['p1s2#8', 'I would appreciate the chance to discuss {{topic}} with you in more detail.', '希望能有机会和你更详细地谈谈{{topic}}。'],
            ['p2s1#0', 'To be more specific, I would be genuinely grateful for your valuable insight regarding the following points.', '具体而言，对于以下几点，若能得到您的宝贵指点我将不胜感激。'],
            ['p2_inquire_s2#0', 'One point worth noting is that I am eager to know how I can adapt to the local customs and lifestyle more smoothly.', '值得注意的一点是，我急切地想了解如何才能更加顺畅地适应当地的风俗与生活方式。'],
            ['p2_inquire_s2#1', 'Equally importantly, I am seeking your professional judgment as to whether my preliminary proposal is practically feasible.', '同样重要的是，我也想征询您的专业判断，了解我的初步设想是否具备实际可行性。'],
            ['p2_inquire_s3#0', 'Finally, given your rich experience and profound familiarity with this field, your guidance would prove indispensable to me.', '最后，鉴于您在此领域的丰富经验与深刻了解，您的指引对我而言将不可或缺。'],
            ['p3#0', 'I would be immensely thankful if you could favor me with a reply at your earliest convenience, preferably before {{deadline}}.', '若您能在百忙之中尽早赐复（如能在{{deadline}}前更好），我将感激不尽。'],
            ['p3#2', 'Thank you ever so much for your generosity and time, and I look forward to hearing from you.', '万分感谢您的慷慨与宝贵时间，诚挚期待您的回音。'],
        ],
        'cn_paras': [
            '希望收到此信时你一切安好。希望能有机会和你更详细地谈谈{{topic}}。',
            '具体而言，对于以下几点，若能得到您的宝贵指点我将不胜感激。值得注意的一点是，我急切地想了解如何才能更加顺畅地适应当地的风俗与生活方式。同样重要的是，我也想征询您的专业判断，了解我的初步设想是否具备实际可行性。最后，鉴于您在此领域的丰富经验与深刻了解，您的指引对我而言将不可或缺。',
            '若您能在百忙之中尽早赐复（如能在{{deadline}}前更好），我将感激不尽。万分感谢您的慷慨与宝贵时间，诚挚期待您的回音。',
        ],
    },
    'opinion': {
        'rows': [
            ['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],
            ['p1s2#1', 'I would like to share with you several reflective thoughts on {{topic}}.', '我想就{{topic}}与你交流几点思考。'],
            ['p2s1#0', 'From my perspective, several distinct dimensions of your work resonate particularly strongly with me.', '在我看来，你的作品中有几个鲜明维度引起了我强烈的共鸣。'],
            ['p2_opinion_s2#0', 'One point worth noting is that I was immensely impressed by the delicate emotional nuance captured in your narrative, particularly {{detail}}.', '值得注意的一点是，你在叙事中所捕捉到的细腻情感令我极为震撼，特别是{{detail}}这一处。'],
            ['p2_opinion_s2#1', 'Equally importantly, this creation demonstrates both keen observation and an authentic reverence for everyday existence.', '同样重要的是，这一创作既展现了敏锐的观察力，也饱含对日常生活的真挚敬畏。'],
            ['p2_opinion_s3#0', 'Finally, works of this caliber are invaluable precisely because they prompt us to rediscover profound beauty in everyday moments.', '最后，此类高水准的作品之所以弥足珍贵，恰恰在于它们促使我们重新发掘平凡瞬间中的深刻之美。'],
            ['', 'I would be thoroughly intrigued to learn your own perspective on these reflections when time permits.', '若时间允许，我也极其好奇并期待了解你对这些见解的看法。'],
            ['p3#2', 'Thank you for generously sharing your creative journey, and I look forward to our continued dialogue.', '感谢你慷慨分享你的创作历程，期待我们能保持持续的交流。'],
        ],
        'cn_paras': [
            '希望收到此信时你一切安好。我想就{{topic}}与你交流几点思考。',
            '在我看来，你的作品中有几个鲜明维度引起了我强烈的共鸣。值得注意的一点是，你在叙事中所捕捉到的细腻情感令我极为震撼，特别是{{detail}}这一处。同样重要的是，这一创作既展现了敏锐的观察力，也饱含对日常生活的真挚敬畏。最后，此类高水准的作品之所以弥足珍贵，恰恰在于它们促使我们重新发掘平凡瞬间中的深刻之美。',
            '若时间允许，我也极其好奇并期待了解你对这些见解的看法。感谢你慷慨分享你的创作历程，期待我们能保持持续的交流。',
        ],
    },
}

# ---------------------------------------------------------------- 逐信默认话题
# 2026-12-11：整信默认填词后，全局 topic=the charity sale 硬套 10 型，
# opinion（正文聊"你的作品/创作历程"）、complaint（正文聊"笔记本电脑/电池续航"）
# 等信型出现"开头说义卖、正文讲别的"的错配，背下来是错的搭配。
# 这里给每型配一个贴合本型正文的默认话题；只作兜底，用户点芯片选的词仍优先。
# 句子本身不动，只覆盖 {{topic}} 的默认显示/复制值。
LETTER_TOPIC_DEFS = {
    'intro':    {'en': 'a traditional Chinese handicraft exhibition', 'cn': '一场中国传统手工艺展'},
    'advice':   {'en': 'how to improve your translation skills', 'cn': '如何提高你的翻译水平'},
    'notice':   {'en': 'the annual English speech contest', 'cn': '一年一度的英语演讲比赛'},
    'invite':   {'en': 'our English speech contest', 'cn': '我们的英语演讲比赛'},
    'inquire':  {'en': 'the local customs', 'cn': '当地的风俗习惯'},
    'opinion':  {'en': 'your recent short story', 'cn': '你最近的短篇小说'},
    'thanks':   {'en': 'my preparation for the speech contest', 'cn': '我为演讲比赛所做的准备'},
    'congrats': {'en': 'the English speech contest', 'cn': '英语演讲比赛'},
    'apology':  {'en': 'the delay in returning your book', 'cn': '归还你的书延误了'},
    'complaint': {'en': 'the laptop I purchased', 'cn': '我购买的笔记本电脑'},
}

# 逐信默认词覆盖（2026-12-11「默认模板太僵硬」）：只覆盖与本型语境冲突的全局词，
# 未列出的 token 仍走 func_defaults。课题卡/句池不受影响——此处只供整信渲染/复制。
LETTER_DEFS = {
    'invite': {
        'gain':    {'en': 'practise public speaking', 'cn': '练习公众演讲'},
        'task':    {'en': 'watch other contestants', 'cn': '观摩其他选手'},
        'benefit': {'en': 'build up your confidence', 'cn': '树立你的信心'},
    },
    'congrats': {
        'achievement': {'en': 'the final round', 'cn': '决赛'},
        'quality':     {'en': 'perseverance and talent', 'cn': '毅力与才华'},
    },
    'intro': {
        'audience': {'en': 'visitors', 'cn': '参观者'},
        'need':     {'en': 'learn about traditional culture', 'cn': '了解传统文化'},
    },
}

# ---------------------------------------------------------------- 场景范文（同一骨架）
SKELETON_VARIANTS = {
    'notice': [{
        'id': 'recruit',
        'name': '招募志愿者',
        'note': '2015 真题式（招募夏令营志愿者）：每句都出自你已背的通知类句库，只是把槽填成了具体内容——'
                '不新增任何必背句。落款写组织名（如 the Student Union），不写人名。',
        'title': 'NOTICE',
        'rows': [
            ['p1s1#2',
             'We greatly appreciate all students for sparing your precious time to pay attention to this notice.',
             '我们十分感谢全体同学抽出宝贵时间关注本通知。'],
            ['p1s2#2',
             'In order to recruit volunteers for the summer camp, our school has decided to issue the following notice.',
             '为招募夏令营志愿者，学校决定发布以下通知。'],
            ['p2s1#2',
             'As for the planned event, the main arrangements are as follows.',
             '本次活动的具体安排如下。'],
            ['p2_notice_s2#1',
             'One point worth noting is that the volunteer training will take place at the Student Center, which is convenient for all volunteers.',
             '值得注意的一点是，志愿者培训将在学生活动中心举行，全体志愿者前往都很方便。'],
            ['p2_notice_s3#0',
             'Equally importantly, the core agenda of the program will center around camp guidance, team activities and daily care for children, '
             'all of which align closely with the overarching theme.',
             '同样重要的是，本次活动的核心内容将围绕营地引导、团队活动和儿童的日常照护展开，均与总体目标高度契合。'],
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
            '我们十分感谢全体同学抽出宝贵时间关注本通知。为招募夏令营志愿者，学校决定发布以下通知。',
            '本次活动的具体安排如下。值得注意的一点是，志愿者培训将在学生活动中心举行，全体志愿者前往都很方便。'
            '同样重要的是，本次活动的核心内容将围绕营地引导、团队活动和儿童的日常照护展开，均与总体目标高度契合。'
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
            ['p2s1#0',
             'To be more specific, several aspects of this matter warrant your attention.',
             '具体而言，此事有几个方面值得你关注。'],
            ['p2_intro_s2#1',
             'One point worth noting is that the novel mainly involves a simple plot and plain language, '
             'aiming to leave readers with a lasting impression.',
             '值得注意的一点是，这部小说情节简单、语言平实，目的在于给读者留下持久的印象。'],
            ['p2_intro_s3#0',
             'Equally importantly, it encompasses a moving story of an old fisherman, '
             'thereby empowering readers to gain a deeper understanding of perseverance.',
             '同样重要的是，它包含一个老渔夫的动人故事，使读者能够更深入地理解坚持的意义。'],
            ['p2_intro_s4#0',
             'Finally, these compelling features render the novel an ideal candidate for readers striving to rebuild their confidence.',
             '最后，这些特点使这部小说成为希望重建信心的读者的理想选择。'],
            ['p3#4',
             'I sincerely hope that you will give it a try and experience its distinct charm.',
             '我由衷希望你能读一读，亲自体会它的独特魅力。'],
            ['',
             'Please do not hesitate to contact me should you require any additional information or guidance.',
             '若需要任何进一步的信息或指引，请随时与我联系。'],
        ],
        'cn_paras': [
            '希望收到此信时你一切安好。在这封信里，我想把《老人与海》作为一个很好的选择介绍给你。',
            '具体而言，此事有几个方面值得你关注。值得注意的一点是，这部小说情节简单、语言平实，目的在于给读者留下持久的印象。'
            '同样重要的是，它包含一个老渔夫的动人故事，使读者能够更深入地理解坚持的意义。'
            '最后，这些特点使这部小说成为希望重建信心的读者的理想选择。',
            '我由衷希望你能读一读，亲自体会它的独特魅力。若需要任何进一步的信息或指引，请随时与我联系。',
        ],
    }],
}

# ---------------------------------------------------------------- 公私二分判定（讲义 §2.1）
# 讲义原文：「根据收信人进行分类，认识收件人称之私人信件；不认识收件人称之公务信函。
# 二者仅在称呼和第一段是否需要自我介绍上有区别。」——其余全同。
PUBLIC_PRIVATE_STEP = {
    'no': 2,
    'name': '公私判定（写信前先判这一步）',
    'body': '除称呼和首句身份外，两种信完全一样。',
    'layout': 'compare',
    'compare': {
        'heads': ['私人信函', '公务信函'],
        'rows': [
            ['收信人', '认识你：同学 / 朋友 / 已有往来', '不认识你：教授 / 校长 / 机构 / 编辑'],
            ['称呼', 'Dear Bob, / Dear Mr. Smith,', 'Dear Professor, / Dear Sir or Madam,'],
            ['第一段首句', '不写自我介绍，直接进来意句', '必须补一句身份'],
            ['身份句（仅公务）', '——', 'I am an undergraduate at a university, majoring in Computer Science. / On behalf of the Students\' Union, I am writing to invite you to serve as a judge for our English speech contest.'],
        ],
        'same': '除称呼和这一句身份外，两种信完全一样——骨架、过渡句、三个衔接词、收尾全部通用。',
    },
}

# 其它步骤的排版覆盖（按 name 匹配，幂等）。
# 只改展示文案/结构，不动 letters 正文句子。
STEP_OVERRIDES = {
    '称呼（补充，原文未含）': {
        'body': '顶格写，称呼后用<b>逗号</b>，不用冒号。具体称呼见下一步的公私判定表。',
    },
    '第二段（2~4 句，约 55 词）': {
        'body': '先用<b>通用过渡句</b>引出，再用三个固定衔接词展开：'
                '<b>One point worth noting is that</b> → <b>Equally importantly,</b> → <b>Finally,</b>。'
                '每个衔接词后写<b>两句</b>：第一句给具体内容，第二句说效果或影响'
                '（By doing so / This will / 结果陈述）。句子可跨类型混用。',
    },
}

# 骨架句位顺序（测试 / 校验用）
SLOTS = ['背景句', '来意句', '过渡句', '要点①', '要点②', '要点③', '收尾①', '收尾②']
LINKER_1 = 'One point worth noting is that'
LINKER_2 = 'Equally importantly,'
LINKER_3 = 'Finally,'
