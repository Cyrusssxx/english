# -*- coding: utf-8 -*-
"""把「统一 8 句位骨架」定点写进 pwa/data/small_writing.json（幂等）。

为什么定点改而不重跑 build_small_writing.py：
  2026-12-10 实测重跑会把源 md 的旧写法写回 banks —— 「I am writing to」复活 2 处、
  变体范文衔接词退回 To begin with / Furthermore、alts 丢失等共 7 处回退。
  所以这里只覆盖 letters / letters.variants / steps 三块，banks / guide / types /
  func_cards / decisions 一律不动，并做哈希断言。

真源：tools/letter_skeleton.py
可重复执行（幂等）：同内容重复跑不产生 diff。
"""
import copy
import hashlib
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import letter_skeleton as SK          # noqa: E402
import p2_effect as P2               # noqa: E402

JSON_PATH = os.path.join(ROOT, 'pwa', 'data', 'small_writing.json')
KEEP_KEYS = ['banks', 'guide', 'types', 'func_cards', 'decisions', 'placeholders',
             'notes', 'study', 'teacher', 'framework', 'linkers', 'func_defaults',
             'meta', 'stats']


def md5(obj):
    return hashlib.md5(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()


def wc(s):
    import re
    return len([x for x in re.split(r'\s+', (s or '').strip()) if re.search(r'[A-Za-z0-9]', x)])


def main():
    data = json.load(io.open(JSON_PATH, encoding='utf-8'))
    before = {k: md5(data.get(k)) for k in KEEP_KEYS}

    # ---- 1. 整信骨架覆盖 ----
    for tid, spec in SK.SKELETON_LETTERS.items():
        if tid not in data['letters']:
            raise SystemExit('letters 缺类型 %s' % tid)
        rows = copy.deepcopy(spec['rows'])
        # 第二段三要点：动作句 + 效果句（真源 p2_effect.py），src 保持不变
        for i, (en, cn) in enumerate(P2.P2_OVERRIDES[tid]):
            rows[3 + i][1] = en
            rows[3 + i][2] = cn
        data['letters'][tid]['rows'] = rows
        # cn_paras 由 rows 自动重算（过渡句 + 三要点两句 = 第二段）
        data['letters'][tid]['cn_paras'] = [
            rows[0][2] + rows[1][2],
            rows[2][2] + ''.join(r[2] for r in rows[3:6]),
            rows[6][2] + rows[7][2],
        ]

    # ---- 1b. 逐信默认话题（2026-12-11：消掉全局 topic 硬套各型的错配）----
    for tid, tdef in SK.LETTER_TOPIC_DEFS.items():
        if tid not in data['letters']:
            raise SystemExit('letters 缺类型 %s（topic_def）' % tid)
        data['letters'][tid]['topic_def'] = copy.deepcopy(tdef)

    # ---- 1c. 逐信默认词覆盖（2026-12-11「默认模板太僵硬」）----
    # 只覆盖与本型语境冲突的全局词（如 invite 的翻译技巧/网课、congrats 的重复话题）。
    for tid, tdefs in SK.LETTER_DEFS.items():
        if tid not in data['letters']:
            raise SystemExit('letters 缺类型 %s（defs）' % tid)
        data['letters'][tid]['defs'] = copy.deepcopy(tdefs)

    # ---- 2. 场景范文（variants）覆盖 ----
    for tid, vs in SK.SKELETON_VARIANTS.items():
        variants = copy.deepcopy(vs)
        for vr in variants:
            ov = P2.P2_VARIANT_OVERRIDES.get((tid, vr['id']))
            if ov:
                for i, (en, cn) in enumerate(ov):
                    vr['rows'][3 + i][1] = en
                    vr['rows'][3 + i][2] = cn
                rr = vr['rows']
                vr['cn_paras'] = [
                    rr[0][2] + rr[1][2],
                    rr[2][2] + ''.join(r[2] for r in rr[3:6]),
                    rr[6][2] + rr[7][2],
                ]
        data['letters'][tid]['variants'] = variants

    # ---- 3. 公私二分判定插进步骤（幂等：按 name 去重，插在「称呼」之后） ----
    steps = [s for s in data.get('steps', []) if s.get('name') != SK.PUBLIC_PRIVATE_STEP['name']]
    idx = next((i for i, s in enumerate(steps) if '称呼' in s.get('name', '')), -1)
    steps.insert(idx + 1, copy.deepcopy(SK.PUBLIC_PRIVATE_STEP))
    for i, s in enumerate(steps):
        s['no'] = i + 1
        if s.get('name') == SK.PUBLIC_PRIVATE_STEP['name']:
            continue  # 刚插入的公私判定自带 layout/compare，勿清
        # 排版字段先清再填，保证幂等、不留旧 layout 残骸
        for k in ('layout', 'compare', 'pairs'):
            s.pop(k, None)
        ov = SK.STEP_OVERRIDES.get(s.get('name', ''))
        if ov:
            s.update(copy.deepcopy(ov))
    data['steps'] = steps

    after = {k: md5(data.get(k)) for k in KEEP_KEYS}
    bad = [k for k in KEEP_KEYS if before[k] != after[k]]
    if bad:
        raise SystemExit('以下板块被意外改动：%s' % bad)

    with io.open(JSON_PATH, 'w', encoding='utf-8', newline='\r\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

    # ---- 校验：8 句位 / 三个固定衔接词 / 词数 ----
    errs = []
    for tid, L in data['letters'].items():
        rows = L['rows']
        if len(rows) != 8:
            errs.append('%s 句数=%d（应为 8）' % (tid, len(rows)))
            continue
        body = ' '.join(r[1] for r in rows)
        if SK.LINKER_1 not in rows[3][1]:
            errs.append('%s 要点① 缺 %s' % (tid, SK.LINKER_1))
        if not rows[4][1].startswith(SK.LINKER_2):
            errs.append('%s 要点② 缺 %s' % (tid, SK.LINKER_2))
        if not rows[5][1].startswith(SK.LINKER_3):
            errs.append('%s 要点③ 缺 %s' % (tid, SK.LINKER_3))
        if len(L.get('cn_paras', [])) != 3:
            errs.append('%s cn_paras 段数=%d' % (tid, len(L.get('cn_paras', []))))
        n = wc(body)
        if n < 100:
            errs.append('%s 正文仅 %d 词（应 ≥100）' % (tid, n))
        # 2026-12-11 用户明确「超了一点点不用管」：145 为兜底，别为压词数牺牲句子具体度
        if n > 145:
            errs.append('%s 正文 %d 词（应 ≤145）' % (tid, n))
        # 三要点：每行必须「动作句. + 效果句.」两句，且每句 ≤22 词
        for i in (3, 4, 5):
            en = rows[i][1]
            sents = [s for s in en.split('. ') if s.strip()]
            if len(sents) < 2:
                errs.append('%s 要点%d 不足两句: %s' % (tid, i - 2, en[:60]))
            for s in sents:
                if wc(s) > 22:
                    errs.append('%s 要点%d 单句 %d 词（>22）: %s' % (tid, i - 2, wc(s), s[:60]))
        print('  %-9s 8 句 · %3d 词 · ①②③ 动作+效果 ✓' % (tid, n))
    for tid, vs in data['letters'].items():
        for vr in (vs.get('variants') or []):
            if len(vr['rows']) != 8:
                errs.append('%s:%s 句数=%d（应为 8）' % (tid, vr['id'], len(vr['rows'])))
            n = wc(' '.join(r[1] for r in vr['rows']))
            if n > 145:
                errs.append('%s:%s 正文 %d 词（应 ≤145）' % (tid, vr['id'], n))
            print('  %-9s [%s] 8 句 · %3d 词' % (tid, vr['id'], n))
    print('  steps %d 条（公私判定已插入）' % len(data['steps']))
    if errs:
        for e in errs:
            print('  ✗ ' + e)
        raise SystemExit('骨架校验未通过')
    print('骨架校验通过 ✓（banks/guide/types/func_cards/decisions 哈希未变）')


if __name__ == '__main__':
    main()
