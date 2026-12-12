# -*- coding: utf-8 -*-
"""把 17 篇大作文套用示范同步到 2026-12-12 定稿模板。

  · 第一段：静态图用 presents + takes the lead at + respectively + comes last at +
    It is apparent from the statistics that；动态图用「都在涨 / 一升一降 / 一条线在走」
    三套走势骨架，全部带图表总结句。
  · 第三段：正面版首句改为 there is a growing consensus that … is of profound
    significance to …；2012 负面版不动。
  · 同步 apply_cn / key_phrases / slot_used / slot_phrases / tpl_used / tips /
    tools/apply_plan.json。绝不重跑 build_apply_from_templates.py。
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AP_FP = os.path.join(ROOT, 'pwa', 'data', 'writing_apply.json')
PLAN_FP = os.path.join(ROOT, 'tools', 'apply_plan.json')
WC_RE = re.compile(r'[A-Za-z]')


def wc(text):
    return len([x for x in re.split(r'\s+', (text or '').strip()) if WC_RE.search(x)])


P1 = {
    '2010': (
        'The bar chart above illustrates the changes in mobile-phone subscriptions from 2000 to 2008, during which subscriptions in developing countries rose most sharply. '
        'To be specific, subscriptions in developing countries increased markedly from 0.5 billion to 4 billion. '
        'Meanwhile, subscriptions in developed countries rose modestly from 0.7 billion to 1 billion during the same period. '
        'It is apparent from the statistics that mobile phone use has spread far more rapidly in developing countries.',
        '上述柱状图展示了 2000 至 2008 年间手机用户量的变化，其中发展中国家的手机用户数上升最为显著。'
        '具体而言，发展中国家的手机用户数从 5 亿明显增至 40 亿。'
        '与此同时，发达国家的手机用户数同期仅从 7 亿小幅升至 10 亿。'
        '从这些数据可以明显看出，手机在发展中国家普及得快得多。'),
    '2011': (
        'The bar chart above illustrates the changes in the market shares of Chinese, Japanese and American car brands from 2008 to 2009, during which Chinese brands rose most sharply. '
        'To be specific, Chinese brands increased markedly from 26% to 31%. '
        'By contrast, Japanese brands fell from 35% to 26% during the same period. '
        'It is apparent from the statistics that domestic brands are gaining ground at the expense of Japanese brands.',
        '上述柱状图展示了 2008 至 2009 年间国产、日系与美系汽车品牌市场份额的变化，其中国产品牌的上升最为显著。'
        '具体而言，国产品牌从 26% 明显增至 31%。'
        '相比之下，日系品牌同期从 35% 降至 26%。'
        '从这些数据可以明显看出，国产品牌正在侵蚀日系品牌的市场份额。'),
    '2012': (
        'The table above presents the distribution of employee dissatisfaction in the survey, with the 41-to-50 age group accounting for the largest share. '
        'To be specific, that group takes the lead at 64%, followed by those aged 40 or younger at 33.3%, while the group over 50 comes last at 10%. '
        'It is apparent from the statistics that experienced staff are far less satisfied than their colleagues.',
        '上表呈现了本次调查中员工不满意比例的分布，其中 41 至 50 岁组占比最高。'
        '具体而言，该组以 64% 位居首位，其后是 40 岁及以下组，占 33.3%，而 50 岁以上组则以 10% 位居末位。'
        '从这些数据可以明显看出，资深员工的不满意程度远高于其他同事。'),
    '2013': (
        'The bar chart above illustrates the changes in the proportion of college students taking part-time jobs from the first year to the final year, during which it rose steadily. '
        'To be specific, the figure climbed gradually from 67.77% to 88.24%, showing an increase of 20.47 percentage points. '
        'The rise was modest at first and became marked in the later years. '
        'It is apparent from the statistics that part-time work has become a normal part of student life.',
        '上述柱状图展示了大一至大四期间大学生兼职比例的变化，其间该数据稳步上升。'
        '具体而言，该比例从 67.77% 逐步升至 88.24%，增幅为 20.47 个百分点。'
        '前几年增长温和，后几年才明显加快。'
        '从这些数据可以明显看出，兼职已成为大学生活的常规部分。'),
    '2014': (
        'The bar chart above illustrates the changes in the urban and rural population from 1990 to 2010, during which the urban population rose most sharply. '
        'To be specific, the urban population increased markedly from 300 million to 666 million. '
        'By contrast, the rural population fell from 834 million to 674 million during the same period. '
        'It is apparent from the statistics that the urban population is rising while the rural population is falling.',
        '上述柱状图展示了 1990 至 2010 年间城乡人口的变化，其中城镇人口的上升最为显著。'
        '具体而言，城镇人口从 3 亿明显增至 6.66 亿。'
        '相比之下，乡村人口同期从 8.34 亿降至 6.74 亿。'
        '从这些数据可以明显看出，城镇人口持续增长，而乡村人口不断减少。'),
    '2015': (
        'The pie chart above presents the distribution of Spring Festival spending in the survey, with gifts for family and friends accounting for the largest share. '
        'To be specific, gifts for family and friends take the lead at 40%, followed by dinners with relatives and transportation at 20% and 20% respectively, while other spending comes last at 20%. '
        'It is apparent from the statistics that gifts remain the largest part of festival spending.',
        '上述饼状图呈现了本次调查中春节假期花销的分布，其中给亲友买礼物占比最高。'
        '具体而言，给亲友买礼物以 40% 位居首位，其后是与亲友聚餐和出行，分别占 20% 和 20%，而其他花销则以 20% 位居末位。'
        '从这些数据可以明显看出，礼物仍是节日花销的最大部分。'),
    '2016': (
        'The pie chart above presents the distribution of the purposes of travel in the survey, with appreciating the scenery accounting for the largest share. '
        'To be specific, appreciating the scenery takes the lead at 37%, followed by relieving pressure and other aims at 33% and 15% respectively, while fostering independence comes last at 6%. '
        'It is apparent from the statistics that students mainly travel for enjoyment and relief.',
        '上述饼状图呈现了本次调查中旅游目的的分布，其中欣赏风景占比最高。'
        '具体而言，欣赏风景以 37% 位居首位，其后是缓解压力和其他目的，分别占 33% 和 15%，而锻炼独立性则以 6% 位居末位。'
        '从这些数据可以明显看出，学生旅游主要是为了愉悦和放松。'),
    '2017': (
        'The line chart above illustrates the changes in the number of museums and museum visitors from 2013 to 2015, during which visitor numbers rose most sharply. '
        'To be specific, visitor numbers increased markedly from 640 million to 780 million. '
        'Meanwhile, museum numbers rose modestly from 4,165 to 4,692 during the same period. '
        'It is apparent from the statistics that museum visits have grown much faster than museum numbers.',
        '上述折线图展示了 2013 至 2015 年间博物馆数量与参观人数的变化，其中参观人数的上升最为显著。'
        '具体而言，参观人数从 6.4 亿明显增至 7.8 亿。'
        '与此同时，博物馆数量同期仅从 4165 家小幅升至 4692 家。'
        '从这些数据可以明显看出，参观人数的增长远快于博物馆数量的增长。'),
    '2018': (
        'The pie chart above presents the distribution of the factors consumers weigh when choosing a restaurant in 2017, with distinctive features accounting for the largest share. '
        'To be specific, distinctive features take the lead at 36.3%, followed by service and the dining environment at 26.8% and 23.8% respectively, while other factors come last at 4.7%. '
        'It is apparent from the statistics that distinctive features matter most when people choose a restaurant.',
        '上述饼状图呈现了 2017 年消费者选择餐厅时考虑因素的分布，其中餐厅特色占比最高。'
        '具体而言，餐厅特色以 36.3% 位居首位，其后是服务和就餐环境，分别占 26.8% 和 23.8%，而其他因素则以 4.7% 位居末位。'
        '从这些数据可以明显看出，人们选择餐厅时最看重特色。'),
    '2019': (
        "The bar chart above illustrates the changes in graduates' destinations from 2013 to 2018, during which the share going on to further study rose most sharply. "
        'To be specific, the share going on to further study increased markedly from 26.3% to 34.0%. '
        'By contrast, the employment share fell from 68.1% to 60.7% during the same period. '
        'It is apparent from the statistics that more graduates are choosing further study over immediate employment.',
        '上述柱状图展示了 2013 至 2018 年间毕业生去向的变化，其中升学比例的上升最为显著。'
        '具体而言，升学比例从 26.3% 明显增至 34.0%。'
        '相比之下，就业比例同期从 68.1% 降至 60.7%。'
        '从这些数据可以明显看出，越来越多毕业生选择升学而非直接就业。'),
    '2020': (
        'The pie chart above presents the distribution of the purposes of mobile reading in the survey, with reading for knowledge accounting for the largest share. '
        'To be specific, reading for knowledge takes the lead at 59.5%, followed by killing time and obtaining information at 21.3% and 17.0% respectively, while other purposes come last at 2.2%. '
        'It is apparent from the statistics that gaining knowledge is the main purpose of mobile reading.',
        '上述饼状图呈现了本次调查中手机阅读目的的分布，其中获取知识占比最高。'
        '具体而言，获取知识以 59.5% 位居首位，其后是消磨时间和获取信息，分别占 21.3% 和 17.0%，而其他目的则以 2.2% 位居末位。'
        '从这些数据可以明显看出，获取知识是手机阅读的主要目的。'),
    '2021': (
        "The bar chart above presents the distribution of the ways residents take exercise in the survey, with exercising on one's own accounting for the largest share. "
        "To be specific, exercising on one's own takes the lead at 54.3%, followed by exercising with friends and exercising with family at 47.7% and 23.9% respectively, while team sports come last at 15.8%. "
        'It is apparent from the statistics that most residents prefer to exercise on their own.',
        '上述柱状图呈现了本次调查中居民锻炼方式的分布，其中独自锻炼占比最高。'
        '具体而言，独自锻炼以 54.3% 位居首位，其后是与朋友一起和与家人一起，分别占 47.7% 和 23.9%，而团队项目则以 15.8% 位居末位。'
        '从这些数据可以明显看出，多数居民更愿意独自锻炼。'),
    '2022': (
        'The bar chart above illustrates the changes in express delivery volume from 2018 to 2020, during which the rural figure rose most sharply. '
        'To be specific, the rural figure increased markedly from 12 billion pieces to 30 billion pieces. '
        'Meanwhile, the national total rose modestly from 51 billion pieces to 83 billion pieces during the same period. '
        'It is apparent from the statistics that rural express delivery has become an increasing share of the national total.',
        '上述柱状图展示了 2018 至 2020 年间快递业务量的变化，其中农村快递量的上升最为显著。'
        '具体而言，农村快递量从 120 亿件明显增至 300 亿件。'
        '与此同时，全国总量同期仅从 510 亿件小幅升至 830 亿件。'
        '从这些数据可以明显看出，农村快递业务在全国总量中的比重不断上升。'),
    '2023': (
        'The line chart above illustrates the changes in the health literacy rate of Chinese residents from 2012 to 2021, during which it rose steadily. '
        'To be specific, the figure climbed gradually from 8.80% to 25.40%, showing an increase of 16.60 percentage points. '
        'The rise was modest at first and became marked in the later years. '
        'It is apparent from the statistics that health literacy has improved markedly over the period.',
        '上述折线图展示了 2012 至 2021 年间居民健康素养水平的变化，其间该数据稳步上升。'
        '具体而言，该比例从 8.80% 逐步升至 25.40%，增幅为 16.60 个百分点。'
        '前几年增长温和，后几年才明显加快。'
        '从这些数据可以明显看出，居民健康素养水平在这一时期显著提升。'),
    '2024': (
        'The bar chart above presents the distribution of labour practice course gains in the survey, with gaining relevant knowledge accounting for the largest share. '
        'To be specific, gaining relevant knowledge takes the lead at 91.3%, followed by improving practical ability and obtaining cheerful moods at 84.8% and 54.4% respectively, while enhancing cooperative ability comes last at 32.6%. '
        'It is apparent from the statistics that students value knowledge and practical skills most in labour practice.',
        '上述柱状图呈现了本次调查中劳动实践课收获的分布，其中获得相关知识占比最高。'
        '具体而言，获得相关知识以 91.3% 位居首位，其后是提高实践能力和获得愉悦心情，分别占 84.8% 和 54.4%，而增强合作能力则以 32.6% 位居末位。'
        '从这些数据可以明显看出，学生最看重劳动实践中的知识和实用技能。'),
    '2025': (
        'The bar chart above presents the distribution of the leisure activities of the elderly in the survey, with watching television accounting for the largest share. '
        'To be specific, watching television takes the lead at 90.8%, followed by taking walks and planting flowers at 68.3% and 34.7% respectively, while playing chess comes last at 18.4%. '
        'It is apparent from the statistics that watching television is the most popular leisure activity among the elderly.',
        '上述柱状图呈现了本次调查中老年人休闲活动的分布，其中看电视占比最高。'
        '具体而言，看电视以 90.8% 位居首位，其后是散步和种花，分别占 68.3% 和 34.7%，而下棋则以 18.4% 位居末位。'
        '从这些数据可以明显看出，看电视是老年人最受欢迎的休闲活动。'),
    '2026': (
        'The bar chart above presents the distribution of the perceived benefits of outdoor activities for children in the survey, with satisfying curiosity accounting for the largest share. '
        'To be specific, satisfying curiosity takes the lead at 54.6%, followed by improving observation skills and enhancing physical fitness at 54.5% and 33.2% respectively, while strengthening parent-child interaction comes last at 31.2%. '
        'It is apparent from the statistics that children value curiosity and observation most in outdoor activities.',
        '上述柱状图呈现了本次调查中儿童户外活动益处的分布，其中满足好奇心占比最高。'
        '具体而言，满足好奇心以 54.6% 位居首位，其后是促进观察力和强身健体，分别占 54.5% 和 33.2%，而增强亲子互动则以 31.2% 位居末位。'
        '从这些数据可以明显看出，儿童最看重户外活动中的好奇心和观察力。'),
}

FIELD = {
    '2010': ('daily communication', '日常通信'),
    '2011': ('urban travel', '城市出行'),
    '2013': ("students' career preparation", '学生的职业准备'),
    '2014': ('urban life', '城市生活'),
    '2015': ('family life', '家庭生活'),
    '2016': ('personal well-being', '个人身心健康'),
    '2017': ('public cultural life', '公共文化生活'),
    '2018': ("people's daily choices", '人们的日常选择'),
    '2019': ("graduates' future", '毕业生的未来发展'),
    '2020': ('lifelong learning', '终身学习'),
    '2021': ("people's physical health", '人们的身体健康'),
    '2022': ('rural commerce', '乡村商业'),
    '2023': ('public health', '公共健康'),
    '2024': ('employability', '就业能力'),
    '2025': ('quality of life in later years', '晚年生活质量'),
    '2026': ("children's development", '儿童成长'),
}

PHENOM = {
    '2010': ('mobile phone use has spread far more rapidly in developing countries', '手机在发展中国家普及得快得多'),
    '2011': ('domestic brands are gaining ground at the expense of Japanese brands', '国产品牌正在侵蚀日系品牌的市场份额'),
    '2012': ('experienced staff are far less satisfied than their colleagues', '资深员工的不满意程度远高于其他同事'),
    '2013': ('part-time work has become a normal part of student life', '兼职已成为大学生活的常规部分'),
    '2014': ('the urban population is rising while the rural population is falling', '城镇人口持续增长，而乡村人口不断减少'),
    '2015': ('gifts remain the largest part of festival spending', '礼物仍是节日花销的最大部分'),
    '2016': ('students mainly travel for enjoyment and relief', '学生旅游主要是为了愉悦和放松'),
    '2017': ('museum visits have grown much faster than museum numbers', '参观人数的增长远快于博物馆数量的增长'),
    '2018': ('distinctive features matter most when people choose a restaurant', '人们选择餐厅时最看重特色'),
    '2019': ('more graduates are choosing further study over immediate employment', '越来越多毕业生选择升学而非直接就业'),
    '2020': ('gaining knowledge is the main purpose of mobile reading', '获取知识是手机阅读的主要目的'),
    '2021': ('most residents prefer to exercise on their own', '多数居民更愿意独自锻炼'),
    '2022': ('rural express delivery has become an increasing share of the national total', '农村快递业务在全国总量中的比重不断上升'),
    '2023': ('health literacy has improved markedly over the period', '居民健康素养水平在这一时期显著提升'),
    '2024': ('students value knowledge and practical skills most in labour practice', '学生最看重劳动实践中的知识和实用技能'),
    '2025': ('watching television is the most popular leisure activity among the elderly', '看电视是老年人最受欢迎的休闲活动'),
    '2026': ('children value curiosity and observation most in outdoor activities', '儿童最看重户外活动中的好奇心和观察力'),
}

P3_FIRST_EN = ('On balance, there is a growing consensus that {topic} is of profound '
               'significance to {field}.')
P3_FIRST_CN = '总的来说，越来越多的人认同，{topic}对{field}具有深远的意义。'
DROP_P3 = {'2016': [3], '2020': [1]}
STATIC_YEARS = {'2012', '2015', '2016', '2018', '2020', '2021', '2024', '2025', '2026'}
ONE_LINE_YEARS = {'2013', '2023'}


def split_sents(text):
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]


def cn_sents(text):
    return [s.strip() for s in re.split(r'(?<=[\u3002\uff01\uff1f])', text) if s.strip()]


def key_pair(en, cn, src):
    return {'en': en, 'cn': cn, 'src': src}


def p1_keys(y):
    title = '静态图表第一段' if y in STATIC_YEARS else '动态图表第一段'
    if y in STATIC_YEARS:
        return [
            key_pair('The {{chart}} chart above presents the distribution of {{topic}} in {{year}}, with {{item1}} accounting for the largest share.',
                     '上述 {{chart}} 图呈现了 {{year}} 的 {{topic}} 分布，其中 {{item1}} 占比最高。',
                     title + ' · 模板第1句'),
            key_pair('To be specific, {{item1}} takes the lead at {{percent1}}, followed by {{item2}} and {{item3}} at {{percent2}} and {{percent3}} respectively, while {{item4}} comes last at {{percent4}}.',
                     '具体而言，{{item1}} 以 {{percent1}} 位居首位，其后是 {{item2}} 和 {{item3}}，分别占 {{percent2}} 和 {{percent3}}，而 {{item4}} 则以 {{percent4}} 位居末位。',
                     title + ' · 模板第2句'),
            key_pair('It is apparent from the statistics that {{phenomenon}}.',
                     '从这些数据可以明显看出，{{phenomenon}}。', title + ' · 模板第3句'),
        ]
    skeleton = '② 一条线在走' if y in ONE_LINE_YEARS else ('③ 一升一降' if y in ('2011', '2014', '2019') else '① 两条线（都在涨）')

    if y in ONE_LINE_YEARS:
        rows = [
            ('The {{chart}} chart above illustrates the changes in {{topic}} from {{time1}} to {{time2}}, during which it rose steadily.',
             '上述 {{chart}} 图展示了 {{time1}} 至 {{time2}} 年间 {{topic}} 的变化，其间该数据稳步上升。'),
            ('To be specific, the figure climbed gradually from {{num1}} to {{num2}}, showing an increase of {{delta}}.',
             '具体而言，该数据从 {{num1}} 逐步升至 {{num2}}，增幅为 {{delta}}。'),
            ('The rise was modest at first and became marked in the later years.',
             '前段增长温和，后几年才明显加快。'),
        ]
    elif skeleton == '③ 一升一降':
        rows = [
            ('The {{chart}} chart above illustrates the changes in {{topic}} from {{time1}} to {{time2}}, during which {{item1}} rose most sharply.',
             '上述 {{chart}} 图展示了 {{time1}} 至 {{time2}} 年间 {{topic}} 的变化，其中 {{item1}} 的上升最为显著。'),
            ('To be specific, {{item1}} increased markedly from {{num1}} to {{num2}}.',
             '具体而言，{{item1}} 从 {{num1}} 明显增至 {{num2}}。'),
            ('By contrast, {{item2}} fell from {{num3}} to {{num4}} during the same period.',
             '相比之下，{{item2}} 同期从 {{num3}} 降至 {{num4}}。'),
        ]
    else:
        rows = [
            ('The {{chart}} chart above illustrates the changes in {{topic}} from {{time1}} to {{time2}}, during which {{item1}} rose most sharply.',
             '上述 {{chart}} 图展示了 {{time1}} 至 {{time2}} 年间 {{topic}} 的变化，其中 {{item1}} 的上升最为显著。'),
            ('To be specific, {{item1}} increased markedly from {{num1}} to {{num2}}.',
             '具体而言，{{item1}} 从 {{num1}} 明显增至 {{num2}}。'),
            ('Meanwhile, {{item2}} rose modestly from {{num3}} to {{num4}} during the same period.',
             '与此同时，{{item2}} 同期仅从 {{num3}} 小幅升至 {{num4}}。'),
        ]
    rows.append(('It is apparent from the statistics that {{phenomenon}}.',
                 '从这些数据可以明显看出，{{phenomenon}}。'))
    return [key_pair(en, cn, '%s · %s 第%d句' % (title, skeleton, i + 1)) for i, (en, cn) in enumerate(rows)]


def main():
    data = json.load(open(AP_FP, encoding='utf-8'))
    plan = json.load(open(PLAN_FP, encoding='utf-8'))

    DROPPED = {}
    for y in sorted(data):
        p1en, p1cn = P1[y]
        old_en_paras = data[y]['apply_en'].split('\n\n')
        old_cn_paras = data[y]['apply_cn'].split('\n\n')
        assert len(old_en_paras) == len(old_cn_paras) == 3, y
        p2en, p2cn = old_en_paras[1], old_cn_paras[1]
        old_p3_en = split_sents(old_en_paras[2])
        old_p3_cn = cn_sents(old_cn_paras[2])
        assert len(old_p3_en) == len(old_p3_cn), (y, len(old_p3_en), len(old_p3_cn))

        if y == '2012':
            p3parts = [(old_p3_en[i], old_p3_cn[i], i) for i in range(len(old_p3_en))]
        else:
            topic = plan[y]['slots_p3']['topic']
            topic_cn = plan[y]['slots_p3_cn']['topic']
            field, field_cn = FIELD[y]
            first_en = P3_FIRST_EN.format(topic=topic, field=field)
            first_cn = P3_FIRST_CN.format(topic=topic_cn, field=field_cn)
            p3parts = [(first_en, first_cn, 0)]
            p3parts += [(old_p3_en[i], old_p3_cn[i], i)
                        for i in range(1, len(old_p3_en))]

        import itertools
        forced = set(DROP_P3.get(y, []))
        first, last = p3parts[0], p3parts[-1]
        mids = [p for p in p3parts[1:-1] if p[2] not in forced]
        best = None
        for n in range(len(mids), -1, -1):
            for combo in itertools.combinations(mids, n):
                chosen = [first] + list(combo) + [last]
                total = wc(p1en) + wc(p2en) + wc(' '.join(p[0] for p in chosen))
                if 165 <= total <= 180:
                    score = (-n, abs(total - 172))
                    if best is None or score < best[0]:
                        best = (score, chosen)
            if best is not None:
                break
        if best is None:
            chosen = [first, last]
            print('!! %s 无 165-180 组合，退回首末句：%d 词' %
                  (y, wc(p1en) + wc(p2en) + wc(first[0] + ' ' + last[0])))
        else:
            chosen = best[1]
        dropped = forced | {p[2] for p in mids} - {p[2] for p in chosen}
        p3en = ' '.join(p[0] for p in chosen)
        p3cn = ''.join(p[1] for p in chosen)
        DROPPED[y] = dropped

        data[y]['apply_en'] = '\n\n'.join([p1en, p2en, p3en])
        data[y]['apply_cn'] = '\n\n'.join([p1cn, p2cn, p3cn])

        # 真源方案同步
        sp = plan[y]
        sp['p1'][1] = ([['t', 1], ['t', 2], ['t', 3]] if y in STATIC_YEARS
                       else [['t', 1], ['t', 2], ['t', 3], ['t', 4]])
        sp['slots_p1']['phenomenon'] = PHENOM[y][0]
        sp['slots_p1_cn']['phenomenon'] = PHENOM[y][1]
        if y in STATIC_YEARS:
            sp['slots_p1']['year'] = '2017' if y == '2018' else 'the survey'
            sp['slots_p1_cn']['year'] = '2017 年' if y == '2018' else '本次调查中'
        if y in ('2015', '2016', '2018', '2020'):
            sp['slots_p1'].pop('percent total', None)
            sp['slots_p1_cn'].pop('percent total', None)
        if y in ONE_LINE_YEARS:
            sp['slots_p1']['delta'] = '20.47 percentage points' if y == '2013' else '16.60 percentage points'
            sp['slots_p1_cn']['delta'] = '20.47 个百分点' if y == '2013' else '16.60 个百分点'
        if y != '2012':
            sp['slots_p3']['field'] = FIELD[y][0]
            sp['slots_p3_cn']['field'] = FIELD[y][1]
        p3refs = [['t', 1]]
        for i, ref in enumerate(sp['p3'][1][1:-1]):
            if i not in DROPPED[y]:
                p3refs.append(list(ref))
        p3refs.append(['t', 2])
        sp['p3'][1] = p3refs

        # 槽位展示
        used = []
        para_name = {'p1': '第一段', 'p2': '第二段', 'p3': '第三段'}
        for pk in ('p1', 'p2', 'p3'):
            slots = sp.get('slots_' + pk) or {}
            slots_cn = sp.get('slots_' + pk + '_cn') or slots
            for k in sorted(slots):
                if slots[k]:
                    used.append({'para': pk, 'name': k, 'en': slots[k], 'cn': slots_cn.get(k, '')})
        data[y]['slot_used'] = used
        data[y]['slot_phrases'] = [
            {'name': s['name'], 'en': s['en'], 'cn': s['cn'], 'para': para_name[s['para']]}
            for s in used
        ]

        # 模板引用
        p1n = 3 if y in STATIC_YEARS else 4
        data[y]['tpl_used'] = [
            {'id': sp['p1'][0], 'refs': [['t', i + 1] for i in range(p1n)]},
            {'id': 'para2_why', 'refs': [list(r) for r in sp['p2'][1]]},
            {'id': 'para3_positive' if y != '2012' else 'para3_negative',
             'refs': [list(r) for r in sp['p3'][1]]},
        ]

        # 关键句型：P1 全换，P3 首句换，P2 原样
        old_kp = data[y]['key_phrases']
        p2kp = [k for k in old_kp if '第二段' in k['src']]
        old_p3kp = [k for k in old_kp if '第三段' in k['src']]
        p3kp = []
        if y == '2012':
            p3kp = old_p3kp
        else:
            src = (old_p3kp[0]['src'] if old_p3kp else '第三段 · 正面版 · 模板第1句')
            p3kp.append(key_pair(
                'On balance, there is a growing consensus that {{topic}} is of profound significance to {{field}}.',
                '总的来说，越来越多的人认同，{{topic}} 对 {{field}} 具有深远的意义。', src))
            for i, k in enumerate(old_p3kp[1:], start=1):
                if i not in DROPPED.get(y, set()):
                    p3kp.append(k)
        data[y]['key_phrases'] = p1_keys(y) + p2kp + p3kp

        # tips：改两段首条，明确新骨架
        tips = data[y]['tips']
        tips[0] = ('静态图、占比分布 → 用**静态骨架**：presents … with item1 accounting for the largest share；'
                   'To be specific 后 item1 takes the lead at … / 后两项 at … respectively / item4 comes last at …；'
                   '末句 It is apparent from the statistics that + 社会现象。'
                   if y in STATIC_YEARS else
                   '动态图 → 用**走势骨架**（都在涨 / 一升一降 / 一条线在走）+ 末句 It is apparent from the statistics that + 社会现象；'
                   '先说变化最显著的一项，再给首末值，别逐年罗列。')
        if y != '2012':
            tips[3] = ('第三段用 **正面版**（共识 + 意义）：On balance, there is a growing consensus that {{topic}} is of profound '
                       'significance to {{field}}；{{field}} 填题目涉及的具体方面，别用空泛词；只挑 2 个主体。')
        data[y]['tips'] = tips

    for y in sorted(data):
        print('%s %3d 词  段 %s' % (y, wc(data[y]['apply_en']),
                                   [wc(p) for p in data[y]['apply_en'].split('\n\n')]))

    with open(AP_FP, 'w', encoding='utf-8', newline='') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    with open(PLAN_FP, 'w', encoding='utf-8', newline='') as f:
        f.write(json.dumps(plan, ensure_ascii=False, indent=1).replace('\n', '\r\n') + '\r\n')


if __name__ == '__main__':
    main()
