# -*- coding: utf-8 -*-
"""2026-12-11：把小作文默认填充词里错配/生硬/跨题型冲突的项换成中性通用说法（幂等）。

改动清单：
  1. 全局 topic  the charity sale → this event（30+ 处跨题型通用示例，义卖硬套各型会冲突）
  2. 全局 action  starting your job search → improving your English（和 goal/task/gain 同主题）
  3. 倡议书骨架 {{problem}} → {{social_issue}}（problem 保留给投诉信电池续航；
     全局若改成"环境污染"会毁掉投诉句 "{{problem}} appeared three days after it arrived"）
  4. FUNC_DEFAULTS 加 social_issue = environmental pollution
  5. 两句坏句修正：
     - "glad to hear that {{topic}}" → "glad to hear that you are interested in {{topic}}"（缺谓语）
     - "majoring in {{topic}}" → "majoring in {{major}}" + major 默认词（topic 不能当专业）
  6. 自带 def 里写死的 charity sale / job search → 中性说法（逐句 def 会压过全局，必须一并改）

只改 small_writing_extra.py，JSON 由后续定点同步写盘；不重跑 build_small_writing.py。
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', 'small_writing_extra.py')

s = io.open(SRC, encoding='utf-8').read()
orig = s
n = 0

# 幂等：已替换过（新值在、旧值不在）直接退出
if "'topic': {'en': 'this event', 'cn': '这次活动'}" in s and "'topic': {'en': 'the charity sale'" not in s:
    print('已替换过，无需改动')
    raise SystemExit(0)


def sub(old, new, expect=1):
    global s, n
    c = s.count(old)
    if c != expect:
        raise SystemExit('命中数不符（期望 %d 实际 %d）: %s' % (expect, c, old[:90]))
    s = s.replace(old, new)
    n += c


# ---- 1. 全局默认词 ----
sub("'topic': {'en': 'the charity sale', 'cn': '义卖活动'}",
    "'topic': {'en': 'this event', 'cn': '这次活动'}")
sub("    'action': {'en': 'starting your job search', 'cn': '开始求职'},",
    "    'action': {'en': 'improving your English', 'cn': '提高你的英语水平'},")

# 因果链骨架的多行 def（缩进不同，单独精确替换）
sub('''               "action": {
                "en": "starting your job search",
                "cn": "开始求职"
               },''',
    '''               "action": {
                "en": "improving your English",
                "cn": "提高你的英语水平"
               },''')
# 因果链 result 原是求职语境（decide where you would like to work），改成与 goal 同向
sub('''               "result": {
                "en": "decide where you would like to work",
                "cn": "决定想去哪里工作"
               },''',
    '''               "result": {
                "en": "make steady progress",
                "cn": "稳步进步"
               },''')

# ---- 2. social_issue：插在 problem 后 ----
sub("    'problem': {'en': 'battery life', 'cn': '电池续航'},\n",
    "    'problem': {'en': 'battery life', 'cn': '电池续航'},\n"
    "    'social_issue': {'en': 'environmental pollution', 'cn': '环境污染'},\n")

# ---- 3. 倡议书骨架：problem → social_issue（同时改 en 和 cn）----
sub("As {{problem}} becomes increasingly severe, our daily lives are being affected.",
    "As {{social_issue}} becomes increasingly severe, our daily lives are being affected.")
sub("随着{{problem}}日益严重，我们的日常生活正受到影响。",
    "随着{{social_issue}}日益严重，我们的日常生活正受到影响。")

# ---- 4. 两句坏句 ----
sub("'Thanks for your email. I am very glad to hear that {{topic}}.', 'cn': '谢谢你的来信。很高兴得知{{topic}}。'",
    "'Thanks for your email. I am very glad to hear that you are interested in {{topic}}.', 'cn': '谢谢你的来信。很高兴得知你对{{topic}}感兴趣。'")
sub("'I am an undergraduate at a university, majoring in {{topic}}.', 'cn': '我是一名大学生，专业是{{topic}}。'",
    "'I am an undergraduate at a university, majoring in {{major}}.', 'cn': '我是一名大学生，专业是{{major}}。'")

# major 默认词插在 EXTRA_TOKENS_CN 之后便于查找 —— 放到 FUNC_DEFAULTS 的 work 后
sub("    'work': {'en': 'the classic Chinese novel The White Snake', 'cn': '中国经典小说《白蛇传》'},\n",
    "    'work': {'en': 'the classic Chinese novel The White Snake', 'cn': '中国经典小说《白蛇传》'},\n"
    "    'major': {'en': 'Computer Science', 'cn': '计算机科学'},\n")

# ---- 5. 自带 def 里写死的 charity sale / job search（逐句 def 压过全局，必须一并改）----
sub("'def': {'topic': {'en': 'organize a charity sale on campus', 'cn': '在校内组织一场义卖'}}",
    "'def': {'topic': {'en': 'organize a campus reading event', 'cn': '在校内组织一场读书活动'}}")
sub("'def': {'action': {'en': 'starting your job search', 'cn': '开始求职'},\n"
    "                     'prep': {'en': 'learning about different cities in China', 'cn': '了解中国不同城市'},\n"
    "                     'result': {'en': 'you can decide where you would like to work', 'cn': '决定想去哪里工作'}}",
    "'def': {'action': {'en': 'improving your English', 'cn': '提高你的英语水平'},\n"
    "                     'prep': {'en': 'learning about the basics', 'cn': '了解基础知识'},\n"
    "                     'result': {'en': 'you can make steady progress', 'cn': '稳步进步'}}")

if s == orig:
    raise SystemExit('无改动')

io.open(SRC, 'w', encoding='utf-8', newline='').write(s)
print('替换 %d 处 → %s' % (n, SRC))
