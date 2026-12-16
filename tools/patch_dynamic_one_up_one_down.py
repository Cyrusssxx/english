# -*- coding: utf-8 -*-
"""骨架③「一升一降」去剧透：首句 item1 rose most sharply -> the two moved in opposite directions。
同步：writing_templates.json(skeletons[2] en/cn/struct/demo) + 2011/2014/2019 三年
(apply_en/apply_cn + key_phrases[0]) + writing_apply.json 对应年。幂等。
"""
import io, json, re

ENC = 'utf-8'
TPL = 'pwa/data/writing_templates.json'
YEARS = ['2011', '2014', '2019']

# 英文：首句从句（两种情况：模板占位符 / 真题具体词）
EN_SPOIL = re.compile(r'during which [^.]+? rose most sharply\.')
EN_NEW = 'during which the two moved in opposite directions.'

# 中文：首句从句（apply_cn 无空格「其中国产品牌的上升」/ keyphrase 有空格「其中 {{item1}} 的上升」）
CN_SPOIL = re.compile(r'，其中\s*[^。]+?\s*的上升最为显著。')
CN_NEW = '，其中两者走势相反。'

def subn_en(s):
    return EN_SPOIL.subn(EN_NEW, s, count=1)

def subn_cn(s):
    return CN_SPOIL.subn(CN_NEW, s, count=1)

def load(p):
    return json.load(io.open(p, encoding=ENC))

def save(p, d):
    with io.open(p, 'w', encoding=ENC, newline='') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')

def patch_tpl():
    d = load(TPL)
    s = next(x for x in d['sections'] if x['id'] == 'chart_dynamic')
    k = s['skeletons'][2]
    n = 0
    for fld, sub in (('en', subn_en), ('cn', subn_cn), ('demo', subn_en)):
        v, c = sub(k.get(fld, ''))
        if c:
            k[fld] = v
            n += c
    # struct 首句：['{{item1}}','t'], [' rose most sharply','p'] -> 合并为一句固定片段
    st = k['struct'][0]
    idx = next((i for i, x in enumerate(st) if 'rose most sharply' in x[0]), None)
    if idx is not None:
        prev_t = idx - 1 if idx > 0 and st[idx-1][1] == 't' else None
        # 找 '{{item1}}' 那条 t 片段（紧邻 rose most sharply 之前）
        j = idx
        while j > 0 and st[j-1][1] == 't':
            j -= 1
        newseg = ['the two moved in opposite directions', 'p']
        k['struct'][0] = st[:j] + [newseg] + st[idx+1:]
        n += 1
    # section 级是骨架①口径（前端有 skeletons 时不渲染），镜像 sk0 保证数据一致
    sk0 = s['skeletons'][0]
    for secf, skf in (('en', 'en'), ('cn', 'cn'), ('en_struct', 'struct'), ('demo', 'demo')):
        if s.get(secf) != sk0.get(skf):
            s[secf] = json.loads(json.dumps(sk0.get(skf), ensure_ascii=False))
            n += 1
    save(TPL, d)
    return n

def patch_year_file(path, years):
    d = load(path)
    n = 0
    def walk(o, year):
        nonlocal n
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ('apply_en', 'en') and isinstance(v, str):
                    vv, c = subn_en(v)
                    if c:
                        o[k] = vv
                        n += c
                if k in ('apply_cn', 'cn') and isinstance(v, str):
                    vv, c = subn_cn(v)
                    if c:
                        o[k] = vv
                        n += c
                if k == 'key_phrases' and isinstance(v, list):
                    for kp in v:
                        if not isinstance(kp, dict):
                            continue
                        ke = kp.get('en', '')
                        if 'rose most sharply' in ke:
                            kp['en'] = EN_SPOIL.sub(EN_NEW, ke, count=1)
                            n += 1
                        kc = kp.get('cn', '')
                        if '的上升最为显著' in kc:
                            kp['cn'] = CN_SPOIL.sub(CN_NEW, kc, count=1)
                            n += 1
                walk(v, year)
        elif isinstance(o, list):
            for v in o:
                walk(v, year)
    if 'articles' in d:
        for a in d['articles']:
            if a.get('type') == 'writing_b':
                walk(a.get('apply', {}), '')
    elif isinstance(d, dict):
        for y in years:
            if y in d:
                walk(d[y], y)
    save(path, d)
    return n

if __name__ == '__main__':
    print('tpl:', patch_tpl())
    for y in YEARS:
        print(y + '.json:', patch_year_file('pwa/data/%s.json' % y, []))
    print('writing_apply.json:', patch_year_file('pwa/data/writing_apply.json', YEARS))
