# -*- coding: utf-8 -*-
"""chart_dynamic 补两套纯数据图骨架：④两线都在降、⑤起伏波动。
不恢复任何图画/漫画/双图骨架。demo 为自编示例（历年真题无对应走势），标注「示例」。幂等。
字段对齐现有骨架：label/years/en/cn/struct/alts/demo/sents_alt。
"""
import io, json

ENC = 'utf-8'
TPL = 'pwa/data/writing_templates.json'

TRANS_SENT = [['It is apparent from the statistics that ', 'trans'], ['{{phenomenon}}', 'o'], ['.', '']]

def sent(parts):
    return parts + ['.']

def build():
    sk_down = {
        'label': '④ 两条线（都在降）',
        'years': '示例',
        'en': ('The {{chart}} chart above clearly illustrates the changes in {{topic}} from {{time1}} to {{time2}}, '
               'during which both witnessed a steady downward trend. To be specific, {{item1}} decreased markedly '
               'from {{num1}} to {{num2}}. Meanwhile, {{item2}} fell modestly from {{num3}} to {{num4}} during the '
               'same period. It is apparent from the statistics that {{phenomenon}}.'),
        'cn': ('上述 {{chart}} 图展示了 {{time1}} 至 {{time2}} 年间 {{topic}} 的变化，两者均呈稳步下降趋势。'
               '具体而言，{{item1}} 从 {{num1}} 明显降至 {{num2}}。与此同时，{{item2}} 同期仅从 {{num3}} 小幅降至 {{num4}}。'
               '从这些数据可以明显看出，{{phenomenon}}。'),
        'struct': [
            [['The {{chart}} chart above', 't'], [' illustrates', 'p'], [' the changes in {{topic}}', 'o'],
             [' from {{time1}} to {{time2}}', 'o'], [', during which ', 'trans'], ['both', 't'],
             [' witnessed a steady downward trend', 'p'], ['.', '']],
            [['To be specific', 'trans'], [', {{item1}}', 't'], [' decreased markedly', 'p'],
             [' from {{num1}} to {{num2}}', 'o'], ['.', '']],
            [['Meanwhile', 'trans'], [', {{item2}}', 't'], [' fell modestly', 'p'],
             [' from {{num3}} to {{num4}}', 'o'], [' during the same period', 'o'], ['.', '']],
            TRANS_SENT,
        ],
        'alts': {
            'decreased markedly': 'declined sharply / fell significantly',
            'fell modestly': 'declined slightly / dropped gently',
            'steady downward trend': 'consistent downward trend',
        },
        'demo': ("示例：The line chart above clearly illustrates the changes in newspaper circulation from 2010 to 2020, "
                 "during which both witnessed a steady downward trend. To be specific, print circulation decreased markedly "
                 "from 3 million to 0.8 million. Meanwhile, digital subscriptions fell modestly from 2 million to 1.5 million "
                 "during the same period. It is apparent from the statistics that traditional media is losing ground to new platforms."),
        'sents_alt': [
            {'idx': 3, 'tag': '开头总结句 · 填槽池',
             'tips': '固定骨架是 It is apparent from the statistics that，后面换成一句「社会现象」总结；不要复述百分比。',
             'alts': [
                 {'en': 'It is apparent from the statistics that traditional reading habits are giving way to digital ones.',
                  'cn': '从这些数据可以明显看出，传统阅读习惯正让位于数字化方式。'},
                 {'en': 'It is apparent from the statistics that the decline reflects a broader shift in how people spend their time.',
                  'cn': '从这些数据可以明显看出，这一下降反映出人们时间分配方式的整体转变。'},
             ]},
        ],
    }
    sk_fluc = {
        'label': '⑤ 起伏波动（单线图）',
        'years': '示例',
        'en': ('The {{chart}} chart above clearly illustrates the changes in {{topic}} from {{time1}} to {{time2}}, '
               'during which it rose to a peak and then fell back. To be specific, the figure climbed from {{num1}} '
               'to a peak of {{num2}}, before declining to {{num3}} by {{time2}}. '
               'It is apparent from the statistics that {{phenomenon}}.'),
        'cn': ('上述 {{chart}} 图展示了 {{time1}} 至 {{time2}} 年间 {{topic}} 的变化，其间先升至高点后回落。'
               '具体而言，该数据从 {{num1}} 升至峰值 {{num2}}，随后回落至 {{time2}} 年的 {{num3}}。'
               '从这些数据可以明显看出，{{phenomenon}}。'),
        'struct': [
            [['The {{chart}} chart above', 't'], [' illustrates', 'p'], [' the changes in {{topic}}', 'o'],
             [' from {{time1}} to {{time2}}', 'o'], [', during which ', 'trans'], ['it', 't'],
             [' rose to a peak and then fell back', 'p'], ['.', '']],
            [['To be specific', 'trans'], [', the figure', 't'], [' climbed', 'p'],
             [' from {{num1}}', 'o'], [' to a peak of {{num2}}', 'o'], [', before declining to {{num3}} by {{time2}}', 'o'], ['.', '']],
            TRANS_SENT,
        ],
        'alts': {
            'rose to a peak and then fell back': 'peaked and then declined / rose before dipping',
            'climbed': 'rose / increased',
            'before declining to': 'before dropping to / then falling to',
        },
        'demo': ("示例：The line chart above clearly illustrates the changes in daily screen time among teenagers from 2018 to 2022, "
                 "during which it rose to a peak and then fell back. To be specific, the figure climbed from 3 hours to a peak of "
                 "5.5 hours, before declining to 4 hours by 2022. It is apparent from the statistics that awareness of screen "
                 "overuse has begun to take effect."),
        'sents_alt': [
            {'idx': 2, 'tag': '开头总结句 · 填槽池',
             'tips': '固定骨架是 It is apparent from the statistics that，后面换成一句「社会现象」总结；不要复述数值。',
             'alts': [
                 {'en': 'It is apparent from the statistics that the turning point reflects growing public awareness.',
                  'cn': '从这些数据可以明显看出，这一转折反映出公众意识的提升。'},
                 {'en': 'It is apparent from the statistics that the trend has begun to reverse in recent years.',
                  'cn': '从这些数据可以明显看出，这一趋势近年已开始逆转。'},
             ]},
        ],
    }
    return sk_down, sk_fluc

def main():
    d = json.load(io.open(TPL, encoding=ENC))
    s = next(x for x in d['sections'] if x['id'] == 'chart_dynamic')
    labels = [k['label'] for k in s['skeletons']]
    added = []
    for sk in build():
        if sk['label'] in labels:
            continue
        s['skeletons'].append(sk)
        added.append(sk['label'])
    with io.open(TPL, 'w', encoding=ENC, newline='') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('added:', added)
    print('now:', [k['label'] for k in s['skeletons']])

if __name__ == '__main__':
    main()
