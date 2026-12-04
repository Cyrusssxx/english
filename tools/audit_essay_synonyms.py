# -*- coding: utf-8 -*-
"""范文同义词查重（只读，不改数据）。

扫小作文范文/句库 + 大作文模板骨架/示范文 + 押题图表范文/替换句，
按 PRESET 组列出同一概念的不同英文表达、出现次数和真实例句。
后续改范文前后各跑一次，人工挑「比较好的那个」统一；数据仍从真源改，别手改 JSON。

用法：python tools/audit_essay_synonyms.py
"""
import json, re, os, collections

ROOT = os.path.join(os.path.dirname(__file__), '..', 'pwa', 'data')
def load(p): return json.load(open(os.path.join(ROOT, p), encoding='utf-8'))

corpus = collections.defaultdict(list)
sw = load('small_writing.json')
for typ, v in (sw.get('letters') or {}).items():
    for i, r in enumerate((v or {}).get('rows') or []):
        if len(r) > 1 and r[1]: corpus['小作文范文'].append(('letter:%s#%d' % (typ, i), r[1]))
    for vr in (v or {}).get('variants') or []:
        for i, r in enumerate(vr.get('rows') or []):
            if len(r) > 1 and r[1]: corpus['小作文范文'].append(('%s:%s#%d' % (typ, vr.get('id'), i), r[1]))
for b in sw.get('banks') or []:
    for i, it in enumerate(b.get('items') or []):
        if it.get('en'): corpus['小作文句库'].append(('%s#%d' % (b.get('id'), i), it['en']))
wt = load('writing_templates.json')
for sec in wt.get('sections') or []:
    sid = sec.get('id', '?')
    for i, s in enumerate(sec.get('sentences') or []):
        if s.get('en'): corpus['大作文模板'].append(('%s.sent#%d' % (sid, i), s['en']))
    for i, s in enumerate(sec.get('skeletons') or []):
        if s.get('en'): corpus['大作文骨架'].append(('%s.skel#%d' % (sid, i), s['en']))
    if sec.get('demo'): corpus['大作文骨架'].append((sid + '.demo', sec['demo']))
for yr, d in (load('writing_apply.json') or {}).items():
    def walk(x, path):
        if isinstance(x, dict):
            for k, v in x.items(): walk(v, path + '.' + k)
        elif isinstance(x, list):
            for i, v in enumerate(x): walk(v, path + '#%d' % i)
        elif isinstance(x, str) and len(x) > 25 and re.search(r'[A-Za-z]', x) and not re.search(r'[\u4e00-\u9fff]', x):
            corpus['大作文示范文'].append((yr + path, x))
    walk(d, '')
y = load('yati.json')
for g in y.get('groups') or []:
    if g.get('id') not in ('t0', 't2', 't3'): continue
    for it in g.get('items') or []:
        no = it.get('no')
        if it.get('en'): corpus['押题图表·题面'].append(('NO%s' % no, it['en']))
        for bi, b in enumerate(it.get('blocks') or []):
            for si, s in enumerate(b.get('sents') or []):
                if s.get('en'): corpus['押题图表范文'].append(('NO%s-p%d-s%d' % (no, bi, si), s['en']))
                for ai, a in enumerate((s.get('swap') or {}).get('alts') or []):
                    if a.get('en'): corpus['押题图表替换句'].append(('NO%s-p%d-s%d-a%d' % (no, bi, si, ai), a['en']))

PAIRS = {
 '占比': [r'\bthe share of\b', r'\bthe proportion of\b', r'\bthe percentage of\b', r'\bthe rate of\b', r'\bpercent(?:age)?\b'],
 '图表名词': [r'\bbar chart\b', r'\bpie chart\b', r'\bline chart\b', r'\bchart\b', r'\bgraph\b', r'\bfigure\b', r'\bpicture\b'],
 '显示': [r'\bclearly illustrate\w*\b', r'\bclearly show\w*\b', r'\bshow\w*\b', r'\breveal\w*\b', r'\bpresent\w*\b', r'\breflect\w*\b', r'\bdepict\w*\b'],
 '上升': [r'\brose\b', r'\brisen\b', r'\bincreased?\b', r'\bclimbed\b', r'\bgrew\b', r'\bwent up\b', r'\bsoared?\b', r'\bsurged?\b'],
 '下降': [r'\bfell\b', r'\bfallen\b', r'\bdeclined?\b', r'\bdropped?\b', r'\bdecreased?\b', r'\bdipped?\b', r'\bslipped?\b'],
 '变化幅度': [r'\bsharp(?:ly)?\b', r'\bdramatic(?:ally)?\b', r'\bnoticeable\b', r'\bmarked\b', r'\bsignificant\b', r'\bsteady\b', r'\bgradual\b'],
 '期间': [r'\bduring this period\b', r'\bover the period\b', r'\bover the same period\b', r'\bduring the period\b', r'\bfrom \d{4} to \d{4}\b'],
 '递进连接': [r'\bMoreover\b', r'\bFurthermore\b', r'\bWhat is more\b', r'\bIn addition\b', r'\bBesides\b', r'\bAdditionally\b', r'\bEqually important\b'],
 '转折连接': [r'\bHowever\b', r'\bBy contrast\b', r'\bwhereas\b', r'\bwhile\b', r'\bNevertheless\b', r'\bInstead\b', r'\bOn the contrary\b'],
 '总结连接': [r'\bOverall\b', r'\bOn balance\b', r'\bIn general\b', r'\bOn the whole\b', r'\bIn conclusion\b', r'\bAltogether\b', r'\bTaken together\b'],
 '重要': [r'\bimportant\b', r'\bcrucial\b', r'\bvital\b', r'\bessential\b', r'\bkey\b', r'\bmajor\b'],
 '导致': [r'\battributed to\b', r'\bdue to\b', r'\bbecause of\b', r'\bresult(?:s|ed)? from\b', r'\blead(?:s|ing)? to\b', r'\bcontribute(?:s|d)? to\b'],
 '大约': [r'\babout\b', r'\baround\b', r'\bapproximately\b', r'\broughly\b', r'\bnearly\b'],
 '类别': [r'\bcategor(?:y|ies)\b', r'\bitem(?:s)?\b', r'\bgroup(?:s)?\b', r'\btype(?:s)?\b'],
 '人们': [r'\bpeople\b', r'\bresidents?\b', r'\bcitizens?\b', r'\bstudents?\b', r'\bparticipants?\b', r'\bthe public\b'],
}

for name, pats in PAIRS.items():
    print('\n=======', name)
    for pat in pats:
        cnt = collections.Counter()
        examples = []
        for src, rows in corpus.items():
            for where, en in rows:
                for m in re.finditer(pat, en, re.I):
                    cnt[src] += 1
                    if len(examples) < 2:
                        examples.append('%s[%s]: ...%s...' % (src, where, en[max(0, m.start()-32):m.end()+40]))
        if cnt:
            print('  %-28s %3d  %s' % (pat, sum(cnt.values()), dict(cnt)))
            for e in examples: print('       ', e)
