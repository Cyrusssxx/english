# -*- coding: utf-8 -*-
"""录入「范文首句骨架」到模板库 + 押题范文真源同步（幂等，定点注入）。

背景（2026-12-09）：
  · 押题范文里 13 篇首句没用模板骨架句式，用户要求逐个改成骨架。
  · 双图骨架原有 ①漫画+占比 ②漫画+趋势 ③两图并列，缺「趋势图+原因分布」「两饼图占比变化」——这里补 ④⑤。
  · 纯图画（NO1-5/16-18）模板库原本没有图画 section——新建 cartoon 卡，2 套骨架。
  · 范文首句同步改 tools/yati_orig_en.json + tools/yati_orig_cn.py，再跑 build_yati_template.py。

本脚本做两件事：
  1) writing_templates.json：chart_dynamic.skeletons 追加 ④⑤；新增 cartoon section（2 套骨架）。
     同时把同样的定义写进 tools/rebuild_skeleton.py（真源），让下次重跑不丢。
  2) yati_orig_en.json / yati_orig_cn.py：13 篇首句定点替换（en + cn 同步）。

真源优先：所有替换写成显式 PAIRS，含旧句全文断言，命中数必须 ==1，否则报错退出。
幂等：已替换过的旧句不再出现，重跑小计 0 也不报错。

用法：python tools/add_essay_skeletons.py [--dry]
"""
import json, io, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(ROOT, 'pwa', 'data', 'writing_templates.json')
SRC = os.path.join(ROOT, 'tools', 'rebuild_skeleton.py')
ORIG_EN = os.path.join(ROOT, 'tools', 'yati_orig_en.json')
ORIG_CN = os.path.join(ROOT, 'tools', 'yati_orig_cn.py')
DRY = '--dry' in sys.argv


def S(t, r):
    return [t, r]


# ══ 一、双图骨架 ④⑤（chart_dynamic.skeletons 追加）════════════
DYN_EXTRA = [
    {
        'label': '⑤ 双图 · 趋势 + 原因分布',
        'years': 'NO28 消费方式 / NO38 全民健身（左图走势 + 右图原因占比）',
        'en': 'The two charts above clearly illustrate how {{topic}} changed and what lay behind the shift. '
              'During this period, {{item1}} rose from {{num1}} to {{num2}}, while {{item2}} fell from {{num3}} to {{num4}}. '
              'Among the reasons for {{item1}}, {{reason1}} ranks first at {{percent1}}, followed by {{reason2}} at {{percent2}}.',
        'cn': '以上两幅图表清晰展示了 {{topic}} 的变化及其背后的原因。'
              '在此期间，{{item1}} 从 {{num1}} 升至 {{num2}}，而 {{item2}} 从 {{num3}} 降至 {{num4}}。'
              '在 {{item1}} 的原因中，{{reason1}} 以 {{percent1}} 位居首位，其次是 {{reason2}}，占 {{percent2}}。',
        'struct': [
            [S('The two charts above', 't'), S(' clearly illustrate', 'p'), S(' how {{topic}} changed', 'o'),
             S(' and what lay behind the shift', 'o'), S('.', '')],
            [S('During this period', 'trans'), S(', {{item1}}', 't'), S(' rose', 'p'), S(' from {{num1}} to {{num2}}', 'o'),
             S(', while ', 'trans'), S('{{item2}}', 't'), S(' fell', 'p'), S(' from {{num3}} to {{num4}}', 'o'), S('.', '')],
            [S('Among the reasons for {{item1}}', 'trans'), S(', {{reason1}}', 't'), S(' ranks first', 'p'),
             S(', at {{percent1}}', 'o'), S(', followed by ', 'trans'), S('{{reason2}}', 't'), S(' at {{percent2}}', 'o'), S('.', '')],
        ],
        'alts': {'clearly illustrate': 'show / present', 'what lay behind the shift': 'the reasons for this change'},
        'demo': '',
    },
    {
        'label': '⑥ 双图 · 两饼图占比变化',
        'years': 'NO15 冰激凌线上/线下（两张饼图、同一指标跨两年）',
        'en': 'The two pie charts above clearly illustrate how the shares of {{item1}} and {{item2}} changed from {{time1}} to {{time2}}. '
              'In {{time1}}, {{item1}} accounted for {{percent1}} while {{item2}} made up {{percent2}}; '
              'by {{time2}}, the figures had shifted to {{percent3}} and {{percent4}} respectively.',
        'cn': '以上两张饼图清晰展示了 {{time1}} 至 {{time2}} 年间 {{item1}} 与 {{item2}} 占比的变化。'
              '{{time1}} 年，{{item1}} 占 {{percent1}}，{{item2}} 占 {{percent2}}；'
              '到 {{time2}} 年，两者分别变为 {{percent3}} 和 {{percent4}}。',
        'struct': [
            [S('The two pie charts above', 't'), S(' clearly illustrate', 'p'),
             S(' how the shares of {{item1}} and {{item2}} changed', 'o'), S(' from {{time1}} to {{time2}}', 'o'), S('.', '')],
            [S('In {{time1}}', 'trans'), S(', {{item1}}', 't'), S(' accounted for', 'p'), S(' {{percent1}}', 'o'),
             S(' while ', 'trans'), S('{{item2}}', 't'), S(' made up', 'p'), S(' {{percent2}}', 'o'), S(';', '')],
            [S('by {{time2}}', 'trans'), S(', the figures', 't'), S(' had shifted', 'p'),
             S(' to {{percent3}} and {{percent4}} respectively', 'o'), S('.', '')],
        ],
        'alts': {'clearly illustrate': 'show / present', 'had shifted to': 'had changed to'},
        'demo': '',
    },
]

