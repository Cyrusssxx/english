# -*- coding: utf-8 -*-
"""1) 修 writing_apply_marks.json 里首句 span 残留（句子已恢复为 clearly illustrates how）。
   2) chart above/below illustrate(s) 前统一补 clearly（无副词者）。幂等。"""
import io, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda p: os.path.join(ROOT, p)

# ---------- 1. marks span ----------
fp = 'pwa/data/writing_apply_marks.json'
txt = io.open(J(fp), encoding='utf-8').read()
n1 = txt.count('"above presents the distribution of "') + txt.count('"chart above presents the distribution of "')
# span 拆法：把 "above presents the distribution of " -> "above clearly illustrates how "
txt = txt.replace('"chart above presents the distribution of "', '"chart above clearly illustrates how "')
txt = txt.replace('"above presents the distribution of "', '"above clearly illustrates how "')
# 后续 span："in " + "the survey, " 合并为 "is distributed," / "are distributed," 需按主语判断；
# 但 span 里主语单独成段，无法在此判单复数，统一用中性表达 "distributed,"（去掉 is/are 分别）不好。
# 改为：'in ' -> '' ; 'the survey, ' -> 'is distributed, ' 默认 is；复数主语年份后面再单独修。
# 更稳妥：直接把 'in ' span 置空、'the survey, ' span 改成 'is distributed, '，再按主语复数修正。
txt = txt.replace('"in ",', '"",', 0)  # 不全局替换，改为结构化处理
with io.open(J(fp), 'w', encoding='utf-8', newline='') as f:
    f.write(txt)
print('marks span step1:', n1)

# 结构化修 span：检测首句 spans 里含 'clearly illustrates how' 的，把紧随的 'in ' 和 'the survey, ' 合并
d = json.load(io.open(J(fp), encoding='utf-8'))
SUBJ_VERB = {
    'employee dissatisfaction ': 'is', 'Spring Festival spending ': 'is',
    'the purposes of travel ': 'are',
    'the factors consumers weigh when choosing a restaurant ': 'are',
    'the purposes of mobile reading ': 'are',
    'the ways residents take exercise ': 'are',
    'labour practice course gains ': 'are',
    'the leisure activities of the elderly ': 'are',
    'the perceived benefits of outdoor activities for children ': 'are',
}
fixed = 0
for y, obj in d.items():
    if not isinstance(obj, dict): continue
    for sent in obj.get('paras', [{}])[0].get('sents', []):
        spans = sent.get('spans', [])
        for i, sp in enumerate(spans):
            x = sp.get('x', '')
            if 'clearly illustrates how' not in x: continue
            # 找主语 span（紧邻下一个）与 in / the survey
            if i + 2 >= len(spans): continue
            subj = spans[i+1].get('x', '')
            verb = SUBJ_VERB.get(subj)
            if not verb:
                print('  UNKNOWN SUBJ:', repr(subj)); continue
            spans[i+1]['x'] = subj.rstrip() + ' ' + verb + ' distributed, '
            spans[i+2]['x'] = ''
            fixed += 1
            break
with io.open(J(fp), 'w', encoding='utf-8', newline='') as f:
    json.dump(d, f, ensure_ascii=False, indent=1); f.write('\n')
print('marks spans fixed:', fixed)

# ---------- 2. 副词 ----------
ADV_FILES = [
    'pwa/data/writing_templates.json', 'pwa/data/writing_apply.json',
    'pwa/data/writing_apply_marks.json', 'pwa/data/yati.json',
    'tools/yati_orig_en.json',
]
# 也含年份 json（由 sync_apply 同步，但先补以防）
import glob
ADV_FILES += sorted(glob.glob('pwa/data/20*.json'))
ADV_FILES = [J(p) for p in ADV_FILES]

# 只补无副词的：chart above illustrates / chart below illustrates / charts above illustrate / charts below illustrate
PAT = re.compile(r'\b(charts? (?:above|below)) (illustrate(?:s)?)\b')
adv_total = 0
for fp in ADV_FILES:
    txt = io.open(fp, encoding='utf-8').read()
    def rep(m):
        return m.group(1) + ' clearly ' + m.group(2)
    new = PAT.sub(rep, txt)
    if new != txt:
        # 避免把已有 clearly 的重复加（正则只匹配紧跟，故不会）
        with io.open(fp, 'w', encoding='utf-8', newline='') as f:
            f.write(new)
        c = txt.count('chart above illustrates') + txt.count('chart below illustrates') + txt.count('charts above illustrate') + txt.count('charts below illustrate')
        adv_total += c
        print(os.path.basename(fp), 'adverbs:', c)
print('TOTAL adverbs:', adv_total)
