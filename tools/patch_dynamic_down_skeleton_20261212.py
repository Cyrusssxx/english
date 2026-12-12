# -*- coding: utf-8 -*-
"""给 chart_dynamic 补「一升一降（单图）」骨架，修正 2011/2014/2019 年份归属。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL_FP = os.path.join(ROOT, 'pwa', 'data', 'writing_templates.json')
AP_FP = os.path.join(ROOT, 'pwa', 'data', 'writing_apply.json')

SENT1 = 'The {{chart}} chart above illustrates the changes in {{topic}} from {{time1}} to {{time2}}, during which {{item1}} rose most sharply.'
SENT2 = 'To be specific, {{item1}} increased markedly from {{num1}} to {{num2}}.'
SENT3 = 'By contrast, {{item2}} fell from {{num3}} to {{num4}} during the same period.'
SENT4 = 'It is apparent from the statistics that {{phenomenon}}.'
CN1 = '上述 {{chart}} 图展示了 {{time1}} 至 {{time2}} 年间 {{topic}} 的变化，其中 {{item1}} 的上升最为显著。'
CN2 = '具体而言，{{item1}} 从 {{num1}} 明显增至 {{num2}}。'
CN3 = '相比之下，{{item2}} 同期从 {{num3}} 降至 {{num4}}。'
CN4 = '从这些数据可以明显看出，{{phenomenon}}。'


def main():
    tpl = json.load(open(TPL_FP, encoding='utf-8'))
    sec = next(x for x in tpl['sections'] if x['id'] == 'chart_dynamic')
    skels = sec['skeletons']
    up = next(x for x in skels if x['label'].startswith('① 两条线'))
    assert '2011' in up['years'] and '2014' in up['years'] and '2019' in up['years']
    up['years'] = '2010 · 2017 · 2022 · NO7'
    if not any(x['label'] == '⑦ 一升一降（单图）' for x in skels):
        base = skels[0]
        down = {
            'label': '⑦ 一升一降（单图）',
            'years': '2011 · 2014 · 2019',
            'en': ' '.join([SENT1, SENT2, SENT3, SENT4]),
            'cn': ''.join([CN1, CN2, CN3, CN4]),
            'struct': [base['struct'][0], base['struct'][1],
                       [['By contrast', 'trans'], [', {{item2}}', 't'], [' fell', 'p'],
                        [' from {{num3}} to {{num4}}', 'o'], [' during the same period', 'o'], ['.', '']],
                       base['struct'][3]],
            'alts': dict(base.get('alts') or {}, **{'By contrast': 'In contrast / Conversely'}),
            'demo': ('The bar chart above illustrates the changes in the market shares of Chinese, Japanese and American car brands '
                     'from 2008 to 2009, during which Chinese brands rose most sharply. To be specific, Chinese brands increased '
                     'markedly from 26% to 31%. By contrast, Japanese brands fell from 35% to 26% during the same period. '
                     'It is apparent from the statistics that domestic brands are gaining ground at the expense of Japanese brands.'),
            'sents_alt': json.loads(json.dumps(base.get('sents_alt') or [], ensure_ascii=False)),
        }
        skels.append(down)

    with open(TPL_FP, 'w', encoding='utf-8', newline='') as f:
        f.write(json.dumps(tpl, ensure_ascii=False, indent=1).replace('\n', '\r\n') + '\r\n')

    ap = json.load(open(AP_FP, encoding='utf-8'))
    n = 0
    for y, v in ap.items():
        for k in v.get('key_phrases', []):
            if '③ 一升一降' in k.get('src', ''):
                k['src'] = k['src'].replace('③ 一升一降', '⑦ 一升一降（单图）')
                n += 1
    with open(AP_FP, 'w', encoding='utf-8', newline='') as f:
        json.dump(ap, f, ensure_ascii=False, indent=1)
    print('骨架 %d 套；关键句型 src 修正 %d 条' % (len(skels), n))


if __name__ == '__main__':
    main()
