# -*- coding: utf-8 -*-
"""2026-12-16 用户定：写作骨架区移除全部双图/双图画版本，只保留单图骨架。幂等。

覆盖：
- pwa/data/writing_templates.json：删 6 套双图骨架、动态剩余 3 套重编号、图画副标题、答题动线提示
- tools/rebuild_skeleton.py / add_essay_skeletons.py / writing_extra.py：防止重跑时复活
- tools/_dom_test_writing.js / _dom_test_swap.js：回归断言跟随新口径
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(ROOT, 'pwa', 'data', 'writing_templates.json')
FILES = [
    'tools/rebuild_skeleton.py',
    'tools/add_essay_skeletons.py',
    'tools/writing_extra.py',
    'tools/_dom_test_writing.js',
    'tools/_dom_test_swap.js',
]

NEW_FLOW = (
    '静态 → 用「静态骨架」；动态 → 三套走势骨架里选一套：'
    '<b>两条线</b>（都在涨，默认）/ <b>一条线</b>（只有一个事物）/ <b>一升一降</b>。'
    '若中途反超 / 分段加速，点骨架里的整句替换换上。选错骨架整段都会别扭。'
)


def is_double(label):
    return '双图' in label or '两幅图' in label or '两张图' in label


def renumber(sec):
    for i, sk in enumerate(sec.get('skeletons', [])):
        label = sk.get('label', '')
        if label and label[0] in '①②③④⑤⑥⑦':
            label = label[1:].lstrip()
        if i < 3:
            label = '①②③'[i] + ' ' + label
        sk['label'] = label


def read_text(path):
    with open(path, 'rb') as f:
        raw = f.read()
    return raw.decode('utf-8'), b'\r\n' in raw


def write_text(path, text, crlf):
    if crlf:
        text = text.replace('\r\n', '\n').replace('\n', '\r\n')
    with open(path, 'wb') as f:
        f.write(text.encode('utf-8'))


def sub_once(text, old, new, path):
    if old in text:
        return text.replace(old, new, 1)
    old_crlf, new_crlf = old.replace('\n', '\r\n'), new.replace('\n', '\r\n')
    if old_crlf in text:
        return text.replace(old_crlf, new_crlf, 1)
    if new in text or new_crlf in text:
        return text
    raise SystemExit('锚点未命中：%s\n%s' % (path, old[:120]))


# ── 1. 数据 ──
with open(TPL, encoding='utf-8') as f:
    d = json.load(f)

by_id = {s['id']: s for s in d['sections']}
removed = {}
for sec in d['sections']:
    if 'skeletons' not in sec:
        continue
    before = len(sec['skeletons'])
    sec['skeletons'] = [k for k in sec['skeletons'] if not is_double(k.get('label', ''))]
    removed[sec['id']] = before - len(sec['skeletons'])

dyn = by_id['chart_dynamic']
renumber(dyn)
cartoon = by_id['cartoon']
cartoon['subtitle'] = '适用：单幅漫画（英一题型，英二不考）——一套骨架'
for row in d.get('flow', []):
    if isinstance(row, list) and len(row) > 2 and '四套走势骨架' in row[2]:
        row[2] = NEW_FLOW

counts = {k: len(v.get('skeletons', [])) for k, v in by_id.items() if 'skeletons' in v}
assert counts['chart_static'] == 1, counts
assert counts['chart_dynamic'] == 3, counts
assert counts['cartoon'] == 1, counts
with open(TPL, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(d, f, ensure_ascii=False, indent=1)
print('模板骨架：' + ', '.join('%s %d 套（删 %d）' % (k, v, removed.get(k, 0))
                              for k, v in counts.items()))

# ── 2. 真源脚本 ──
for rel in FILES:
    path = os.path.join(ROOT, *rel.split('/'))
    text, crlf = read_text(path)
    orig = text

    if rel == 'tools/rebuild_skeleton.py':
        anchor = "    json.dump(d, io.open(TPL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)\n"
        guard = '    # 2026-12-16 用户定：骨架区不提供双图/双图画'
        if guard not in text:
            block = (
                '    # 2026-12-16 用户定：骨架区不提供双图/双图画，只保留单图骨架。\n'
                '    for _sec in d[\'sections\']:\n'
                '        if \'skeletons\' in _sec:\n'
                '            _sec[\'skeletons\'] = [k for k in _sec[\'skeletons\']\n'
                "                                 if '双图' not in k.get('label', '') and '两幅图' not in k.get('label', '')]\n"
                '    for _i, _sk in enumerate(next(s[\'skeletons\'] for s in d[\'sections\'] if s[\'id\'] == \'chart_dynamic\')):\n'
                '        _lab = _sk[\'label\']\n'
                '        if _lab and _lab[0] in \'①②③④⑤⑥⑦\':\n'
                '            _lab = _lab[1:].lstrip()\n'
                '        _sk[\'label\'] = \'①②③\'[_i] + \' \' + _lab\n'
                '    next(s for s in d[\'sections\'] if s[\'id\'] == \'cartoon\')[\'subtitle\'] = (\n'
                '        \'适用：单幅漫画（英一题型，英二不考）——一套骨架\')\n'
                '    for _row in d.get(\'flow\', []):\n'
                '        if len(_row) > 2 and \'四套走势骨架\' in _row[2]:\n'
                '            _row[2] = \'静态 → 用「静态骨架」；动态 → 三套走势骨架里选一套：\' \\\n'
                '                      \'<b>两条线</b>（都在涨，默认）/ <b>一条线</b>（只有一个事物）/ <b>一升一降</b>。\' \\\n'
                '                      \'若中途反超 / 分段加速，点骨架里的整句替换换上。选错骨架整段都会别扭。\'\n'
            )
            text = sub_once(text, anchor, block + anchor, path)

    elif rel == 'tools/add_essay_skeletons.py':
        anchor = "    print('统计：动态骨架 +%d / 图画 section +%d / 范文英文首句 %d / 中文首句 %d / 真源片段 %d'\n"
        guard = '    # 2026-12-16 用户定：骨架区不提供双图'
        if guard not in text:
            block = (
                '    # 2026-12-16 用户定：骨架区不提供双图，本脚本只保留范文首句同步功能。\n'
                '    _removed = 0\n'
                '    for _sec in tpl[\'sections\']:\n'
                '        if \'skeletons\' in _sec:\n'
                '            _before = len(_sec[\'skeletons\'])\n'
                '            _sec[\'skeletons\'] = [k for k in _sec[\'skeletons\']\n'
                "                                  if '双图' not in k.get('label', '') and '两幅图' not in k.get('label', '')]\n"
                '            _removed += _before - len(_sec[\'skeletons\'])\n'
                '    _dyn_skeletons = next(s for s in tpl[\'sections\'] if s[\'id\'] == \'chart_dynamic\')[\'skeletons\']\n'
                '    for _i, _sk in enumerate(_dyn_skeletons):\n'
                '        _lab = _sk[\'label\']\n'
                '        if _lab and _lab[0] in \'①②③④⑤⑥⑦\':\n'
                '            _lab = _lab[1:].lstrip()\n'
                '        _sk[\'label\'] = \'①②③\'[_i] + \' \' + _lab if _i < 3 else _lab\n'
                '    if _removed:\n'
                '        stat[\'dyn_add\'] += _removed\n'
            )
            text = sub_once(text, anchor, block + anchor, path)

    elif rel == 'tools/writing_extra.py':
        old = (
            "     '静态 → 用「静态骨架」；动态 → 四套走势骨架里选一套：'\n"
            "     '<b>两条线</b>（都在涨，默认）/ <b>一条线</b>（只有一个事物）/ <b>漫画+趋势图</b> / <b>两张图表并列</b>。'\n"
            "     '若另一条下降 / 中途反超 / 分段加速，点骨架里的整句替换换上。选错骨架整段都会别扭。'],\n"
        )
        new = (
            "     '静态 → 用「静态骨架」；动态 → 三套走势骨架里选一套：'\n"
            "     '<b>两条线</b>（都在涨，默认）/ <b>一条线</b>（只有一个事物）/ <b>一升一降</b>。'\n"
            "     '若中途反超 / 分段加速，点骨架里的整句替换换上。选错骨架整段都会别扭。'],\n"
        )
        text = sub_once(text, old, new, path)

    elif rel == 'tools/_dom_test_writing.js':
        old = (
            '    /* ---------- 第一段：双图骨架（2026-11-20 补，覆盖 NO11-14）---------- */\n'
            "    for (const sid of ['chart_static', 'chart_dynamic']) {\n"
            '        const sec = TPL.sections.find(x => x.id === sid);\n'
            '        const el = d.getElementById(sid);\n'
            '        const want = (sec.skeletons || []).length;\n'
            "        const got = el ? el.querySelectorAll('.wr-skel').length : 0;\n"
            '        if (got !== want) fail(`${sid} 渲染 ${got} 套骨架，应为 ${want}`);\n'
            '        else pass(`${sid} 骨架 ${got} 套并列`);\n'
            '        if (!(sec.skeletons || []).some(k => /双图/.test(k.label))) fail(`${sid} 缺「双图」骨架（漫画+图表 / 两张图表）`);\n'
            "        else pass(`${sid} 含双图骨架`);\n"
            '    }\n'
        )
        new = (
            '    /* ---------- 第一段：双图骨架已移除（2026-12-16 用户定，只保留单图）---------- */\n'
            "    for (const sid of ['chart_static', 'chart_dynamic']) {\n"
            '        const sec = TPL.sections.find(x => x.id === sid);\n'
            '        const el = d.getElementById(sid);\n'
            '        const want = (sec.skeletons || []).length;\n'
            "        const got = el ? el.querySelectorAll('.wr-skel').length : 0;\n"
            '        if (got !== want) fail(`${sid} 渲染 ${got} 套骨架，应为 ${want}`);\n'
            '        else pass(`${sid} 骨架 ${got} 套并列`);\n'
            '        if ((sec.skeletons || []).some(k => /双图|两幅图/.test(k.label))) fail(`${sid} 仍残留双图骨架`);\n'
            "        else pass(`${sid} 无双图骨架`);\n"
            '    }\n'
            "    const cartoonSec = TPL.sections.find(x => x.id === 'cartoon');\n"
            '    if ((cartoonSec.skeletons || []).some(k => /双图|两幅图/.test(k.label))) fail(\'cartoon 仍残留双图画骨架\');\n'
            "    else pass('cartoon 无双图画骨架');\n"
        )
        text = sub_once(text, old, new, path)

    elif rel == 'tools/_dom_test_swap.js':
        text = sub_once(
            text,
            '    if (staticRows < 3) fail(`第一段静态骨架可替换句 ${staticRows}，偏少`);\n'
            '    else pass(`第一段骨架 ${staticRows} 句可替换（开篇 + 数据句 + 双图开篇）`);\n',
            '    if (staticRows < 2) fail(`第一段静态骨架可替换句 ${staticRows}，偏少`);\n'
            '    else pass(`第一段骨架 ${staticRows} 句可替换（开篇 + 数据句）`);\n',
            path,
        )
        text = sub_once(
            text,
            '    if (dynRows < 4) fail(`第一段动态骨架可替换句 ${dynRows}，偏少`);\n',
            '    if (dynRows < 3) fail(`第一段动态骨架可替换句 ${dynRows}，偏少`);\n',
            path,
        )

    if text != orig:
        write_text(path, text, crlf)
        print('已更新 ' + rel)
