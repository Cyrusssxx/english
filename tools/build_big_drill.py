# -*- coding: utf-8 -*-
"""从 3.27考研英语大作文真题带练V2.pdf 提取英语二 7 篇，
生成 pwa/data/big_drill.json（五步结构对齐 small_drill.json）。

数据源：
- 讲义原稿（英文/中文）+ 审题/思路/辐射/升级：PDF 文本（tools/_pdf_bigdrill.txt 由 fitz 抽取）
- 默写段模板替换版：pwa/data/writing_apply.json 的 apply_en/apply_cn（本站已按模板改写的范文）
- [[骨架]] 标注：本站固定骨架片段表 SEGS

幂等：整份重写 big_drill.json。
"""
import io, json, re, os

ENC = 'utf-8'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF_TXT = os.path.join(ROOT, 'tools', '_pdf_bigdrill.txt')
APPLY = os.path.join(ROOT, 'pwa', 'data', 'writing_apply.json')
OUT = os.path.join(ROOT, 'pwa', 'data', 'big_drill.json')

# 英二 7 篇：年份 -> PDF 正文起止行（1-based，含）
PAPERS = [
    (2012, 110, 293), (2016, 294, 469), (2017, 470, 652), (2022, 653, 834),
    (2023, 835, 1015), (2024, 1016, 1209), (2025, 1400, 1582),
]

# 本站固定骨架片段（长的排前面，避免短片段先切碎长片段）
SEGS = sorted([
    'clearly illustrates how', 'is distributed', 'clearly illustrates the changes in',
    'during which both witnessed a steady upward trend', 'during which it rose steadily',
    'during which the two moved in opposite directions', 'during which it rose to a peak and then fell back',
    'To be specific,', 'takes the lead, accounting for', 'followed by', 'chosen by',
    'comes last, making up', 'respectively', 'It is apparent from the statistics that',
    'increased markedly from', 'rose modestly from', 'climbed gradually from',
    'decreased markedly from', 'fell modestly from', 'showing an increase of',
    'during the same period', 'By contrast,', 'Meanwhile,',
    'This phenomenon can be attributed to a combination of factors.',
    'Primary among these is', 'Equally important,', 'A further driver is that',
    'To begin with,', "What's more,", 'there is no denying that', 'it is widely acknowledged that',
    'On balance,', 'there is a growing consensus that', 'is of profound significance to',
    'For one thing,', 'For another,', 'With such steps in place,',
], key=lambda x: -len(x))


def clean_lines(lines):
    """去掉页眉页脚/页码/纯 PAGE 标记，返回清洗后的行"""
    out = []
    for x in lines:
        t = x.strip()
        if not t:
            continue
        if 'B 站UP' in t or '上传B 站' in t:
            continue
        if re.match(r'^===== PAGE', t):
            continue
        if re.match(r'^\d+$', t):
            continue
        out.append(t)
    return out


def join_para(lines):
    """把 PDF 硬换行拼成段落；英文按空格、中文直接拼"""
    buf = ''
    paras = []
    for t in lines:
        if re.match(r'^第[一二三四五]步', t):
            break
        if not buf:
            buf = t
        else:
            # 英文在前一词后连空格，中文/标点直接连
            if re.search(r'[A-Za-z0-9,;:.]$', buf) and re.match(r'^[A-Za-z0-9]', t):
                buf += ' ' + t
            else:
                buf += t
        if buf.endswith(('。', '.', '）', ')', '!', '?')):
            paras.append(buf)
            buf = ''
    if buf:
        paras.append(buf)
    return paras


def seg_split(en):
    """按骨架片段把英文句切成 [[骨架]]+填充 序列"""
    if not en:
        return ''
    # 用占位符保护，统一大小写匹配后回填
    marks = []
    work = en
    for seg in SEGS:
        pat = re.compile(re.escape(seg), re.I)
        def repl(m):
            marks.append(m.group(0))
            return '\x00%d\x00' % (len(marks) - 1)
        work = pat.sub(repl, work)
    # 把 \x00n\x00 换成 [[原文片段]]
    def back(m):
        idx = int(m.group(1))
        return '[[%s]]' % marks[idx]
    return re.sub(r'\x00(\d+)\x00', back, work)


def split_sents(en):
    """按句号切句（保留 .），避免小数点误切"""
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+(?=[A-Z])', en) if s.strip()]


