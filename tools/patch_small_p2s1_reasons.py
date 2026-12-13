#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""整信背诵：第二段首句统一模板化为「The primary reasons for my … are as follows.」

用户 2026-12-14（时间紧）：「The primary reasons for my…are as follows. 这个作为第二段首段，
全部模板化」。做法：每种信型把 p2s1 换成同一句式、只换名词，背一句顶十句。
通知例外：第二段是"安排"不是"理由"，用同构的 The main arrangements for {{topic}} are as follows.
（避免刚修完的通知跑题问题复现）。幂等。
"""
import io
import json

PATH = 'pwa/data/small_writing.json'

NEW = {
    'intro': ('The primary reasons for my recommendation are as follows.',
              '我推荐它的主要理由如下。'),
    'advice': ('The primary reasons for my suggestions are as follows.',
               '我提出这些建议的主要理由如下。'),
    'notice': ('The main arrangements for {{topic}} are as follows.',
               '本次活动的主要安排如下。'),
    'invite': ('The primary reasons for my invitation are as follows.',
               '我发出邀请的主要理由如下。'),
    'inquire': ('The primary reasons for my questions are as follows.',
                '我提出这些疑问的主要理由如下。'),
    'opinion': ('The primary reasons for my view are as follows.',
                '我持这一看法的主要理由如下。'),
    'thanks': ('The primary reasons for my gratitude are as follows.',
               '我深表感谢的主要理由如下。'),
    'congrats': ('The primary reasons for my congratulations are as follows.',
                 '我致以祝贺的主要理由如下。'),
    'apology': ('The primary reasons for my apology are as follows.',
                '我致歉的主要理由如下。'),
    'complaint': ('The primary reasons for my complaint are as follows.',
                  '我提出投诉的主要理由如下。'),
}

BANK = [
    {'en': 'The primary reasons for my view are as follows.',
     'cn': '我持这一看法的主要理由如下。',
     'tier': 'core', 'must': True, 'freq': 3, 'tag': '理由引出'},
    {'en': 'The primary reasons for my suggestions are as follows.',
     'cn': '我提出这些建议的主要理由如下。',
     'tier': 'ammo', 'must': False, 'freq': 3, 'tag': '建议'},
    {'en': 'The main arrangements for {{topic}} are as follows.',
     'cn': '本次活动的主要安排如下。',
     'tier': 'ammo', 'must': False, 'freq': 3, 'tag': '活动安排'},
]


def fix_block(node, tid, log):
    """改写 rows 里的 p2s1 行 + 对应 cn_paras"""
    rows = node.get('rows')
    if not rows:
        return
    en, cn = NEW[tid]
    old_cn = None
    for r in rows:
        if str(r[0]).startswith('p2s1'):
            if r[1] == en:
                continue
            old_cn = r[2]
            r[1], r[2] = en, cn
            log.append(tid + ' :: ' + en[:44])
    if old_cn and old_cn != cn:
        for k, p in enumerate(node.get('cn_paras') or []):
            if old_cn in p:
                node['cn_paras'][k] = p.replace(old_cn, cn)


def main():
    with io.open(PATH, encoding='utf-8') as f:
        d = json.load(f)

    log = []
    for tid in NEW:
        node = (d['letters'] or {}).get(tid)
        if not node:
            continue
        fix_block(node, tid, log)
        for v in node.get('variants') or []:
            fix_block(v, tid, log)

    for b in d['banks']:
        if b['id'] == 'p2s1':
            b['items'] = [dict(x) for x in BANK]

    with io.open(PATH, 'w', encoding='utf-8', newline='\r\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)

    print('改写 %d 处' % len(log))
    for x in log[:26]:
        print('  ·', x)


if __name__ == '__main__':
    main()
