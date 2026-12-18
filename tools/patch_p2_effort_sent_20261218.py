# -*- coding: utf-8 -*-
'''第二段句池 2026-12-18：补「努力/投入型」垫底句（幂等）。

背景：第三段四套骨架都收在投入/努力（With such steps in place / efforts ... directed /
are pursued），二段必须给一句「已经发生的投入事实」垫底，三段才有回指。
只追加两条新句 + 给已有「公共投入」打 effort 标记，不插队、不动 f:tag 引用。
'''
import io
import json
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(ROOT, 'pwa', 'data', 'writing_templates.json')

NEW = [
    {'en': 'Authorities have rolled out a series of measures to make {{topic}} easier to access.',
     'cn': '有关部门陆续推出了一系列措施，让 {{topic}} 更容易获得。',
     'freq': 3, 'tag': '措施落地', 'fit': 29, 'cat': '供给与政策', 'effort': True},
    {'en': 'Sustained investment has built the facilities and services that {{topic}} now depends on.',
     'cn': '持续的投入建起了 {{topic}} 如今所依赖的设施与服务。',
     'freq': 3, 'tag': '持续投入', 'fit': 28, 'cat': '供给与政策', 'effort': True},
]
EFFORT_TAGS = ('公共投入', '措施落地', '持续投入')
TIP_NEW = ('第 3 条要接第三段「With such steps in place」时，挑带「努力·垫底」徽标的句子'
           '（公共投入 / 措施落地 / 持续投入）：用现在完成时写已经发生的投入，三段才接得住；'
           '前两条照旧写钱 / 技术 / 观念，别也写成努力。')
DESC = '供给方扩产，或政策托底（带「努力·垫底」的放二段第 3 条，接第三段 With such steps）'


def main():
    d = json.load(io.open(TPL, encoding='utf-8'))
    sec = next(x for x in d['sections'] if x['id'] == 'para2_why')
    sents = sec['sentences']
    have = {x['tag']: x for x in sents}
    for rec in NEW:
        if rec['tag'] in have:
            assert have[rec['tag']]['en'] == rec['en'], 'tag 冲突：' + rec['tag']
            continue
        sents.append(dict(rec))
    for x in sents:
        if x['tag'] in EFFORT_TAGS:
            x['effort'] = True
    n = len(sents)
    assert n == 62, '句池应为 62 条，实际 %d' % n

    # 文案里的旧数字（58）随条数更新
    sec['subtitle'] = '不背整段：1 句引入 + 从下面 %d 条机制里挑 3 条（每条都是一个完整原因）' % n
    tips = [t.replace('不要 58 条都写', '不要 %d 条都写' % n) for t in sec['tips']]
    if TIP_NEW not in tips:
        tips.append(TIP_NEW)
    sec['tips'] = tips
    for g in sec['pool_groups']:
        if g['name'] == '供给与政策':
            g['desc'] = DESC

    # 幂等校验：effort 句 3 条、新句字段齐
    eff = [x['tag'] for x in sents if x.get('effort')]
    assert sorted(eff) == sorted(EFFORT_TAGS), eff
    for rec in NEW:
        got = next(x for x in sents if x['tag'] == rec['tag'])
        assert got['en'] == rec['en'] and got['effort'] is True

    with io.open(TPL, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('第二段句池：%d 条；努力·垫底 %d 条（%s）' % (n, len(eff), ' / '.join(eff)))


if __name__ == '__main__':
    main()
