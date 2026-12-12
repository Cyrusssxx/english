# -*- coding: utf-8 -*-
"""NO37 两句改写 + 作为骨架加入大作文第二段机制句池（2026-12-12）。

用户给的新句：
  Another driving factor is that entertainment allows people to quickly withdraw from intense work or study.
  Therefore, these data indicate that most young people choose active rather than passive ways to relieve stress.
并要把三处做成槽位（默认填槽）：
  quickly withdraw from -> {{escape}}    active -> {{mode1}}    passive ways to relieve stress -> {{mode2}}

改：yati_orig_en.json / yati_orig_cn.py / yati_swaps.py / pwa/data/yati.json（定点，不跑 build）
    rebuild_skeleton.py 的 MECH + MECH_CAT（真源）
    pwa/data/writing_templates.json 的 para2_why.sentences（手动同步，不跑 rebuild）

用法：python tools/patch_stress_template_slots.py
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

OLD1 = "A further driver is that entertainment provides a quick break from demanding work or study"
NEW1 = "Another driving factor is that entertainment allows people to quickly withdraw from intense work or study"
OLD2 = "The figures thus show that most young people look for active rather than passive relief."
NEW2 = "Therefore, these data indicate that most young people choose active rather than passive ways to relieve stress."
OLD1_CN = "\u53e6\u4e00\u4e2a\u63a8\u52a8\u56e0\u7d20\u662f\uff0c\u5a31\u4e50\u80fd\u8ba9\u4eba\u4ece\u7d27\u5f20\u7684\u5de5\u4f5c\u6216\u5b66\u4e60\u4e2d\u5feb\u901f\u62bd\u8eab\u3002"
NEW1_CN = "\u53e6\u4e00\u4e2a\u63a8\u52a8\u56e0\u7d20\u662f\uff0c\u5a31\u4e50\u80fd\u8ba9\u4eba\u8fc5\u901f\u4ece\u7d27\u5f20\u7684\u5de5\u4f5c\u6216\u5b66\u4e60\u4e2d\u62bd\u8eab\u3002"
OLD2_CN = "\u56e0\u6b64\uff0c\u8fd9\u4e9b\u6570\u636e\u8868\u660e\uff0c\u5927\u591a\u6570\u5e74\u8f7b\u4eba\u9009\u62e9\u4e3b\u52a8\u800c\u975e\u88ab\u52a8\u7684\u89e3\u538b\u65b9\u5f0f\u3002"
NEW2_CN = "\u56e0\u6b64\uff0c\u8fd9\u4e9b\u6570\u636e\u8868\u660e\uff0c\u5927\u591a\u6570\u5e74\u8f7b\u4eba\u9009\u62e9\u4e3b\u52a8\u800c\u975e\u88ab\u52a8\u7684\u65b9\u5f0f\u7f13\u89e3\u538b\u529b\u3002"

# 英文：先替换"带句号版"（正文 v / sents），再单独替换"不带句号版"（swap match 前缀）
EDITS = [
    ("tools/yati_orig_en.json", OLD1 + ".", NEW1 + ".", True),
    ("tools/yati_orig_en.json", OLD2, NEW2, True),
    ("tools/yati_orig_cn.py", OLD1_CN, NEW1_CN, True),
    ("tools/yati_orig_cn.py", OLD2_CN, NEW2_CN, True),
    ("tools/yati_swaps.py", OLD1, NEW1, True),
    ("tools/yati_swaps.py", OLD2, NEW2, True),
    ("pwa/data/yati.json", OLD1 + ".", NEW1 + ".", True),
    ("pwa/data/yati.json", OLD2, NEW2, True),
    ("pwa/data/yati.json", OLD1_CN, NEW1_CN, True),
    ("pwa/data/yati.json", OLD2_CN, NEW2_CN, True),
    ("pwa/data/yati.json", OLD1, NEW1, True),
]


def patch_texts():
    texts = {}
    for path, _o, _n, _a in EDITS:
        if path not in texts:
            with io.open(path, encoding='utf-8', newline='') as f:
                texts[path] = f.read()
    errs = []
    for path, old, new, _a in EDITS:
        if old not in texts[path]:
            errs.append('%s 未匹配：%s' % (path, old[:60]))
    if errs:
        for e in errs:
            print('  MISS ' + e)
        raise SystemExit('预检未通过，未写盘')
    cnt = 0
    for path, old, new, all_ in EDITS:
        cnt += texts[path].count(old) if all_ else 1
        texts[path] = texts[path].replace(old, new) if all_ else texts[path].replace(old, new, 1)
    for path, text in texts.items():
        with io.open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(text)
    print('OK 文本替换 %d 处 / %d 个文件' % (cnt, len(texts)))


NEW_MECH = [
    (3, '\u5a31\u4e50\u62bd\u8eab',
     "Another driving factor is that entertainment allows people to {{escape}} intense work or study.",
     "\u53e6\u4e00\u4e2a\u63a8\u52a8\u56e0\u7d20\u662f\uff0c\u5a31\u4e50\u80fd\u8ba9\u4eba{{escape}}\u7d27\u5f20\u7684\u5de5\u4f5c\u6216\u5b66\u4e60\u3002"),
    (3, '\u6570\u636e\u56de\u6263\u00b7\u5b9a\u6027',
     "Therefore, these data indicate that most young people choose {{mode1}} rather than {{mode2}}.",
     "\u56e0\u6b64\uff0c\u8fd9\u4e9b\u6570\u636e\u8868\u660e\uff0c\u5927\u591a\u6570\u5e74\u8f7b\u4eba\u9009\u62e9{{mode1}}\u800c\u975e{{mode2}}\u3002"),
]
CAT_ADD = [
    ("'\u5a31\u4e50\u62bd\u8eab': '\u793e\u4f1a\u4e0e\u4eba\u53e3'", "\u5a31\u4e50\u62bd\u8eab"),
    ("'\u6570\u636e\u56de\u6263\u00b7\u5b9a\u6027': '\u4e07\u80fd\u903b\u8f91'", "\u6570\u636e\u56de\u6263\u00b7\u5b9a\u6027"),
]


def patch_mech():
    p = 'tools/rebuild_skeleton.py'
    with io.open(p, encoding='utf-8', newline='') as f:
        s = f.read()
    # 1) MECH 列表：插在「数据回扣」条目（含中文行）之后
    anchor = "\u4e0e\u6574\u4f53\u8d8b\u52bf\u4e00\u81f4\u3002'),"
    assert s.count(anchor) == 1, 'MECH 数据回扣条目锚点不唯一/缺失'
    i = s.index(anchor) + len(anchor)
    block = ''
    for f_, tag, en, cn in NEW_MECH:
        block += "\n    (%d, '%s',\n     '%s',\n     '%s')," % (f_, tag, en, cn)
    s = s[:i] + block + s[i:]

    # 2) MECH_CAT 补映射（插在万能逻辑注释行之后）
    add_line = "    '\u5a31\u4e50\u62bd\u8eab': '\u793e\u4f1a\u4e0e\u4eba\u53e3', '\u6570\u636e\u56de\u6263\u00b7\u5b9a\u6027': '\u4e07\u80fd\u903b\u8f91',\n"
    cat_anchor = "    # \u4e07\u80fd\u903b\u8f91\uff1a\u65e0\u69fd\uff0c\u4efb\u4f55\u9898\u90fd\u80fd\u63a5\n"
    assert cat_anchor in s, 'MECH_CAT 万能逻辑注释未找到'
    j = s.index(cat_anchor) + len(cat_anchor)
    s = s[:j] + add_line + s[j:]

    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(s)
    print('OK MECH + MECH_CAT 已加 2 条')


def patch_tpl_json():
    p = 'pwa/data/writing_templates.json'
    with io.open(p, encoding='utf-8', newline='') as f:
        data = json.load(f)
    sec = next(x for x in data['sections'] if x['id'] == 'para2_why')
    sents = sec['sentences']
    exists = {x['tag'] for x in sents if x.get('tag') in ('\u5a31\u4e50\u62bd\u8eab', '\u6570\u636e\u56de\u6263\u00b7\u5b9a\u6027')}
    if exists:
        print('para2_why 已存在新条目：%s（跳过）' % exists)
        return
    idx = next(i for i, x in enumerate(sents) if x.get('tag') == '\u6570\u636e\u56de\u6263')
    new = [
        {'en': NEW_MECH[0][2], 'cn': NEW_MECH[0][3], 'freq': 3, 'tag': NEW_MECH[0][1],
         'fit': 0, 'cat': '\u793e\u4f1a\u4e0e\u4eba\u53e3'},
        {'en': NEW_MECH[1][2], 'cn': NEW_MECH[1][3], 'freq': 3, 'tag': NEW_MECH[1][1],
         'fit': 0, 'cat': '\u4e07\u80fd\u903b\u8f91'},
    ]
    sents[idx + 1:idx + 1] = new
    text = json.dumps(data, ensure_ascii=False, indent=1).replace('\n', '\r\n')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    print('OK para2_why 插入 2 条，count=%d' % len(sents))


if __name__ == '__main__':
    patch_texts()
    patch_mech()
    patch_tpl_json()
