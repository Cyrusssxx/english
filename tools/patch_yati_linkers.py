# -*- coding: utf-8 -*-
"""把 12 篇小作文范文的旧衔接词同步到新模板口径（2026-12-02）。

英中真源 + swap 前缀三处同步，带命中数断言，可重复运行（幂等）。
中文中性直译、方便背诵。大作文（非 SMALL_NOS）一律不动。

映射：
  To start with,          -> One point worth noting is that   / 值得注意的一点是，
  More importantly,       -> Equally importantly,            / 同样重要的是，
    （通知/纪要类 NO25/26 -> Beyond that,                     / 除此之外，）
  Last but not least,     -> Finally,                        / 最后，

用法：python tools/patch_yati_linkers.py
"""
import json, io, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN_FILE = os.path.join(ROOT, 'tools', 'yati_orig_en.json')
CN_FILE = os.path.join(ROOT, 'tools', 'yati_orig_cn.py')
SWAP_FILE = os.path.join(ROOT, 'tools', 'yati_swaps.py')

SMALL_NOS = {19, 20, 21, 22, 23, 24, 25, 26, 32, 39, 40, 41, 42}
BEYOND_NOS = {25, 26}   # 通知/纪要：第二点用 Beyond that，并列亮点/措施

EN_MAP = {
    'To start with, ': 'One point worth noting is that ',
    'More importantly, ': 'Equally importantly, ',
    'Last but not least, ': 'Finally, ',
}
CN_MAP = {
    '首先，': '值得注意的一点是，',
    '更重要的是，': '同样重要的是，',
    '最后但同样重要的是，': '最后，',
}

# ── 1. 英文真源 ──────────────────────────────────────────────
with io.open(EN_FILE, encoding='utf-8') as f:
    EN = json.load(f)
en_hits = {}
for no_s, v in EN.items():
    no = int(no_s)
    if no not in SMALL_NOS:
        continue
    for bi, b in enumerate(v['blocks']):
        for si, s in enumerate(b['sents']):
            for old, new in EN_MAP.items():
                if s.startswith(old):
                    if old == 'More importantly, ' and no in BEYOND_NOS:
                        new = 'Beyond that, '
                    b['sents'][si] = new + s[len(old):]
                    en_hits[(no, bi, si, old)] = new
                    break
    # v 段落同句也要同步（v = ' '.join(sents) 的原文，构建期不重算，必须手改）
    for bi, b in enumerate(v['blocks']):
        v_new = b['v']
        v_new = v_new.replace('To start with, ', 'One point worth noting is that ')
        v_new = v_new.replace('Last but not least, ', 'Finally, ')
        if no in BEYOND_NOS:
            v_new = v_new.replace('More importantly, ', 'Beyond that, ')
        else:
            v_new = v_new.replace('More importantly, ', 'Equally importantly, ')
        b['v'] = v_new

with io.open(EN_FILE, 'w', encoding='utf-8', newline='') as f:
    json.dump(EN, f, ensure_ascii=False, indent=1)
    f.write('\n')

# ── 2. 中文真源（逐 NO 块逐句，句首映射）────────────────────
cn_src = io.open(CN_FILE, encoding='utf-8').read()
# 解析出 CN 字典以定位，再按「块索引/句索引」精确替换字符串
import importlib.util
_spec = importlib.util.spec_from_file_location('yati_orig_cn', CN_FILE)
_mod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_mod)
CN = _mod.CN

cn_hits = {}
for no in SMALL_NOS:
    if no not in CN:
        continue
    for bi, segs in enumerate(CN[no]):
        for si, cn in enumerate(segs):
            for old, new in CN_MAP.items():
                if cn.startswith(old):
                    if old == '更重要的是，' and no in BEYOND_NOS:
                        new = '除此之外，'
                    cn_hits[(no, bi, si, old)] = new
                    break

# 中文按「旧整句 -> 新整句」全局替换（同一句在文件里只出现一次，带断言）
for (no, bi, si, old), new in cn_hits.items():
    old_line = CN[no][bi][si]
    new_line = new + old_line[len(old):]
    n = cn_src.count('"' + old_line + '"')
    if n != 1:
        raise SystemExit('中文命中数异常 NO%d B%dS%d 「%s」= %d' % (no, bi, si, old_line[:24], n))
    cn_src = cn_src.replace('"' + old_line + '"', '"' + new_line + '"')

with io.open(CN_FILE, 'w', encoding='utf-8', newline='') as f:
    f.write(cn_src)

# ── 3. swap 前缀同步 ────────────────────────────────────────
sw_src = io.open(SWAP_FILE, encoding='utf-8').read()
sw_hits = 0
for old, new in EN_MAP.items():
    for m in re.finditer(r"'match': '" + re.escape(old) + r"([^']*)'", sw_src):
        sw_hits += 1
        sw_src = sw_src.replace("'match': '" + old + m.group(1) + "'",
                                "'match': '" + new + m.group(1) + "'")
for no in BEYOND_NOS:
    for m in re.finditer(r"'match': 'More importantly, ([^']*)'", sw_src):
        sw_hits += 1
        sw_src = sw_src.replace("'match': 'More importantly, " + m.group(1) + "'",
                                "'match': 'Beyond that, " + m.group(1) + "'")
with io.open(SWAP_FILE, 'w', encoding='utf-8', newline='') as f:
    f.write(sw_src)

print('英文命中 %d 条 / 中文命中 %d 条 / swap 前缀 %d 条' % (len(en_hits), len(cn_hits), sw_hits))
print('（幂等脚本：已升级过则命中 0；NO41 无旧衔接词，NO22 无第一点）')
