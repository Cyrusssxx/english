# -*- coding: utf-8 -*-
'''第三段骨架 2026-12-18：新增「② 现状版 · 分布与取向」，排列改为 正面 → 现状 → 双面 → 负面。幂等。

背景：静态分布 / 因素排序 / 目的占比题（真题 8/17、押题 9/22）既无上升趋势也非负面，
套 ①「profound significance」或 ③「gains and costs」都是硬造褒贬。补一套中性现状骨架，
负面版挪到最后。只改展示层 skeletons 顺序 + 文案，不动 apply 链路按 id 取的 section。
'''
import io
import json
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(ROOT, 'pwa', 'data', 'writing_templates.json')

CUR = {
    'label': '② 现状版 · 分布与取向',
    'years': '静态分布 / 因素排序 / 目的占比：2015 花销、2016 旅游目的、2018 餐厅因素、2020 手机阅读、'
             '2021 锻炼方式、2024 劳动课、2025 老年休闲、2026 户外活动',
    'en': 'On balance, the figures offer a clear picture of {{topic}}. '
          'Acting on these findings, efforts in {{field}} can be directed where they matter most.',
    'cn': '总的来说，这些数据清晰呈现了 {{topic}} 的现状。'
          '基于这些发现，{{field}} 方面的投入才能落到最需要的地方。',
    'struct': [
        [['On balance', 'trans'], [', the figures', 't'], [' offer', 'p'],
         [' a clear picture of {{topic}}', 'o'], ['.', '']],
        [['Acting on these findings', 'trans'], [', efforts in {{field}}', 't'], [' can be directed', 'p'],
         [' where they matter most', 'o'], ['.', '']],
    ],
    'alts': {
        'a clear picture of': 'an outline of / a clear view of',
        'Acting on these findings': 'Building on what the figures show / With these findings in mind',
        'can be directed where they matter most': 'can be targeted at what people value most',
    },
    'demo': '拼法：立场（{{topic}} 按题目填）→ 从句池挑 1~2 句对策 → 收束把投入落到数据指向的重点；不硬贴好坏。',
    'sents_alt': [
        {'idx': 0, 'tag': '第三段立场', 'tips': '现状分布题开场：先客观呈现分布，不硬贴好坏', 'alts': [
            {'en': 'On balance, the figures show clearly what {{topic}} looks like today.',
             'cn': '总的来说，这些数据清晰展示了 {{topic}} 当下的现状。'},
            {'en': 'Taken as a whole, the figures reveal the current state of {{topic}}.',
             'cn': '综合来看，这些数据揭示了 {{topic}} 的现状。'},
        ]},
        {'idx': 1, 'tag': '第三段收尾', 'tips': '收束回扣对策：把投入对准数据里最看重的那几项', 'alts': [
            {'en': 'With these findings in view, efforts in {{field}} can go where they are needed most.',
             'cn': '看清这些发现，{{field}} 方面的投入就能用到最需要的地方。'},
            {'en': 'If efforts in {{field}} follow these findings, support will reach the people who need it most.',
             'cn': '如果 {{field}} 方面的投入能依这些发现而行，支持就能落到最需要的人身上。'},
        ]},
    ],
}

YEARS = {
    '正面版': '上升 / 普及类：2010 手机用户、2013 兼职比例、2017 博物馆、2022 快递量、2023 健康素养',
    '现状版': CUR['years'],
    '双面版': '一升一降 / 有得有失：2011 品牌份额、2014 城乡人口、2019 毕业去向；押题 NO14 老龄化、NO15 线上线下占比',
    '负面版': '负面 / 低值突出：2012 员工满意度，或数据里出现负增长',
}
LABEL = {
    '正面版': '① 正面版 · 共识与意义',
    '现状版': '② 现状版 · 分布与取向',
    '双面版': '③ 双面版 · 利弊并陈',
    '负面版': '④ 负面版 · 问题要治',
}


def kind_of(label):
    for k in YEARS:
        if k in (label or ''):
            return k
    return None


def main():
    d = json.load(io.open(TPL, encoding='utf-8'))
    sec = next(x for x in d['sections'] if x['id'] == 'para3_positive')
    old = sec.get('skeletons') or []
    cards = {}
    for k in old:
        kk = kind_of(k.get('label'))
        assert kk and kk not in cards, '骨架卡标签异常: %r' % k.get('label')
        cards[kk] = k
    for need in ('正面版', '双面版', '负面版'):
        assert need in cards, '缺少骨架卡: ' + need
    cur = cards.get('现状版') or dict(CUR)
    # 现状版正文/结构/升级项始终与脚本一致（防止只改标题）
    for f in ('en', 'cn', 'struct', 'alts', 'demo', 'sents_alt'):
        cur[f] = json.loads(json.dumps(CUR[f], ensure_ascii=False))
    cards['现状版'] = cur
    # 保证键顺序：正面 → 现状 → 双面 → 负面
    out = []
    for kk in ('正面版', '现状版', '双面版', '负面版'):
        c = cards[kk]
        ordered = {'label': LABEL[kk], 'years': YEARS[kk]}
        for f in c:
            if f not in ordered:
                ordered[f] = c[f]
        assert ordered['en'], kk
        out.append(ordered)
    sec['skeletons'] = out

    sec['title'] = '第三段 · 立场 + 对策（四套骨架选一）'
    sec['subtitle'] = '正面 / 现状 / 双面 / 负面四套骨架并列，下面一份句池四套通用'
    tips = sec.get('tips') or []
    new_tips = []
    for t in tips:
        if '按题目极性选一套' in t or '按题目走势选一套' in t or '四套骨架按题目' in t:
            t = '四套骨架按题目走势选一套，不要混用：上升/普及选①，静态分布/因素排序选②，一升一降/有得有失选③，真负面选④。'
        elif '三套拼起来' in t or '四套拼起来' in t or '三套骨架' in t:
            t = '骨架只给首尾两句，中间对策从句池挑 1~2 句，四套拼起来约 45~70 词。'
        new_tips.append(t)
    sec['tips'] = new_tips

    rules = d['intro']['rules']
    for i, r in enumerate(rules):
        if r.startswith('第三段（建议）'):
            rules[i] = '第三段（建议）：按走势从四套骨架选一套，骨架句 + 句池挑 1~2 句 ≈ 50~60 词'

    # 校验：四套拼回 en 完整、首尾两句
    for c in out:
        s = [x for x in c['en'].replace('. ', '.\n').split('\n') if x.strip()]
        assert len(s) == 2, (c['label'], len(s))
        st = ''.join(p[0] for row in c['struct'] for p in row)
        assert st == c['en'].replace('. ', '.'), 'struct 与 en 不一致: ' + c['label']

    with io.open(TPL, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('第三段骨架已排为：' + ' → '.join(c['label'] for c in out))
    for c in out:
        print('  %s ｜ %s' % (c['label'], c['years']))


if __name__ == '__main__':
    main()
