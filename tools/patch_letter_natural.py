# -*- coding: utf-8 -*-
"""整信默认模板去僵硬：句子与逐信默认词定点补丁（幂等）。

2026-12-11：整信默认填词后暴露的僵硬点：
  - advice 三要点全说 take an online course / this habit（重复到不能背）
  - invite 开头邀请一次、要点再邀请一次；话题是演讲比赛却讲 translation techniques
  - intro 手工艺展被写成「a meaningful cause / concept」别扭
  - apology 要点③和收尾都说 take immediate steps（同义反复）
  - notice 开头「感谢大家抽时间关注本通知」是中文通知腔直译
  - 8/10 型开头一律 I hope this message finds you well.
改法：句子定点替换（真源 letter_skeleton.py + p2_effect.py），逐信词用新表
LETTER_DEFS 覆盖（不动全局 FUNC_DEFAULTS，功能句卡/句池不受影响）。
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sub(path, old, new, times=1):
    s = io.open(path, encoding='utf-8').read()
    n = s.count(old)
    if n == 0:
        # 幂等：新串已在且旧串不在 → 跳过
        if new in s:
            return 0
        raise SystemExit('MISS %s: %s' % (os.path.basename(path), old[:70]))
    if n != times:
        raise SystemExit('COUNT %s=%d expect %d: %s' % (os.path.basename(path), n, times, old[:70]))
    io.open(path, 'w', encoding='utf-8', newline='').write(s.replace(old, new))
    return n


SK = os.path.join(ROOT, 'tools', 'letter_skeleton.py')
P2 = os.path.join(ROOT, 'tools', 'p2_effect.py')
n = 0

# ---- A. 开头问候按信型差异化（4 型换掉，其余保留通用句）----
n += sub(SK,
         "['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],\n            ['p1s2#9',",
         "['p1s1#0', 'I hope you are finding your studies rewarding.', '希望你近来学习顺利。'],\n            ['p1s2#9',")
n += sub(SK,
         "['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],\n            ['p1s2#6',",
         "['p1s1#0', 'I hope this letter finds you in good spirits.', '希望你收到这封信时心情愉快。'],\n            ['p1s2#6',")
n += sub(SK,
         "['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],\n            ['p1s2#7',",
         "['p1s1#0', 'I trust this message reaches you in high spirits.', '相信你读到这封信时正意气风发。'],\n            ['p1s2#7',")
n += sub(SK,
         "['p1s1#0', 'I hope this message finds you well.', '希望收到此信时你一切安好。'],\n            ['p1s2#3',",
         "['p1s1#0', 'I hope this finds you well.', '希望你一切都好。'],\n            ['p1s2#3',")

# ---- B. notice 中文通知腔开头 ----
n += sub(SK,
         "['p1s1#2', 'We greatly appreciate all students for sparing your precious time to pay attention to this notice.', '我们十分感谢全体同学抽出宝贵时间关注本通知。'],",
         "['p1s1#2', 'Please be informed of the following arrangements concerning {{topic}}.', '现将与{{topic}}有关的具体安排通知如下。'],")

# ---- C. apology 收尾去掉与要点③重复的 take immediate steps ----
n += sub(SK,
         "['', 'I will take immediate and rigorous steps to ensure that such an error never recurs in the future.', '我将立即采取严密举措，确保今后绝不再发生类似差错。'],",
         "['', 'Please let me know how I can make it up to you.', '请告诉我该如何弥补。'],")

# ---- D. cn_paras 同步（开头三处 + notice + apology）----
n += sub(SK, '希望收到此信时你一切安好。我想就{{topic}}提几点建议', '希望你近来学习顺利。我想就{{topic}}提几点建议')
n += sub(SK, '希望收到此信时你一切安好。很高兴邀请你参加{{topic}}。', '希望你收到这封信时心情愉快。很高兴邀请你参加{{topic}}。')
n += sub(SK, '希望收到此信时你一切安好。请允许我对你取得的骄人成绩', '相信你读到这封信时正意气风发。请允许我对你取得的骄人成绩')
n += sub(SK, '希望收到此信时你一切安好。请接受我为{{topic}}给你带来的不便', '希望你一切都好。请接受我为{{topic}}给你带来的不便')
n += sub(SK, '我们十分感谢全体同学抽出宝贵时间关注本通知。为进一步推动{{topic}}', '现将与{{topic}}有关的具体安排通知如下。为进一步推动{{topic}}')
n += sub(SK, '我将立即采取严密举措，确保今后绝不再发生类似差错。我由衷祈求你的谅解', '请告诉我该如何弥补。我由衷祈求你的谅解')

# ---- E. 第二段三要点：advice 拆成三个不同动作 ----
n += sub(P2,
         "('One point worth noting is that you would do well to {{task}}. By doing so, you can grasp {{detail}} more clearly.',\n         '值得注意的一点是，你最好{{task}}。这样你就能更清楚地理解{{detail}}。'),\n        ('Equally importantly, it is advisable to {{task}} on a regular basis. This will help you make steady progress.',\n         '同样重要的是，建议定期{{task}}。这会帮你稳步进步。'),\n        ('Finally, you might as well stick to this habit for a month. You are bound to make remarkable progress.',\n         '最后，你不妨把这个习惯坚持一个月。你必将取得显著进步。'),",
         "('One point worth noting is that reading English articles daily can build up your vocabulary. By doing so, you grasp the key expressions faster.',\n         '值得注意的一点是，每天读英语文章能积累词汇。这样你能更快掌握关键表达。'),\n        ('Equally importantly, keeping a translation journal helps you notice your weak points. This will help you make steady progress.',\n         '同样重要的是，坚持写翻译日记能让你发现薄弱环节。这会帮你稳步进步。'),\n        ('Finally, you might as well ask your teacher for feedback. You will soon notice a real difference.',\n         '最后，你不妨请老师给些反馈。你很快就能看到实实在在的变化。'),")

# ---- F. invite 要点②去掉重复邀请，换演讲比赛语境 ----
n += sub(P2,
         "('One point worth noting is that I would be delighted to invite you to {{join}} {{topic}}. You will have a chance to {{gain}}.',\n         '值得注意的一点是，我很高兴邀请你{{join}}{{topic}}。你将有机会{{gain}}。'),",
         "('One point worth noting is that {{topic}} features speeches and a discussion. You will have a chance to {{gain}}.',\n         '值得注意的一点是，{{topic}}设有演讲和讨论环节。你将有机会{{gain}}。'),")

# ---- G. intro 要点①：手工艺展不写成「有意义的事业/概念」 ----
n += sub(P2,
         "('One point worth noting is that {{topic}} represents {{subject}}, a concept known for its {{feature}}. It stands out in many ways.',\n         '值得注意的一点是，{{topic}}代表{{subject}}，这是一个以{{feature}}著称的概念。它在很多方面都出众。'),",
         "('One point worth noting is that {{topic}} is a showcase of {{feature}}. It offers a close look at traditional crafts.',\n         '值得注意的一点是，{{topic}}是展示{{feature}}的窗口。它能让人近距离观赏传统工艺。'),")

print('句子替换 %d 处' % n)
