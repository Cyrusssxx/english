# -*- coding: utf-8 -*-
"""整信质检第二轮：修第一轮引入的重复 + 补 func_defaults 同步（2026-12-11 晚，一次性）。

第一轮留下的问题：
  a) advice 07 新写的 "wish you steady progress" 与 04 句 "make steady progress" 撞词
  b) advice 06 "I hope you will find" 与 01 "which I hope may be of use" 撞 hope（全文 hope 3 次）
  c) notice 05 -> 01/02/04 连出 4 次 event
  d) notice 06 仍是 "the annual English speech contest can be properly arranged"，speech/contest 各再 +1
  e) inquire 05 "local practice" 与 01/03 的 local 撞，且换题后不通用
  f) JSON func_defaults.aspect1 未同步（patch_letter_skeleton 不写全局默认词 —— 老坑）

用法：python tools/apply_letter_polish_round2.py
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

EDITS = [
    # a/b. advice 尾段
    ("tools/letter_skeleton.py",
     "            ['p3#0', 'I hope you will find these suggestions helpful when you put them into practice.',",
     "            ['p3#0', 'You may find these suggestions helpful when you put them into practice.',"),
    ("tools/letter_skeleton.py",
     "            ['p3#2', 'Thank you for your time, and I wish you steady progress in the days ahead.',",
     "            ['p3#2', 'Thank you for your time, and I wish you every success in the days ahead.',"),

    # c. notice 05：event 已 3 次
    ("tools/p2_effect.py",
     "        ('Finally, all {{audience}} should abide by {{requirement}}. This keeps the event running smoothly.',",
     "        ('Finally, all {{audience}} should abide by {{requirement}}. This keeps things running smoothly.',"),
    ("tools/patch_bank_p2_effect.py",
     " 'p2_notice_s4#0': ('Finally, all {{audience}} should abide by {{requirement}}. This keeps the event running smoothly.',",
     " 'p2_notice_s4#0': ('Finally, all {{audience}} should abide by {{requirement}}. This keeps things running smoothly.',"),

    # d. notice 06：把"安排比赛"换成实的排期
    ("tools/letter_skeleton.py",
     "            ['p3#1', 'Participants are kindly requested to {{expect}} soon, so that {{topic}} can be properly arranged.',",
     "            ['p3#1', 'Participants are kindly requested to {{expect}} soon, so that the schedule can be finalized.',"),

    # e. inquire 05：去 local，换题也不违和
    ("tools/p2_effect.py",
     "        ('Finally, your experience in this field is widely recognized. Your advice on local practice would help me fit in quickly.',\n"
     "         '\u6700\u540e\uff0c\u4f60\u5728\u6b64\u9886\u57df\u7684\u7ecf\u9a8c\u5e7f\u53d7\u8ba4\u53ef\u3002\u4f60\u5173\u4e8e\u5f53\u5730\u505a\u6cd5\u7684\u5efa\u8bae\u80fd\u5e2e\u6211\u5f88\u5feb\u878d\u5165\u3002'),",
     "        ('Finally, your experience in this field is widely recognized. Your advice would help me fit in quickly.',\n"
     "         '\u6700\u540e\uff0c\u4f60\u5728\u6b64\u9886\u57df\u7684\u7ecf\u9a8c\u5e7f\u53d7\u8ba4\u53ef\u3002\u4f60\u7684\u5efa\u8bae\u80fd\u5e2e\u6211\u5f88\u5feb\u878d\u5165\u3002'),"),

]


def main():
    texts = {}
    for path, _o, _n in EDITS:
        if path not in texts:
            with io.open(path, encoding='utf-8', newline='') as f:
                texts[path] = f.read()
    errs = []
    for path, old, new in EDITS:
        if old not in texts[path]:
            errs.append('%s 未匹配：%s' % (path, old.strip()[:80]))
    if errs:
        for e in errs:
            print('  MISS ' + e)
        raise SystemExit('预检未通过，未写盘')
    for path, old, new in EDITS:
        texts[path] = texts[path].replace(old, new, 1)
    for path, text in texts.items():
        with io.open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(text)
    print('OK 真源改动 %d 处' % len(EDITS))

    # f. JSON func_defaults 定点同步（patch_letter_skeleton 不写这里）
    jp = 'pwa/data/small_writing.json'
    with io.open(jp, encoding='utf-8', newline='') as f:
        data = json.load(f)
    fd = data['func_defaults']
    before = dict(fd.get('aspect1') or {})
    fd['aspect1'] = {'en': 'the history behind these crafts', 'cn': '这些手艺背后的历史'}
    text = json.dumps(data, ensure_ascii=False, indent=1).replace('\n', '\r\n')
    with io.open(jp, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    print('OK func_defaults.aspect1: %s -> %s' % (before.get('en'), fd['aspect1']['en']))


if __name__ == '__main__':
    main()
