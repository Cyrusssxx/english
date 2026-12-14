# -*- coding: utf-8 -*-
"""把讲义 50 句里的跨题型通用句补进小作文句库（ammo 层）。
幂等。不改 core/must 必背 24 句；只追加 ammo，供整信换句使用。
"""
import io, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'pwa', 'data', 'small_writing.json')

# (bank_id, tag, en, cn) —— en 与 sentence50 原句完全一致
ADD = [
    # 建议 / 请求 / 询问 通用（放 p2s1 过渡后或 p2_*_s2）
    ('p2s1', '讲义·通用过渡', 'It is advisable to {{action}}, which can help you {{benefit}}.',
     '建议你{{action}}，这能帮助你{{benefit}}。'),
    ('p2s1', '讲义·通用过渡', 'Given the fact that {{cause}}, it would be wise for us to {{action}}.',
     '鉴于{{cause}}这一事实，我们{{action}}才是明智的。'),
    ('p2s1', '讲义·通用过渡', 'I wonder if you could {{expect}} so that I can {{gain}}.',
     '不知你能否{{expect}}，以便我能{{gain}}。'),
    ('p2s1', '讲义·通用过渡', 'We could have more chances to {{gain}} if you improve {{topic}}.',
     '如果你改进{{topic}}，我们就能有更多机会{{gain}}。'),
    ('p2s1', '讲义·通用过渡', 'We are in great need of {{subject}}, which can help us {{gain}}.',
     '我们非常需要{{subject}}，它能帮助我们{{gain}}。'),
    # 感谢 / 道歉
    ('p2s1', '讲义·通用过渡', 'Without your generous help, I would not have made such progress in {{field}}.',
     '如果没有你的鼎力相助，我不可能在{{field}}方面取得这样的进步。'),
    ('p2s1', '讲义·通用过渡', 'Without your generous help, I would not have had such a wonderful experience.',
     '如果没有你的鼎力相助，我不可能有如此美好的经历。'),
    ('p2s1', '讲义·通用过渡', 'To make up for it, I am ready to correct the mistake at once.',
     '为了弥补这一点，我愿意立即改正错误。'),
    # 推荐 / 文化
    ('p2s1', '讲义·通用过渡', 'I would highly recommend {{subject}} for its {{advantage}} and {{quality}}.',
     '我强烈推荐{{subject}}，因为它兼具{{advantage}}与{{quality}}。'),
    ('p2s1', '讲义·通用过渡', '{{topic}} allows you to experience different cultures and social customs.',
     '{{topic}}能让你体验不同的文化与社会习俗。'),
]

with io.open(P, encoding='utf-8', newline='') as f:
    data = json.load(f)

bank = next(b for b in data['banks'] if b['id'] == 'p2s1')
have = {it['en'] for it in bank['items']}
added = []
for tag, en, cn in [(a[1], a[2], a[3]) for a in ADD]:
    if en in have:
        continue
    bank['items'].append({'tier': 'ammo', 'tag': tag, 'en': en, 'cn': cn})
    have.add(en)
    added.append(en[:60])

with io.open(P, 'w', encoding='utf-8', newline='') as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
    f.write('\n')

print('added', len(added), 'ammo to p2s1')
for a in added:
    print(' +', a)