# ══ 二、图画 section（cartoon，2 套骨架）══════════════════════
CARTOON_SKELS = [
    {
        'label': '① 单图画 · 场景 + 寓意',
        'years': 'NO1-5（英一题型、英二不考；保留背诵）',
        'en': 'The cartoon above {{depict}} a thought-provoking scene: {{scene}}. '
              'The caption {{point}} that {{message}}.',
        'cn': '上面的漫画{{depict}}一个发人深省的场景：{{scene}}。'
              '画面文字{{point}}：{{message}}。',
        'struct': [
            [S('The cartoon above', 't'), S(' {{depict}}', 'p'), S(' a thought-provoking scene', 'o'),
             S(': {{scene}}', 'o'), S('.', '')],
            [S('The caption', 't'), S(' {{point}}', 'p'), S(' that {{message}}', 'o'), S('.', '')],
        ],
        'alts': {'depict': 'presents / shows', 'point': 'suggests / reminds us'},
        'demo': '',
    },
    {
        'label': '② 双图画 · 两幅对照',
        'years': 'NO16-18（英一题型、英二不考；保留背诵）',
        'en': 'The pictures above {{present}} two scenes that invite reflection on {{topic}}. '
              'In the first, {{scene1}}; in the second, {{scene2}}.',
        'cn': '上面的两幅图{{present}}两个引发思考的场景，主题是 {{topic}}。'
              '第一幅中，{{scene1}}；第二幅中，{{scene2}}。',
        'struct': [
            [S('The pictures above', 't'), S(' {{present}}', 'p'),
             S(' two scenes that invite reflection on {{topic}}', 'o'), S('.', '')],
            [S('In the first', 'trans'), S(', {{scene1}}', 'o'), S('; in the second', 'trans'),
             S(', {{scene2}}', 'o'), S('.', '')],
        ],
        'alts': {'present': 'show / depict'},
        'demo': '',
    },
]

CARTOON_SEC = {
    'id': 'cartoon',
    'group': '大作文 · 第一段（图画描述）',
    'title': '图画作文第一段',
    'subtitle': '适用：单幅漫画 / 两幅图画（英一题型，英二不考）——两套骨架选一',
    'en': CARTOON_SKELS[0]['en'], 'cn': CARTOON_SKELS[0]['cn'],
    'en_struct': CARTOON_SKELS[0]['struct'],
    'skeletons': CARTOON_SKELS,
    'tips': [
        '图画题第一段只做两件事：把画面说清 + 点出寓意，别急着列原因。',
        '{{scene}} 写「谁在做什么」，用一句同位语或从句；{{message}} 用一句抽象名词短语，别写核心价值观。',
    ],
    'phrases': [
        ['a thought-provoking scene', '发人深省的场景'],
        ['invite reflection on', '引发对……的思考'],
    ],
}