def parse_pdf(lines):
    """从一篇的清洗行里解析五步所需字段"""
    txt = '\n'.join(lines)
    # 题干：标题后「难度评级」下一行的图表描述
    desc = ''
    m = re.search(r'^难度评级[^\n]*\n([^\n]+)', txt, re.M)
    if m and not m.group(1).startswith('第'):
        desc = m.group(1).strip()
    # 步骤边界（按清洗后的文本）
    def step_bounds(tag):
        m = re.search(r'^' + tag, txt, re.M)
        return m.start() if m else -1
    b1, b2 = step_bounds('第一步'), step_bounds('第二步')
    b3, b4 = step_bounds('第三步'), step_bounds('第四步')
    b5 = step_bounds('第五步')
    s1 = txt[b1:b2]
    s2 = txt[b2:b3]
    s3 = txt[b3:b4]
    s4 = txt[b4:b5]
    s5 = txt[b5:]

    # 主题句：在第一步里 '主题句' 后到 '除上方表格外' 前
    tm = re.search(r'主题句\s*\n(.+?)(?:\n除上方|\n写作方向)', s1, re.S)
    topic_en = ''
    if tm:
        ls = [x for x in tm.group(1).split('\n') if x]
        # 取含英文的那行
        for x in ls:
            if re.search(r'[A-Za-z]{3}', x) and not re.search(r'[\u4e00-\u9fff]', x):
                topic_en = x
                break
    # 审题思路：写作方向 后一句
    wm = re.search(r'写作方向：(.+)', s1)
    thinking = wm.group(1) if wm else ''
    # 讲义英文/中文范文：第三步里，英文从开头到（本篇约X词）或中文段
    s3body = s3.split('\n', 1)[1] if '\n' in s3 else ''
    wc = re.search(r'本篇约\s*(\d+)\s*词', s3body)
    wordcount = int(wc.group(1)) if wc else 0
    # 英文：到 '（本篇' 或 中文首行前
    en_part = re.split(r'（本篇|本篇约', s3body)[0]
    en_part = '\n'.join(x for x in en_part.split('\n') if not re.search(r'[\u4e00-\u9fff]', x))
    pdf_en = re.sub(r'\s*\n\s*', ' ', en_part).strip()
    # 中文：从 '（本篇约X词）' 之后到 第四步
    cn_start = s3body.find('）', wc.start() if wc else 0)
    cn_part = s3body[cn_start + 1:] if cn_start >= 0 else ''
    # 剔除「注：英一同学…」说明行及其续行（到第一句译文「上方/如上…」为止）
    cn_lines = [x for x in cn_part.split('\n') if re.search(r'[\u4e00-\u9fff]', x)]
    start = 0
    for i, x in enumerate(cn_lines):
        if x.startswith('注：'):
            start = i + 1
            # 续行（不以「上方/上述/该图/正如图/如图所示」等译文起首）继续跳过
            while start < len(cn_lines) and not re.match(r'^(上方|上述|该|正如图|如图|图中|这份|从图|图表|参照|根据|如图表|图中|资料|下图|表格|柱状|饼状|折线)', cn_lines[start]):
                start += 1
            break
    cn_part = '\n'.join(cn_lines[start:])
    pdf_cn = re.sub(r'\s*\n\s*', '', cn_part).strip()

    # 举一反三：第四步 年份/主题词 行对（取2-4条）
    radiation = []
    rlines = [x for x in s4.split('\n') if x and x not in ('年份', '主题词')]
    for i in range(0, len(rlines) - 1, 2):
        a, b = rlines[i], rlines[i + 1]
        m = re.match(r'^(\d{4})\s*年英[一二](.+)', a)
        if m:
            radiation.append({'year': m.group(1), 'type': m.group(2).strip(), 'topic': b})

    # 升级表达：第五步里 1. / 2. 编号句
    ups = []
    for m in re.finditer(r'^\s*(\d+)\.\s*(.+?)(?=\n\s*\d+\.|\Z)', s5, re.M | re.S):
        pair = m.group(2).strip().split('\n')
        ups.append({'en': pair[0].strip(), 'cn': pair[1].strip() if len(pair) > 1 else ''})

    return {
        'desc': desc, 'topic_en': topic_en, 'thinking': thinking,
        'pdf_en': pdf_en, 'pdf_cn': pdf_cn, 'wordcount': wordcount,
        'radiation': radiation[:4], 'upgrade': ups[:5],
        's1': s1, 's2': s2,
    }


