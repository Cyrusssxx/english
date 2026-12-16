# -*- coding: utf-8 -*-
"""把 yati 图表范文中仍在复述数据的 It is apparent 句改成「背后信息」概括句。
定点替换真源，幂等。NO7 / NO44。
"""
import io

EN = 'tools/yati_orig_en.json'
CN = 'tools/yati_orig_cn.py'

PAIRS = [
    # (英文旧, 英文新, 中文旧, 中文新, 英文出现次数)
    (
        'It is apparent from the statistics that new energy vehicles overtook fuel vehicles in May, but the latter regained the lead in June.',
        'It is apparent from the statistics that new energy vehicles are gaining growing ground in the domestic market.',
        '从这些数据可以明显看出，新能源汽车5月实现反超，但6月燃油车重新领先。',
        '从这些数据可以明显看出，新能源汽车正在国内市场逐步扩大优势。',
        2,
    ),
    (
        'It is apparent from the statistics that improving physical fitness ranks first at 54.1%, followed by relieving stress at 32.3%.',
        'It is apparent from the statistics that physical fitness and stress relief are the main motives behind young people\'s exercise.',
        '从这些数据可以明显看出，强身健体占54.1%，缓解压力被32.3%的人选择。',
        '从这些数据可以明显看出，强身健体和缓解压力是年轻人锻炼的主要动机。',
        2,
    ),
]


def rw(path, fn):
    s = io.open(path, encoding='utf-8').read()
    ns = fn(s)
    if ns != s:
        io.open(path, 'w', encoding='utf-8', newline='').write(ns)
    return ns


for en_old, en_new, cn_old, cn_new, en_cnt in PAIRS:
    def en_fn(s, old=en_old, new=en_new, cnt=en_cnt):
        c = s.count(old)
        if c == 0:
            if s.count(new) == cnt:
                return s
            raise SystemExit('EN 锚点未命中: %s' % old[:60])
        if c != cnt:
            raise SystemExit('EN 出现次数异常 %d != %d: %s' % (c, cnt, old[:60]))
        return s.replace(old, new)
    rw(EN, en_fn)

    def cn_fn(s, old=cn_old, new=cn_new):
        c = s.count(old)
        if c == 0:
            if s.count(new) == 1:
                return s
            raise SystemExit('CN 锚点未命中: %s' % old[:60])
        if c != 1:
            raise SystemExit('CN 出现次数异常 %d: %s' % (c, old[:60]))
        return s.replace(old, new)
    rw(CN, cn_fn)

print('OK: NO7 / NO44 背后信息句已写入真源')