# ══ 三、13 篇范文首句替换（en / cn 同步）══════════════════════
# (no, 旧 en 首句, 新 en 首句, 旧 cn 首句, 新 cn 首句)
FIRST = [
    # 单图表静态 → chart_static①
    (36,
     "The pie chart above clearly illustrates residents' everyday environmental habits.",
     "The pie chart above clearly illustrates how residents' everyday environmental habits are distributed.",
     '上面的饼图清晰展示了居民的日常环保行为。',
     '上面的饼图清晰展示了居民的日常环保行为是如何分布的。'),
    # 双图 → ④ 趋势 + 原因分布
    (14,
     'The charts above clearly illustrate the changes in life expectancy and population aging in China from 2004 to 2024.',
     'The two charts above clearly illustrate how life expectancy and population aging in China changed from 2004 to 2024.',
     '上图清晰地展示了2004年至2024年中国人均预期寿命和人口老龄化的变化。',
     '以上两幅图表清晰展示了2004至2024年间中国人均寿命和人口老龄化是如何变化的。'),
    (28,
     "The two charts above present residents' shopping preferences and the reasons behind them.",
     "The two charts above clearly illustrate how residents' shopping preferences changed and what lay behind the shift.",
     '以上两幅图呈现了居民的购物偏好及其背后的原因。',
     '以上两幅图表清晰展示了居民购物方式的变化及其背后的原因。'),
    (38,
     "The two charts present different aspects of college students' exercise habits.",
     "The two charts above clearly illustrate how college students' exercise habits changed and what lay behind the shift.",
     '上面两幅图呈现了大学生锻炼习惯的不同方面。',
     '以上两幅图表清晰展示了大学生锻炼习惯的变化及其背后的原因。'),
    # 双饼图 → ⑤
    (15,
     'The pie charts above clearly illustrate how the shares of online and offline ice cream sales in China were distributed in 2020 and 2021.',
     'The two pie charts above clearly illustrate how the shares of online and offline ice cream sales in China changed from 2020 to 2021.',
     '上面的饼图清晰地展示了2020年和2021年中国冰激凌线上与线下销售占比的分布。',
     '以上两张饼图清晰展示了2020至2021年间中国冰激凌线上与线下销售占比的变化。'),
    # 单图画 → cartoon①（统一 presents a thought-provoking scene）
    (1,
     'The cartoon above presents us with a thought-provoking scene: a student is delighted with an AI tool that has generated answers to his homework.',
     'The cartoon above presents us with a thought-provoking scene: a student is delighted with an AI tool that has generated answers to his homework.',
     '上图向我们展现了一幕发人深省的场景：一名学生因人工智能工具为他生成了作业答案而喜出望外。',
     '上图向我们展现了一幕发人深省的场景：一名学生因人工智能工具为他生成了作业答案而喜出望外。'),
    (2,
     'As is symbolically depicted in the cartoon above, a father sits beside his son but keeps his eyes on his mobile phone.',
     'The cartoon above presents us with a thought-provoking scene: a father sits beside his son but keeps his eyes on his mobile phone.',
     '如上图所示，一位父亲坐在儿子身旁，眼睛却一直盯着手机。',
     '上图向我们展现了一幕发人深省的场景：一位父亲坐在儿子身旁，眼睛却一直盯着手机。'),
    (3,
     'Depicted in the picture above is a scene that strikes us as both familiar and thought-provoking: a man sits at a desk with his head lowered, surrounded by documents and reminders.',
     'The cartoon above presents us with a thought-provoking scene: a man sits at a desk with his head lowered, surrounded by documents and reminders.',
     '上图描绘的场景既熟悉又发人深省：一名男子低头坐在桌前，周围堆满文件和待办提醒。',
     '上图向我们展现了一幕发人深省的场景：一名男子低头坐在桌前，周围堆满文件和待办提醒。'),
    (4,
     'The cartoon above presents us with a thought-provoking scene: a person stands beside a pile of boxes and wonders why buying one gift requires so much packaging.',
     'The cartoon above presents us with a thought-provoking scene: a person stands beside a pile of boxes and wonders why buying one gift requires so much packaging.',
     '上图向我们展现了一幕发人深省的场景：一个人站在一堆盒子旁，纳闷为什么买一件礼物需要这么多包装。',
     '上图向我们展现了一幕发人深省的场景：一个人站在一堆盒子旁，纳闷为什么买一件礼物需要这么多包装。'),
    (5,
     'As is symbolically depicted in the cartoon above, a confused man faces a computer surrounded by conflicting messages.',
     'The cartoon above presents us with a thought-provoking scene: a confused man faces a computer surrounded by conflicting messages.',
     '如上图所示，一名困惑的男子面对着一台电脑，周围充斥着相互矛盾的信息。',
     '上图向我们展现了一幕发人深省的场景：一名困惑的男子面对着一台电脑，周围充斥着相互矛盾的信息。'),
    # 双图画 → cartoon②（统一 present two scenes that invite reflection on）
    (16,
     'The pictures above present us with thought-provoking scenes of traditional Chinese art being passed on.',
     'The pictures above present two scenes that invite reflection on how traditional Chinese art is passed on.',
     '上面的图片向我们展现了中国传统艺术得以传承的动人场景。',
     '上面的两幅图呈现了两个引发思考的场景，主题是中国传统艺术如何传承。'),
    (17,
     'The pictures above present two considerations when choosing a major.',
     'The pictures above present two scenes that invite reflection on choosing a major.',
     '上面的图片呈现了选择专业时的两种考量。',
     '上面的两幅图呈现了两个引发思考的场景，主题是专业选择。'),
    (18,
     'The pictures above present a striking contrast between a scenic area in the past and the same place today.',
     'The pictures above present two scenes that invite reflection on tourism development and environmental protection.',
     '上面的图片形成鲜明对比：一处是过去的景区，另一处是如今的同一地点。',
     '上面的两幅图呈现了两个引发思考的场景，主题是旅游发展与环境保护。'),
]


