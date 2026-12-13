#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按《2.27 考研英语小作文模板》通知（notice）章节补全第一段两句句库。

背景：PDF 2.2 通知＝告示 明确「第一段＝通知概况＋通知目的」，
但 small_writing.json 的 p1s1 只有问候/致谢，p1s2 只有 1 条通知类来意句，
导致通知范文首段第二句只能生造。本脚本定点补句，幂等（按 en 去重），
不重跑 build_small_writing.py（该脚本已被 md 源阻断）。
"""
import json
import io

PATH = 'pwa/data/small_writing.json'

P1S1_NEW = [
    {'en': 'We are pleased to announce that {{topic}} will be held in our university.',
     'cn': '我们很高兴地宣布，我校将举办{{topic}}。',
     'tier': 'ammo', 'must': False, 'freq': 2, 'tag': '通知概况'},
    {'en': 'Attention all students interested in {{topic}} on campus!',
     'cn': '校园里所有对{{topic}}感兴趣的同学请注意！',
     'tier': 'ammo', 'must': False, 'freq': 2, 'tag': '通知概况'},
]

P1S2_NEW = [
    {'en': 'This notice is intended to introduce some details of {{topic}}.',
     'cn': '本通知旨在介绍{{topic}}的一些细节。',
     'ex': [{'en': 'This notice is intended to introduce some details of this contest.',
             'cn': '本通知旨在介绍本次比赛的一些细节。',
             'src': '讲义范例'}],
     'tier': 'ammo', 'must': False, 'freq': 3, 'tag': '通知目的'},
    {'en': 'This notice serves the purpose of introducing {{topic}}.',
     'cn': '本通知的目的是介绍{{topic}}。',
     'tier': 'ammo', 'must': False, 'freq': 2, 'tag': '通知目的'},
    {'en': 'The relevant matters are hereby notified as follows.',
     'cn': '现将相关事宜通知如下。',
     'tier': 'ammo', 'must': False, 'freq': 3, 'tag': '通知目的'},
]

NOTE_TYPE = ('通知不写问候句：第一段＝① 通知概况（Please be informed of… / '
             'We are pleased to announce that…）＋② 通知目的（This notice is intended to introduce…）。'
             '标题居中写 NOTICE，落款写组织名，不写人名。')


def main():
    with io.open(PATH, encoding='utf-8') as f:
        d = json.load(f)

    def bank(bid):
        for b in d['banks']:
            if b['id'] == bid:
                return b
        raise SystemExit('missing bank ' + bid)

    added = []
    for bid, rows in (('p1s1', P1S1_NEW), ('p1s2', P1S2_NEW)):
        b = bank(bid)
        # 先摘掉本脚本曾插入的条目（幂等 + 允许调整插入位置）
        new_ens = {it['en'] for it in rows}
        b['items'] = [it for it in b['items'] if it['en'] not in new_ens]
        if bid == 'p1s1':
            pos = len(b['items'])
        else:
            # p1s2 末尾必须留给「双动词来意句」（回归断言依赖），新句插在它之前
            pos = None
            for i, it in enumerate(b['items']):
                if it.get('tag') == '来意·结合型':
                    pos = i
                    break
            if pos is None:
                pos = len(b['items'])
        for k, it in enumerate(rows):
            b['items'].insert(pos + k, dict(it))
            added.append(bid + ' :: ' + it['en'][:48])

    # 通知整信第一段第二句 → 改为「通知目的」句，并挂到新句库 idx（点句可回源）
    notice = d['letters']['notice']
    p1s2 = bank('p1s2')['items']
    dst = 'This notice is intended to introduce some details of {{topic}}.'
    idx = [i for i, it in enumerate(p1s2) if it['en'] == dst]
    if idx:
        src = 'p1s2#%d' % idx[0]
        notice['rows'][1] = [src, dst, '本通知旨在介绍{{topic}}的一些细节。']
        paras = notice.get('cn_paras') or []
        if paras:
            paras[0] = ('现将{{topic}}的安排通知如下。'
                        '本通知旨在介绍{{topic}}的一些细节。')
        notice['cn_paras'] = paras

    for t in d['types']:
        if t['id'] == 'notice':
            t['note'] = NOTE_TYPE

    with io.open(PATH, 'w', encoding='utf-8', newline='\r\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)

    print('新增 %d 条' % len(added))
    for a in added:
        print('  +', a)
    print('notice 首段第二句 ->', notice['rows'][1][0], notice['rows'][1][1][:56])


if __name__ == '__main__':
    main()
