# -*- coding: utf-8 -*-
"""只读审计模板/范文中残留的 can / could / should / ought to 等情态词。

输出两份：
  tools/_modal_residual_report.txt  全量逐条上下文
  控制台                            按文件+词频统计

用法：python tools/audit_modal_residual.py
"""
import json, re, collections
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'pwa' / 'data'
OUT = ROOT / 'tools' / '_modal_residual_report.txt'


def load(name):
    return json.load(open(DATA / name, encoding='utf-8'))


corpus = collections.defaultdict(list)

# 小作文范文/句库
sw = load('small_writing.json')
for typ, v in (sw.get('letters') or {}).items():
    for i, r in enumerate((v or {}).get('rows') or []):
        if len(r) > 1 and r[1]:
            corpus['小作文范文'].append(('letter:%s#%d' % (typ, i), r[1]))
    for vr in (v or {}).get('variants') or []:
        for i, r in enumerate(vr.get('rows') or []):
            if len(r) > 1 and r[1]:
                corpus['小作文范文'].append(('%s:%s#%d' % (typ, vr.get('id'), i), r[1]))
for b in sw.get('banks') or []:
    for i, it in enumerate(b.get('items') or []):
        if it.get('en'):
            corpus['小作文句库'].append(('%s#%d' % (b.get('id'), i), it['en']))
for k, v in (sw.get('func_defaults') or {}).items():
    if isinstance(v, dict):
        for kk, vv in v.items():
            if isinstance(vv, str) and re.search(r'\b(can|should|could|ought to)\b', vv, re.I):
                corpus['小作文功能默认值'].append(('%s.%s' % (k, kk), vv))

# 大作文模板
wt = load('writing_templates.json')
for sec in wt.get('sections') or []:
    sid = sec.get('id', '?')
    for key in ('sentences', 'skeletons', 'pool_all'):
        for i, s in enumerate(sec.get(key) or []):
            if isinstance(s, dict) and s.get('en'):
                corpus['大作文模板'].append(('%s.%s#%d' % (sid, key, i), s['en']))
    if sec.get('demo'):
        corpus['大作文模板'].append((sid + '.demo', sec['demo']))
for key in ('intro', 'chart_guide', 'teacher', 'flow', 'checklist', 'mistakes'):
    v = wt.get(key)
    def walk(x, path):
        if isinstance(x, dict):
            for kk, vv in x.items(): walk(vv, path + '.' + str(kk))
        elif isinstance(x, list):
            for i, vv in enumerate(x): walk(vv, path + '#%d' % i)
        elif isinstance(x, str) and re.search(r'\b(can|should|could|ought to)\b', x, re.I):
            corpus['大作文说明'].append((path, x))
    walk(v, key)

# 示范文
for yr, d in (load('writing_apply.json') or {}).items():
    def walk(x, path):
        if isinstance(x, dict):
            for kk, vv in x.items(): walk(vv, path + '.' + str(kk))
        elif isinstance(x, list):
            for i, vv in enumerate(x): walk(vv, path + '#%d' % i)
        elif isinstance(x, str) and len(x) > 25 and re.search(r'[A-Za-z]', x) and not re.search(r'[\u4e00-\u9fff]', x):
            corpus['大作文示范文'].append((yr + path, x))
    walk(d, '')

# 押题范文
y = load('yati.json')
for g in y.get('groups') or []:
    if g.get('id') not in ('t0', 't2', 't3'):
        continue
    for it in g.get('items') or []:
        no = it.get('no')
        for bi, b in enumerate(it.get('blocks') or []):
            for si, s in enumerate(b.get('sents') or []):
                if s.get('en'):
                    corpus['押题范文'].append(('NO%s-p%d-s%d' % (no, bi, si), s['en']))
                for ai, a in enumerate((s.get('swap') or {}).get('alts') or []):
                    if a.get('en'):
                        corpus['押题替换句'].append(('NO%s-p%d-s%d-a%d' % (no, bi, si, ai), a['en']))

WORDS = [r'\bcan\b', r'\bcould\b', r'\bshould\b', r'\bought to\b', r'\bwill\b', r'\bwould\b', r'\bbe able to\b', r'\bit is possible for\b']
lines = []
for src in sorted(corpus):
    cnt = collections.Counter()
    for where, en in corpus[src]:
        for pat in WORDS:
            cnt[pat] += len(re.findall(pat, en, re.I))
    print('%-16s %s' % (src, ' '.join('%s=%d' % (p[2:-2], cnt[p]) for p in WORDS if cnt[p])))
    lines.append('\n\n########## %s ##########' % src)
    for where, en in corpus[src]:
        hits = [m for pat in WORDS for m in re.finditer(pat, en, re.I)]
        if not hits:
            continue
        hits.sort(key=lambda m: m.start())
        for m in hits:
            s = max(0, m.start() - 95)
            e = min(len(en), m.end() + 115)
            lines.append('%-32s %s  [%s]' % (where, en[s:e].replace('\n', ' '), m.group(0)))

OUT.write_text('\n'.join(lines), encoding='utf-8')
print('\n全量上下文写到 %s' % OUT)
