# -*- coding: utf-8 -*-
"""chart_dynamic 补一套「⑥ 一升一平（单图）」骨架：一条涨、另一条几乎不变。
字段对齐现有骨架：label/years/en/cn/struct/alts/demo/sents_alt。幂等。
同时更新 chart_dynamic.note 的选骨架指引。
"""
import io, json

ENC = 'utf-8'
TPL = 'pwa/data/writing_templates.json'

TRANS_SENT = [['It is apparent from the statistics that ', 'trans'], ['{{phenomenon}}', 'o'], ['.', '']]


def build():
    return {
        'label': '⑥ 一升一平（单图）',
        'years': '示例',
        'en': ('The {{chart}} chart above clearly illustrates the changes in {{topic}} from {{time1}} to {{time2}}, '
               'during which {{item1}} rose steadily while {{item2}} remained almost unchanged. To be specific, '
               '{{item1}} increased markedly from {{num1}} to {{num2}}. Meanwhile, {{item2}} edged up only slightly '
               'from {{num3}} to {{num4}} during the same period. It is apparent from the statistics that {{phenomenon}}.'),
        'cn': ('上述 {{chart}} 图展示了 {{time1}} 至 {{time2}} 年间 {{topic}} 的变化，其间 {{item1}} 稳步上升，'
               '而 {{item2}} 几乎保持不变。具体而言，{{item1}} 从 {{num1}} 明显增至 {{num2}}。与此同时，'
               '{{item2}} 同期仅从 {{num3}} 微升至 {{num4}}。从这些数据可以明显看出，{{phenomenon}}。'),
        'struct': [
            [['The {{chart}} chart above', 't'], [' clearly illustrates', 'p'], [' the changes in {{topic}}', 'o'],
             [' from {{time1}} to {{time2}}', 'o'], [', during which ', 'trans'], ['{{item1}}', 't'],
             [' rose steadily', 'p'], [' while ', 'trans'], ['{{item2}}', 't'],
             [' remained almost unchanged', 'p'], ['.', '']],
            [['To be specific', 'trans'], [', {{item1}}', 't'], [' increased markedly', 'p'],
             [' from {{num1}} to {{num2}}', 'o'], ['.', '']],
            [['Meanwhile', 'trans'], [', {{item2}}', 't'], [' edged up only slightly', 'p'],
             [' from {{num3}} to {{num4}}', 'o'], [' during the same period', 'o'], ['.', '']],
            TRANS_SENT,
        ],
        'alts': {
            'illustrates the changes in': 'shows the changes in / presents the changes in',
            'rose steadily': 'increased steadily / climbed gradually',
            'remained almost unchanged': 'stayed almost flat / remained virtually unchanged',
            'increased markedly': 'rose sharply / climbed significantly',
            'edged up only slightly': 'rose only slightly / increased marginally',
            'Meanwhile': 'By comparison / At the same time',
        },
        'demo': ("示例：The bar chart above clearly illustrates the changes in the number of online courses and printed "
                 "textbooks from 2018 to 2022, during which online courses rose steadily while printed textbooks remained "
                 "almost unchanged. To be specific, online courses increased markedly from 1,200 to 4,800. Meanwhile, "
                 "printed textbooks edged up only slightly from 2,000 to 2,150 during the same period. It is apparent "
                 "from the statistics that one form of learning has grown rapidly while the other has held steady."),
        'sents_alt': [
            {'idx': 3, 'tag': '开头总结句 · 填槽池',
             'tips': '固定骨架是 It is apparent from the statistics that，后面换成一句「社会现象」总结；不要复述百分比。',
             'alts': [
                 {'en': 'It is apparent from the statistics that one option has grown rapidly while the other has held steady.',
                  'cn': '从这些数据可以明显看出，一种选择快速增长，而另一种基本保持稳定。'},
                 {'en': 'It is apparent from the statistics that the gap between the two has widened noticeably.',
                  'cn': '从这些数据可以明显看出，两者之间的差距已明显拉大。'},
             ]},
        ],
    }


def main():
    d = json.load(io.open(TPL, encoding=ENC))
    s = next(x for x in d['sections'] if x['id'] == 'chart_dynamic')
    labels = [k['label'] for k in s['skeletons']]
    sk = build()
    added = []
    if sk['label'] in labels:
        s['skeletons'][labels.index(sk['label'])] = sk
    else:
        s['skeletons'].append(sk)
        added.append(sk['label'])
    s['note'] = ('先认走势再选骨架：两线同涨 ① / 同降 ④；单线平稳上行 ②；一升一降 ③；一升一平（一条涨、另一条几乎不变）⑥；'
                 '单线起伏 ⑤；三个事物只写对比最鲜明的两个，第三个放句池补。字数够时可在段末补 '
                 'It is apparent from the statistics that {{phenomenon}}. 开头最后一句固定用 '
                 'It is apparent from the statistics that + {{phenomenon}}，点句子气泡可从填槽池挑一句换掉。')
    with io.open(TPL, 'w', encoding=ENC, newline='') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('added:', added)
    print('now:', [k['label'] for k in s['skeletons']])


if __name__ == '__main__':
    main()