def load_json(p):
    with io.open(p, encoding='utf-8') as f:
        return json.load(f)


def save_json(p, obj):
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write('\n')


def main():
    stat = {'dyn_add': 0, 'cartoon': 0, 'en': 0, 'cn': 0, 'src': 0}

    # ── 1. writing_templates.json ──
    tpl = load_json(TPL)
    dyn = next(s for s in tpl['sections'] if s['id'] == 'chart_dynamic')
    have = {k['label'] for k in dyn['skeletons']}
    for extra in DYN_EXTRA:
        if extra['label'] in have:
            continue
        dyn['skeletons'].append(extra)
        stat['dyn_add'] += 1
    if not any(s['id'] == 'cartoon' for s in tpl['sections']):
        idx = next(i for i, s in enumerate(tpl['sections']) if s['id'] == 'chart_dynamic') + 1
        tpl['sections'].insert(idx, CARTOON_SEC)
        stat['cartoon'] += 1

    # ── 2. yati_orig_en.json ──
    en = load_json(ORIG_EN)
    for no, old_en, new_en, old_cn, new_cn in FIRST:
        b = en[str(no)]['blocks'][0]
        if b['sents'][0] == new_en:
            continue
        if b['sents'][0] != old_en:
            raise SystemExit('NO%d 英文首句不匹配（可能已改或源变化）：%s' % (no, b['sents'][0][:90]))
        b['sents'][0] = new_en
        # v 是段落原文，必须与逐句拼回一致（_dom_test_yati2 断言），同步首句
        if b.get('v', '').startswith(old_en):
            b['v'] = new_en + b['v'][len(old_en):]
        stat['en'] += 1

    # ── 3. yati_orig_cn.py ──
    cn_src = io.open(ORIG_CN, encoding='utf-8').read()
    for no, old_en, new_en, old_cn, new_cn in FIRST:
        if old_cn == new_cn:
            continue
        n = cn_src.count(old_cn)
        if n == 0:
            if new_cn in cn_src:
                continue
            raise SystemExit('NO%d 中文首句未在真源找到：%s' % (no, old_cn[:60]))
        if n != 1:
            raise SystemExit('NO%d 中文首句命中 %d 次（应 1）：%s' % (no, n, old_cn[:60]))
        cn_src = cn_src.replace(old_cn, new_cn, 1)
        stat['cn'] += 1

    # ── 4. rebuild_skeleton.py 真源：加定义 + main 注入 ──
    src = io.open(SRC, encoding='utf-8').read()
    marker = '# ══ ESSAY_SKELETONS BEGIN（add_essay_skeletons.py 维护，勿手改）══'
    if marker not in src:
        block = _src_block()
        anchor = '\n# ══════════ 二、第二段：1 句引入 + 机制句池 ══════════'
        if anchor not in src:
            raise SystemExit('rebuild_skeleton.py 找不到插入锚点')
        src = src.replace(anchor, '\n' + block + anchor, 1)
        stat['src'] += 1
    # main 里注入：动态追加 + 新建 cartoon section
    inj = "    # add_essay_skeletons: 双图 ⑤⑥ + 图画 section\n"
    if inj not in src:
        anchor2 = "    s['skeletons'] = _DYN_ORDER + DYN_SKELS_EXTRA\n"
        if anchor2 not in src:
            raise SystemExit('rebuild_skeleton.py 找不到 main 动态骨架注入点')
        src = src.replace(anchor2, anchor2 + inj +
                          "    for _x in ESSAY_DYN_EXTRA:\n"
                          "        if _x['label'] not in {k['label'] for k in s['skeletons']}:\n"
                          "            s['skeletons'].append(_x)\n", 1)
        anchor3 = "    order = ['chart_static', 'chart_dynamic', 'para2_why', 'para3_positive', 'para3_negative', 'para3_neutral']\n"
        if anchor3 not in src:
            raise SystemExit('rebuild_skeleton.py 找不到 order 注入点')
        src = src.replace(anchor3,
                          "    if 'cartoon' not in by_id:\n"
                          "        _cartoon = copy.deepcopy(ESSAY_CARTOON_SEC)\n"
                          "        secs.append(_cartoon)\n"
                          "        by_id = {s['id']: s for s in secs}\n" + anchor3.replace(
                              "'chart_dynamic',", "'chart_dynamic', 'cartoon',"), 1)
        stat['src'] += 1
    if 'import copy' not in src:
        if 'import sys\n' in src:
            src = src.replace('import sys\n', 'import sys\nimport copy\n', 1)
        else:
            src = src.replace('import json, os, io, re, importlib.util',
                              'import json, os, io, re, importlib.util, copy', 1)
        stat['src'] += 1

    # 2026-12-16 用户定：骨架区不提供双图，本脚本只保留范文首句同步功能。
    _removed = 0
    for _sec in tpl['sections']:
        if 'skeletons' in _sec:
            _before = len(_sec['skeletons'])
            _sec['skeletons'] = [k for k in _sec['skeletons']
                                  if '双图' not in k.get('label', '') and '两幅图' not in k.get('label', '')]
            _removed += _before - len(_sec['skeletons'])
    _dyn_skeletons = next(s for s in tpl['sections'] if s['id'] == 'chart_dynamic')['skeletons']
    for _i, _sk in enumerate(_dyn_skeletons):
        _lab = _sk['label']
        if _lab and _lab[0] in '①②③④⑤⑥⑦':
            _lab = _lab[1:].lstrip()
        _sk['label'] = '①②③'[_i] + ' ' + _lab if _i < 3 else _lab
    if _removed:
        stat['dyn_add'] += _removed
    print('统计：动态骨架 +%d / 图画 section +%d / 范文英文首句 %d / 中文首句 %d / 真源片段 %d'
          % (stat['dyn_add'], stat['cartoon'], stat['en'], stat['cn'], stat['src']))
    if DRY:
        print('（dry-run，未写盘）')
        return
    if stat['dyn_add'] or stat['cartoon']:
        save_json(TPL, tpl)
    if stat['en']:
        save_json(ORIG_EN, en)
    if stat['cn']:
        io.open(ORIG_CN, 'w', encoding='utf-8', newline='').write(cn_src)
    if stat['src']:
        io.open(SRC, 'w', encoding='utf-8', newline='').write(src)
    print('写盘完成')


def _src_block():
    """把上面的骨架定义序列化成可直接粘进 rebuild_skeleton.py 的代码片段。"""
    def py(obj, ind='    '):
        if isinstance(obj, str):
            return json.dumps(obj, ensure_ascii=False)
        if isinstance(obj, list):
            items = [py(x, ind + '    ') for x in obj]
            return '[' + ', '.join(items) + ']'
        if isinstance(obj, dict):
            return '{' + ', '.join("%s: %s" % (json.dumps(k), py(v, ind)) for k, v in obj.items()) + '}'
        return str(obj)
    return ('# ══ ESSAY_SKELETONS BEGIN（add_essay_skeletons.py 维护，勿手改）══\n'
            'ESSAY_DYN_EXTRA = ' + py(DYN_EXTRA) + '\n'
            'ESSAY_CARTOON_SEC = ' + py(CARTOON_SEC) + '\n'
            '# ══ ESSAY_SKELETONS END ══\n')


if __name__ == '__main__':
    main()