def main():
    raw = io.open(PDF_TXT, encoding=ENC).read().split('\n')
    apply = json.load(io.open(APPLY, encoding=ENC))
    papers = []
    for year, a, b in PAPERS:
        lines = clean_lines(raw[a - 1:b])
        info = parse_pdf(lines)
        av = apply.get(str(year), {})
        en = av.get('apply_en', '')
        cn = av.get('apply_cn', '')
        en_paras = [p for p in en.split('\n\n') if p.strip()]
        cn_paras = [p for p in cn.split('\n\n') if p.strip()]
        paras = []
        for i, ep in enumerate(en_paras):
            sents = []
            for sent in split_sents(ep):
                sents.append({
                    'en': seg_split(sent),
                    'cn': '',
                    'src': '本站模板改写 · 第%d段' % (i + 1),
                })
            paras.append({'no': i + 1, 'cn': cn_paras[i] if i < len(cn_paras) else '', 'sents': sents})
        # 提示：每段第一句标骨架来源
        tips = [
            '第一段按图表类型套骨架：静态图 clearly illustrates how ... is distributed；动态图 clearly illustrates the changes in ...。',
            '第二段引入 This phenomenon can be attributed to a combination of factors，衔接用 Primary among these is / Equally important, / A further driver is。',
            '第三段立场 On balance, there is a growing consensus that ...，收尾 With such steps in place。',
        ]
        papers.append({
            'year': year,
            'type': '大作文 · 图表',
            'level': '★★★',
            'pages': '',
            'prompt': {'tag': '%d · 英语二 · 大作文' % year,
                       'en': info['topic_en'] or '(见图表)',
                       'cn': info['desc'] or info['pdf_cn'][:80]},
            'steps': [
                {'no': 1, 'title': '审题分析 + 写作思路',
                 'analysis': '主题句：%s' % (info['topic_en'] or '（见讲义）'),
                 'thinking': info['thinking'] or '见讲义写作方向。'},
                {'no': 2, 'title': '选择模板方案', 'note': '讲义方案见 PDF 第二步；本站写作只用右侧骨架句。',
                 'rows': [{'func': '模板', 'pdf': '讲义原稿（第三步）', 'no': '模板',
                           'tpl': '[[This phenomenon can be attributed to a combination of factors.]]',
                           'tplCn': '这一现象可归因于多种因素的综合作用。'}]},
                {'no': 3, 'title': '开始默写 · 用我的模板骨架替换',
                 'instruction': '讲义原稿先自己默写，再对照下面的模板替换版。点句子看骨架来源。',
                 'pdfEn': info['pdf_en'], 'pdfCn': info['pdf_cn'],
                 'salutation': '', 'close': '', 'paras': paras, 'tips': tips},
                {'no': 4, 'title': '举一反三（同类题辐射）',
                 'rows': [{'year': r['year'], 'type': r['type'], 'level': r['topic']} for r in info['radiation']],
                 'note': '同一套骨架，只换主题词和好处。'},
                {'no': 5, 'title': '补充升级表达 · 按我的模板替换',
                 'note': '讲义升级句仅作审美对照；写作仍用本站骨架句。',
                 'rows': [{'pdf': u['en'], 'cn': u['cn'], 'where': '升级表达',
                           'tpl': '[[It is apparent from the statistics that]] ' + (u['en'].lower()[:60] or '...'),
                           'tplCn': u['cn'], 'src': '本站模板 · 总结句骨架'} for u in info['upgrade']]},
            ],
            'wordCount': info['wordcount'],
        })
    meta = {
        'title': '英语二大作文带练 · 7 篇',
        'kicker': 'AI 归来《大作文真题带练 V2》· 英语二 2012–2025',
        'desc': '顶部切年份，一篇五步走完：审题 → 选句 → 默写 → 辐射 → 升级。默写段已按本站《大作文模板》骨架改写：蓝色是模板原句照抄，其余是按题目填的内容。',
        'sourceNote': '题目与讲义步骤出自 PDF 第 4–36 页；模板替换版出自本站 writing_apply.json（已按本站骨架改写）。',
    }
    with io.open(OUT, 'w', encoding=ENC, newline='') as f:
        json.dump({'meta': meta, 'papers': papers}, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('wrote', OUT, '| papers', len(papers), '| words', [p['wordCount'] for p in papers])


if __name__ == '__main__':
    main()
