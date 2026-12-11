# -*- coding: utf-8 -*-
"""把句池里「功能重复、质量较次」的句子标 hidden（幂等）。

背景（2026-12-11）：
  用户问「1/2/3 段句池是不是有句意大体一致的句子」→ 核实确有 6 组功能重叠。
  按「保留好点那个」逐组选定保留句，把较次的一句标 hidden:true。
  现有 hidden 机制：swCard() 渲染句子库检索页时过滤 !x.hidden；
  整信正文读 SW.letters[].rows、押题应用读 apply_small_plan.py 的数字索引，
  两者都不走 hidden 过滤 —— 所以 hidden 只让检索页少干扰，不破坏任何引用。

为什么不删句：
  整信 src（如 p1s2#9）和 apply_small_plan.py（如 ('p3', 0, {})）都用数字索引，
  删句会让所有后续索引错位。hidden 不改数组长度/顺序，是唯一安全做法。

组选取舍（保留句 → 藏句）：
  p1s2   [6] 简洁通用邀请（整信在用）  ← [11] 学生会专属邀请
  p1s2   [2] 校方通知（押题在用）      ← [12] 学生会通知
  p1s2   [0] This letter concerns（core）← [8] 更详细谈谈
  padv_s2[1] 押题在用                  ← [2] 几乎同义
  congrats[0] must + 整信 + 押题       ← [1] 同义夸成就
  p3     [0] core + 6 次押题 + alts     ← [1] 3 次押题

真源：本文件 HIDE 字典（key=bank#idx，value=该句英文前缀断言）
可重复执行：已 hidden 的跳过，不产生 diff。
"""
import hashlib
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, 'pwa', 'data', 'small_writing.json')

# bank#idx -> (必藏句英文前缀, 同组保留句英文前缀)  后者仅做存在性断言，防数组错位
HIDE = {
    'p1s2#11': ('On behalf of the Students\' Union, I would like to invite',
                'It gives me great pleasure to invite you'),
    'p1s2#12': ('On behalf of the Students\' Union, I would like to inform',
                'In order to further promote'),
    'p1s2#8': ('I would appreciate the chance to discuss',
               'This letter concerns'),
    'p2_advice_s2#2': ('It would be wise to {{action}} regularly',
                       'In particular, you are advised to {{action}} around'),
    'p2_congrats_s2#1': ('As far as {{topic}} is concerned, your success',
                         'To be more specific, your outstanding achievement'),
    'p3#1': ('You are kindly requested to {{expect}}',
             'I would appreciate it very much if you could {{expect}}'),
}

KEEP_KEYS = ['letters', 'steps', 'guide', 'types', 'func_cards', 'decisions',
             'placeholders', 'notes', 'study', 'teacher', 'framework', 'linkers',
             'func_defaults', 'meta', 'stats']


def md5(obj):
    return hashlib.md5(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()


def main():
    data = json.load(io.open(JSON_PATH, encoding='utf-8'))
    before = {k: md5(data.get(k)) for k in KEEP_KEYS}
    banks = {b['id']: b for b in data['banks']}

    # 先全断言，再写盘（有任何错位就整体不出手）
    for key, (hide_pre, keep_pre) in HIDE.items():
        bid, idx = key.split('#')
        idx = int(idx)
        if bid not in banks:
            raise SystemExit('缺 bank: ' + bid)
        items = banks[bid]['items']
        if idx >= len(items):
            raise SystemExit('%s 越界（len=%d）' % (key, len(items)))
        if not items[idx]['en'].startswith(hide_pre):
            raise SystemExit('%s 文本错位: %s' % (key, items[idx]['en'][:80]))
        if not any(it['en'].startswith(keep_pre) for it in items):
            raise SystemExit('%s 的保留句没找到: %s' % (key, keep_pre))

    changed = 0
    for key, (hide_pre, _keep) in HIDE.items():
        bid, idx = key.split('#')
        it = banks[bid]['items'][int(idx)]
        if it.get('hidden'):
            print('  跳过（已 hidden）%-22s %s' % (key, it['en'][:52]))
        else:
            it['hidden'] = True
            changed += 1
            print('  隐藏 %-22s %s' % (key, it['en'][:52]))

    # 其它块一字不动
    for k in KEEP_KEYS:
        if md5(data.get(k)) != before[k]:
            raise SystemExit('意外改动了非目标块: ' + k)

    text = json.dumps(data, ensure_ascii=False, indent=1)
    # 原文件：CRLF + 末尾无换行（git diff 会显示 \ No newline at end of file）
    with io.open(JSON_PATH, 'w', encoding='utf-8', newline='') as f:
        f.write(text.replace('\n', '\r\n'))
    print('完成：新增 hidden %d 句（总 %d 句 hidden）' % (
        changed, sum(1 for b in data['banks'] for it in b['items'] if it.get('hidden'))))


if __name__ == '__main__':
    main()
