#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""反向同步：从定稿产物 pwa/data/yati.json 重建两份真源。

背景（2026-12-14）：上一轮图表开头 / P3 共识句是在 pwa/data/yati.json 上定点改的，
tools/yati_orig_en.json 没跟上；一旦重跑 build_yati_template.py 就会把图表范文
回退成旧结构。本脚本以产物为准反向导出，让真源与产物对齐，重跑幂等。

  · tools/yati_orig_en.json  ← item.title + blocks[k/v/sents.en]
  · tools/yati_orig_cn.py    ← CN[no][bi][si] = sents.cn（保留文件头注释）

不动 swap（由 yati_swaps.py 注入）。执行后应重跑 build_yati_template.py 校验。
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'pwa', 'data', 'yati.json')
EN_FP = os.path.join(ROOT, 'tools', 'yati_orig_en.json')
CN_FP = os.path.join(ROOT, 'tools', 'yati_orig_cn.py')

CN_HEAD = '''# -*- coding: utf-8 -*-
"""押题范文逐句中文译文（真源之一）。

对应 tools/yati_orig_en.json 的分句骨架：CN[no][block_idx][sent_idx] = 中文。
逐句中文供「点句看译文 / 整篇中文对照」使用。
中文要求：准确、完整、自然，不夹英文，不残留占位符。
"""

CN = {
'''


def main():
    with io.open(DATA, encoding='utf-8') as f:
        d = json.load(f)

    items = sorted((it for g in d['groups'] for it in g['items']), key=lambda x: x['no'])
    EN, CN = {}, {}
    for it in items:
        no = it['no']
        EN[str(no)] = {
            'title': it['title'],
            'blocks': [{'k': b['k'], 'v': b['v'],
                        'sents': [s['en'] for s in b.get('sents', [])]}
                       for b in it['blocks']],
        }
        CN[no] = [[s['cn'] for s in b.get('sents', [])] for b in it['blocks']]

    with io.open(EN_FP, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(EN, f, ensure_ascii=False, indent=1)

    out = [CN_HEAD]
    for no in sorted(CN):
        out.append(' %d: [\n' % no)
        for seg in CN[no]:
            out.append('  [\n')
            for cn in seg:
                out.append('   %s,\n' % json.dumps(cn, ensure_ascii=False))
            out.append('  ],\n')
        out.append(' ],\n')
    out.append('}\n')
    with io.open(CN_FP, 'w', encoding='utf-8', newline='\n') as f:
        f.write(''.join(out))

    print('导出 %d 篇：EN=%d 字节，CN=%d 行' % (len(CN), os.path.getsize(EN_FP),
                                              len(''.join(out).splitlines())))


if __name__ == '__main__':
    main()
