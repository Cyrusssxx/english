# -*- coding: utf-8 -*-
"""同步中文首句到恢复后的英文口径：
- 模板 cn：上述 X 图呈现了 Y 年 topic 的分布 -> 该 X 图清晰地展示了 topic 的分布情况
- apply_cn 9 篇静态图：X 呈现了…的分布。具体而言，A 以 N% 位居首位，其后是 B，分别占… -> 清晰展示 + 占比多样化
- 结构说明 note/subtitle 同步
幂等。"""
import io, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda p: os.path.join(ROOT, p)

# ---- 模板 cn ----
fp = 'pwa/data/writing_templates.json'
d = json.load(io.open(J(fp), encoding='utf-8'))
s = [x for x in d['sections'] if x.get('id') == 'chart_static'][0]
s['cn'] = ('该 {{chart}} 图清晰地展示了 {{topic}} 的分布情况。具体而言，{{item1}} 占 {{percent1}}，'
           '{{item2}} 被 {{percent2}} 的人选择，{{item3}} 占 {{percent3}}，'
           '而 {{item4}} 则以 {{percent4}} 位居末位。从这些数据可以明显看出，{{phenomenon}}。')
s['note'] = ('三句一条线：第一句用 clearly illustrates how … is distributed 只说分布（不再用 with 点最大项，与后面细节句重复）'
             '→ To be specific 后四项占比词各异：首项 accounts for、次项 is chosen by、第三项 makes up、末项 comes last at，'
             '避免清一色 at；It is apparent from the statistics that + 社会现象收束。')
s['subtitle'] = ('适用：饼图 / 柱状图的占比分布（只比比例，没有时间变化）；开头用 clearly illustrates how … is distributed '
                 '→ 四项占比词各异（accounts for / is chosen by / makes up / comes last at）→ 社会现象')
# phrases 中文
def conv_pair(p):
    if isinstance(p, list) and p and 'distribution' in str(p[0]):
        p[1] = '清晰地展示了…的分布情况'
    return p
s['phrases'] = [conv_pair(p) for p in s.get('phrases', [])]
with io.open(J(fp), 'w', encoding='utf-8', newline='') as f:
    json.dump(d, f, ensure_ascii=False, indent=1); f.write('\n')
print('template cn/note/subtitle done')

# ---- apply_cn 9 篇静态图 ----
fp = 'pwa/data/writing_apply.json'
d = json.load(io.open(J(fp), encoding='utf-8'))
CN = {
 '2012': ('上表清晰地展示了本次调查中员工不满意比例的分布。','该组占 64%，40 岁及以下组被 33.3% 的人选择，而 50 岁以上组则以 10% 位居末位。'),
 '2015': ('上述饼状图清晰地展示了本次调查中春节假期花销的分布。','给亲友买礼物占 40%，与亲友聚餐被 20% 的人选择，出行占 20%，而其他花销则以 20% 位居末位。'),
 '2016': ('上述饼状图清晰地展示了本次调查中旅游目的的分布。','欣赏风景占 37%，缓解压力被 33% 的人选择，其他目的占 15%，而锻炼独立性则以 6% 位居末位。'),
 '2018': ('上述饼状图清晰地展示了消费者选择餐馆时考虑因素的分布。','特色占 36.3%，服务被 26.8% 的人选择，就餐环境占 23.8%，而其他因素则以 4.7% 位居末位。'),
 '2020': ('上述饼状图清晰地展示了本次调查中手机阅读目的的分布。','获取知识占 59.5%，打发时间被 21.3% 的人选择，获取信息占 17.0%，而其他目的则以 2.2% 位居末位。'),
 '2021': ('上述柱状图清晰地展示了本次调查中居民锻炼方式的分布。','独自锻炼占 54.3%，与朋友锻炼被 47.7% 的人选择，与家人锻炼占 23.9%，而团队运动则以 15.8% 位居末位。'),
 '2024': ('上述柱状图清晰地展示了本次调查中劳动实践课程收获的分布。','获取相关知识占 91.3%，提高实践能力被 84.8% 的人选择，获得愉悦心情占 54.4%，而增强合作能力则以 32.6% 位居末位。'),
 '2025': ('上述柱状图清晰地展示了本次调查中老年人休闲活动的分布。','看电视占 90.8%，散步被 68.3% 的人选择，种花占 34.7%，而下棋则以 18.4% 位居末位。'),
 '2026': ('上述柱状图清晰地展示了本次调查中儿童户外活动益处的分布。','满足好奇心占 54.6%，提高观察力被 54.5% 的人选择，增强体质占 33.2%，而加强亲子互动则以 31.2% 位居末位。'),
}
fixed = 0
for y, (first, second) in CN.items():
    if y not in d: continue
    cn = d[y].get('apply_cn', '')
    parts = cn.split('\n')
    if not parts: continue
    old = parts[0]
    if '呈现' not in old: continue
    # 保留原句剩余部分（"从这些数据可以明显看出…"）
    tail = old.split('。', 2)
    rest = tail[2] if len(tail) > 2 else ''
    parts[0] = first + second + ('。' + rest if rest else '')
    d[y]['apply_cn'] = '\n'.join(parts)
    fixed += 1
with io.open(J(fp), 'w', encoding='utf-8', newline='') as f:
    json.dump(d, f, ensure_ascii=False, indent=1); f.write('\n')
print('apply_cn fixed:', fixed)
