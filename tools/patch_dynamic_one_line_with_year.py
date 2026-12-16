# -*- coding: utf-8 -*-
"""骨架②「一条线在走」细节句补年份位置：
from {{num1}} to {{num2}} -> from {{num1}} in {{time1}} to {{num2}} in {{time2}}
（对齐 yati NO31 范文 from 20% in 2013 to 49% in 2025 的讲义写法）
同步 en/cn/struct/alts。幂等。年份范文与 demo 是真题原文，不动。
"""
import io, json

ENC = 'utf-8'
TPL = 'pwa/data/writing_templates.json'

EN_OLD = 'from {{num1}} to {{num2}}'
EN_NEW = 'from {{num1}} in {{time1}} to {{num2}} in {{time2}}'
CN_OLD = '从 {{num1}} 逐步升至 {{num2}}'
CN_NEW = '从 {{time1}} 年的 {{num1}} 逐步升至 {{time2}} 年的 {{num2}}'

def main():
    d = json.load(io.open(TPL, encoding=ENC))
    s = next(x for x in d['sections'] if x['id'] == 'chart_dynamic')
    k = s['skeletons'][1]
    n = 0
    # demo 是 2023 真题原文（from 8.80% to 25.40%），保持原样，不改
    for fld, old, new in (('en', EN_OLD, EN_NEW), ('cn', CN_OLD, CN_NEW)):
        v = k.get(fld, '')
        if old in v:
            k[fld] = v.replace(old, new, 1)
            n += 1
    # struct 细节句
    for seg in k['struct'][1]:
        if seg[0] == ' from {{num1}} to {{num2}}':
            seg[0] = ' from {{num1}} in {{time1}} to {{num2}} in {{time2}}'
            n += 1
    # alts 补简写可选
    alts = k.setdefault('alts', {})
    if 'in {{time}}' not in json.dumps(alts, ensure_ascii=False):
        alts['from {{num1}} in {{time1}} to {{num2}} in {{time2}}'] = 'from {{num1}} to {{num2}}（简写，不强调年份时）'
        n += 1
    with io.open(TPL, 'w', encoding=ENC, newline='') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('replaced:', n)

if __name__ == '__main__':
    main()
