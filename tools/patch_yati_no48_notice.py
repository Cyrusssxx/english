#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""NO48「英文校园地图纠错通知」按《2.27 小作文模板》通知章节重写首段，并统一截止日期。

用户 2026-12-14 反馈：首段第二句生造（"introduce the revision of…"），且没点明
「学校正在更新地图 + 请协助纠错」。按讲义「第一段＝通知概况＋通知目的」重写：

  ① The International Student Office is preparing a new edition of the English campus map.
  ② This notice is intended to explain how to report errors on it and what information to provide.

同时：第二段提交方式不再重复日期（Dec 8 只在尾段出现一次），删掉过重的 led you astray。
作用于 tools/yati_orig_en.json + tools/yati_orig_cn.py 两份真源，幂等；改完请重跑
build_yati_template.py。
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN_FP = os.path.join(ROOT, 'tools', 'yati_orig_en.json')
CN_FP = os.path.join(ROOT, 'tools', 'yati_orig_cn.py')

EN_OLD_P1 = ('Attention all international students! This notice is intended to introduce '
             'the revision of the English campus map. We invite you to report any details '
             'that have led you astray.')
EN_NEW_P1 = ('The International Student Office is preparing a new edition of the English '
             'campus map. This notice is intended to explain how to report errors on it '
             'and what information to provide.')
S_OLD_P1 = ['Attention all international students! This notice is intended to introduce the '
            'revision of the English campus map.',
            'We invite you to report any details that have led you astray.']
S_NEW_P1 = ['The International Student Office is preparing a new edition of the English campus map.',
            'This notice is intended to explain how to report errors on it and what information to provide.']

TAIL_OLD = 'Beyond that, please use the map feedback form by December 8. Mark the spot on a screenshot and suggest a corrected label or location.'
TAIL_NEW = 'To submit a report, please fill in the map feedback form. Mark the spot on a screenshot and suggest a corrected label or location.'

END_OLD = 'We would appreciate it if you could send your corrections before December 20.'
END_NEW = 'We would appreciate it if you could send your corrections before December 8.'

CN_OLD = ['各位国际同学请注意！本通知旨在说明英文校园地图的修订事宜。',
          '我们邀请大家报告任何曾让你走错路的信息。']
CN_NEW = ['国际学生办公室正在制作新版英文校园地图。',
          '本通知旨在说明如何报告地图上的错误，以及需要提供哪些信息。']
CN_TAIL_OLD = '除此之外，请在 12 月 8 日前使用地图反馈表。在截图中标出位置，并建议正确的名称或地点。'
CN_TAIL_NEW = '如需提交报告，请填写地图反馈表。在截图上标出位置，并注明正确的名称或地点。'
CN_END_OLD = '如果你能在 12 月 20 日前发送勘误，我们将非常感激。'
CN_END_NEW = '如果你能在 12 月 8 日前发送勘误，我们将非常感激。'


def main():
    with io.open(EN_FP, encoding='utf-8') as f:
        d = json.load(f)
    blk = d['48']['blocks']
    log = []

    # 第一段
    if blk[2]['v'] == EN_NEW_P1 and blk[2]['sents'] == S_NEW_P1:
        log.append('P1 已是新版')
    else:
        assert blk[2]['v'] == EN_OLD_P1, 'NO48 P1 原文不匹配'
        blk[2]['v'] = EN_NEW_P1
        blk[2]['sents'] = list(S_NEW_P1)
        log.append('P1 已重写')

    # 第二段第三句（提交方式：去重复日期）
    if TAIL_NEW in blk[3]['sents']:
        log.append('P2 已是新版')
    else:
        assert TAIL_OLD in blk[3]['v'], 'NO48 P2 原文不匹配'
        blk[3]['v'] = blk[3]['v'].replace(TAIL_OLD, TAIL_NEW)
        blk[3]['sents'] = [TAIL_NEW if s == TAIL_OLD else s for s in blk[3]['sents']]
        log.append('P2 提交方式去日期')

    # 第三段第二句（截止日统一为 Dec 8）
    if END_NEW in blk[4]['sents']:
        log.append('P3 已是新版')
    else:
        assert END_OLD in blk[4]['v'], 'NO48 P3 原文不匹配'
        blk[4]['v'] = blk[4]['v'].replace(END_OLD, END_NEW)
        blk[4]['sents'] = [END_NEW if s == END_OLD else s for s in blk[4]['sents']]
        log.append('P3 截止日统一')

    with io.open(EN_FP, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)

    # 中文源（本文件由 sync_yati_orig_from_data.py 生成，格式规整，直接字面量替换）
    with io.open(CN_FP, encoding='utf-8') as f:
        src = f.read()
    for old, new in list(zip(CN_OLD, CN_NEW)) + [(CN_TAIL_OLD, CN_TAIL_NEW), (CN_END_OLD, CN_END_NEW)]:
        a = '   %s,\n' % json.dumps(old, ensure_ascii=False)
        b = '   %s,\n' % json.dumps(new, ensure_ascii=False)
        if b in src:
            continue
        assert a in src, 'CN 字面量未命中：' + old[:20]
        src = src.replace(a, b)
        log.append('CN 已改：' + old[:16])
    with io.open(CN_FP, 'w', encoding='utf-8', newline='\n') as f:
        f.write(src)

    print('；'.join(log))


if __name__ == '__main__':
    main()
