# -*- coding: utf-8 -*-
"""整信去硬伤/去重复/去空泛（2026-12-11 晚，一次性质检补丁，幂等）。

用户诉求（审计建议 1-9 全采纳）：
  1 advice 结尾不该带截止日期与"等待回复"（建议信不是申请）
  2 apology "the problem with X was due to" 搭配不成立
  3 notice 第一段把"通知如下"说了两遍
  4 notice 尾段让收件人"把本通知转告所有人"、让全体学生交报名表 —— 逻辑不成立
  5 inquire 超词（软限，顺手压）
  6 notice 一封里 speech/contest/annual 各 5-6 次，效果句 "align with the theme" 空
  7 invite performance 三连，同一句出现两次
  8 intro "showcase of ... close look at the exhibits" 同义反复，"covers the origin of the exhibits" 又重复 exhibits
  9 complaint "the laptop I purchased" 两遍

用法：python tools/apply_letter_polish_20261211.py
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

# (文件, 旧串, 新串) —— 全部先断言存在，再统一写盘
EDITS = [
    # ---------------- 1/2. 二段与尾段：p2_effect.py ----------------
    ("tools/p2_effect.py",
     "        ('One point worth noting is that {{topic}} will open with a short performance. You will have a chance to {{gain}}.',\n"
     "         '\u503c\u5f97\u6ce8\u610f\u7684\u4e00\u70b9\u662f\uff0c{{topic}}\u5c06\u4ee5\u4e00\u573a\u7b80\u77ed\u8868\u6f14\u5f00\u573a\u3002\u4f60\u5c06\u6709\u673a\u4f1a{{gain}}\u3002'),",
     "        ('One point worth noting is that {{topic}} will open with a short play staged by students. You will have a chance to {{gain}}.',\n"
     "         '\u503c\u5f97\u6ce8\u610f\u7684\u4e00\u70b9\u662f\uff0c{{topic}}\u5c06\u4ee5\u5b66\u751f\u6f14\u51fa\u7684\u4e00\u51fa\u77ed\u5267\u5f00\u573a\u3002\u4f60\u5c06\u6709\u673a\u4f1a{{gain}}\u3002'),"),

    ("tools/p2_effect.py",
     "        ('One point worth noting is that the problem with {{topic}} was due to an oversight on my part. I take full responsibility for it.',\n"
     "         '\u503c\u5f97\u6ce8\u610f\u7684\u4e00\u70b9\u662f\uff0c{{topic}}\u7684\u95ee\u9898\u6e90\u4e8e\u6211\u7684\u758f\u5ffd\u3002\u6211\u5bf9\u6b64\u627f\u62c5\u5168\u90e8\u8d23\u4efb\u3002'),",
     "        ('One point worth noting is that {{topic}} was due to an oversight on my part. I take full responsibility for it.',\n"
     "         '\u503c\u5f97\u6ce8\u610f\u7684\u4e00\u70b9\u662f\uff0c{{topic}}\u6e90\u4e8e\u6211\u7684\u758f\u5ffd\u3002\u6211\u5bf9\u6b64\u627f\u62c5\u5168\u90e8\u8d23\u4efb\u3002'),"),

    ("tools/p2_effect.py",
     "        ('One point worth noting is that the {{product}} I purchased has failed to function properly. It has caused me real inconvenience.',\n"
     "         '\u503c\u5f97\u6ce8\u610f\u7684\u4e00\u70b9\u662f\uff0c\u6211\u8d2d\u4e70\u7684{{product}}\u65e0\u6cd5\u6b63\u5e38\u8fd0\u8f6c\u3002\u5b83\u7ed9\u6211\u5e26\u6765\u4e86\u5b9e\u5b9e\u5728\u5728\u7684\u4e0d\u4fbf\u3002'),",
     "        ('One point worth noting is that it has failed to function properly. This has caused me real inconvenience.',\n"
     "         '\u503c\u5f97\u6ce8\u610f\u7684\u4e00\u70b9\u662f\uff0c\u5b83\u65e0\u6cd5\u6b63\u5e38\u8fd0\u8f6c\u3002\u8fd9\u7ed9\u6211\u5e26\u6765\u4e86\u5b9e\u5b9e\u5728\u5728\u7684\u4e0d\u4fbf\u3002'),"),

    ("tools/p2_effect.py",
     "        ('One point worth noting is that {{topic}} is a showcase of {{feature}}. It offers a close look at the exhibits.',\n"
     "         '\u503c\u5f97\u6ce8\u610f\u7684\u4e00\u70b9\u662f\uff0c{{topic}}\u662f\u5c55\u793a{{feature}}\u7684\u7a97\u53e3\u3002\u5b83\u80fd\u8ba9\u4eba\u8fd1\u8ddd\u79bb\u89c2\u8d4f\u5c55\u54c1\u3002'),",
     "        ('One point worth noting is that {{topic}} is a showcase of {{feature}}. Visitors can see these crafts up close.',\n"
     "         '\u503c\u5f97\u6ce8\u610f\u7684\u4e00\u70b9\u662f\uff0c{{topic}}\u662f\u5c55\u793a{{feature}}\u7684\u7a97\u53e3\u3002\u53c2\u89c2\u8005\u80fd\u8fd1\u8ddd\u79bb\u770b\u5230\u8fd9\u4e9b\u624b\u827a\u3002'),"),

    ("tools/p2_effect.py",
     "        ('Equally importantly, it covers {{aspect1}}, which enables {{audience}} to {{gain1}} efficiently. This makes the visit truly worthwhile.',\n"
     "         '\u540c\u6837\u91cd\u8981\u7684\u662f\uff0c\u5b83\u6db5\u76d6{{aspect1}}\uff0c\u80fd\u8ba9{{audience}}\u9ad8\u6548\u5b9e\u73b0{{gain1}}\u3002\u8fd9\u8ba9\u53c2\u89c2\u53d8\u5f97\u5f88\u503c\u5f97\u3002'),",
     "        ('Equally importantly, it traces {{aspect1}} in detail, which enables {{audience}} to {{gain1}} efficiently. This makes the visit truly worthwhile.',\n"
     "         '\u540c\u6837\u91cd\u8981\u7684\u662f\uff0c\u5b83\u8be6\u7ec6\u8ffd\u6eaf{{aspect1}}\uff0c\u80fd\u8ba9{{audience}}\u9ad8\u6548\u5b9e\u73b0{{gain1}}\u3002\u8fd9\u8ba9\u53c2\u89c2\u53d8\u5f97\u5f88\u503c\u5f97\u3002'),"),

    ("tools/p2_effect.py",
     "        ('Equally importantly, the agenda covers {{content1}}, {{content2}} and {{content3}}. These align closely with the theme.',\n"
     "         '\u540c\u6837\u91cd\u8981\u7684\u662f\uff0c\u8bae\u7a0b\u6db5\u76d6{{content1}}\u3001{{content2}}\u548c{{content3}}\u3002\u8fd9\u4e9b\u90fd\u7d27\u6263\u4e3b\u9898\u3002'),",
     "        ('Equally importantly, the agenda covers {{content1}}, {{content2}} and {{content3}}. The whole event runs for about two hours.',\n"
     "         '\u540c\u6837\u91cd\u8981\u7684\u662f\uff0c\u8bae\u7a0b\u6db5\u76d6{{content1}}\u3001{{content2}}\u548c{{content3}}\u3002\u6574\u573a\u6d3b\u52a8\u5927\u7ea6\u6301\u7eed\u4e24\u4e2a\u5c0f\u65f6\u3002'),"),

    ("tools/p2_effect.py",
     "        ('Finally, all {{audience}} should abide by {{requirement}}. This ensures that {{topic}} proceeds in an orderly way.',\n"
     "         '\u6700\u540e\uff0c\u5168\u4f53{{audience}}\u987b\u9075\u5b88{{requirement}}\u3002\u8fd9\u80fd\u786e\u4fdd{{topic}}\u6709\u5e8f\u8fdb\u884c\u3002'),",
     "        ('Finally, all {{audience}} should abide by {{requirement}}. This keeps the event running smoothly.',\n"
     "         '\u6700\u540e\uff0c\u5168\u4f53{{audience}}\u987b\u9075\u5b88{{requirement}}\u3002\u8fd9\u80fd\u786e\u4fdd\u6d3b\u52a8\u987a\u5229\u8fdb\u884c\u3002'),"),

    ("tools/p2_effect.py",
     "        ('One point worth noting is that I am eager to know how to adapt to {{topic}}. Concrete examples from your experience would make things much clearer.',\n"
     "         '\u503c\u5f97\u6ce8\u610f\u7684\u4e00\u70b9\u662f\uff0c\u6211\u5f88\u60f3\u77e5\u9053\u5982\u4f55\u9002\u5e94{{topic}}\u3002\u4f60\u7ecf\u5386\u4e2d\u7684\u5177\u4f53\u4f8b\u5b50\u4f1a\u8ba9\u4e8b\u60c5\u6e05\u695a\u5f88\u591a\u3002'),",
     "        ('One point worth noting is that I am eager to know how to adapt to {{topic}}. Concrete examples would make things much clearer.',\n"
     "         '\u503c\u5f97\u6ce8\u610f\u7684\u4e00\u70b9\u662f\uff0c\u6211\u5f88\u60f3\u77e5\u9053\u5982\u4f55\u9002\u5e94{{topic}}\u3002\u5177\u4f53\u4f8b\u5b50\u4f1a\u8ba9\u4e8b\u60c5\u6e05\u695a\u5f88\u591a\u3002'),"),

    # ---------------- 1. advice 尾段：p3#0 / p3#2 ----------------
    ("tools/letter_skeleton.py",
     "            ['p3#0', 'I would appreciate it very much if you could take these points into consideration by {{deadline}}.', '\u5982\u679c\u4f60\u80fd\u5728{{deadline}}\u4e4b\u524d\u8003\u8651\u8fd9\u4e9b\u5efa\u8bae\uff0c\u6211\u5c06\u4e0d\u80dc\u611f\u6fc0\u3002'],\n"
     "            ['p3#2', 'Thank you for your time and attention, and I look forward to your positive response.', '\u611f\u8c22\u4f60\u7684\u5173\u6ce8\u4e0e\u65f6\u95f4\uff0c\u671f\u5f85\u4f60\u7684\u56de\u590d\u3002'],",
     "            ['p3#0', 'I hope you will find these suggestions helpful when you put them into practice.', '\u5e0c\u671b\u4f60\u5728\u628a\u8fd9\u4e9b\u5efa\u8bae\u4ed8\u8bf8\u5b9e\u8df5\u65f6\u89c9\u5f97\u6709\u7528\u3002'],\n"
     "            ['p3#2', 'Thank you for your time, and I wish you steady progress in the days ahead.', '\u611f\u8c22\u4f60\u7684\u65f6\u95f4\uff0c\u613f\u4f60\u4eca\u540e\u7a33\u6b65\u8fdb\u6b65\u3002'],"),

    # ---------------- 3. notice 第一段两句 ----------------
    ("tools/letter_skeleton.py",
     "            ['p1s1#2', 'Please be informed of the following arrangements concerning {{topic}}.', '\u73b0\u5c06\u4e0e{{topic}}\u6709\u5173\u7684\u5177\u4f53\u5b89\u6392\u901a\u77e5\u5982\u4e0b\u3002'],\n"
     "            ['p1s2#2', 'In order to further promote {{topic}}, our school has decided to issue the following notice.', '\u4e3a\u8fdb\u4e00\u6b65\u63a8\u52a8{{topic}}\uff0c\u5b66\u6821\u51b3\u5b9a\u53d1\u5e03\u4ee5\u4e0b\u901a\u77e5\u3002'],",
     "            ['p1s1#2', 'Please be informed of the arrangements for {{topic}}.', '\u73b0\u5c06{{topic}}\u7684\u5b89\u6392\u901a\u77e5\u5982\u4e0b\u3002'],\n"
     "            ['p1s2#2', 'The event is meant to give students a chance to grow, and everyone is encouraged to join in.', '\u672c\u6b21\u6d3b\u52a8\u65e8\u5728\u7ed9\u540c\u5b66\u4eec\u4e00\u4e2a\u6210\u957f\u7684\u673a\u4f1a\uff0c\u6b22\u8fce\u8e0a\u8dc3\u53c2\u4e0e\u3002'],"),

    # ---------------- 4. notice 尾段两句 ----------------
    ("tools/letter_skeleton.py",
     "            ['p3#1', 'You are kindly requested to {{expect}} so that {{topic}} can be properly arranged.', '\u8bf7\u4f60{{expect}}\uff0c\u4ee5\u4fbf{{topic}}\u80fd\u591f\u5f97\u5230\u59a5\u5584\u5b89\u6392\u3002'],\n"
     "            ['p3#5', 'Please review this notice with care and convey the relevant particulars to all individuals concerned.', '\u8bf7\u4ed4\u7ec6\u67e5\u9605\u672c\u901a\u77e5\uff0c\u5e76\u5c06\u6709\u5173\u8be6\u60c5\u8f6c\u544a\u7ed9\u6240\u6709\u76f8\u5173\u4eba\u5458\u3002'],",
     "            ['p3#1', 'Participants are kindly requested to {{expect}} soon, so that {{topic}} can be properly arranged.', '\u6709\u610f\u53c2\u4e0e\u8005\u8bf7\u5c3d\u5feb{{expect}}\uff0c\u4ee5\u4fbf{{topic}}\u5f97\u5230\u59a5\u5584\u5b89\u6392\u3002'],\n"
     "            ['p3#5', 'Please plan your schedule accordingly and arrive on time.', '\u8bf7\u636e\u6b64\u5b89\u6392\u597d\u65f6\u95f4\uff0c\u51c6\u65f6\u5230\u573a\u3002'],"),

    # ---------------- 逐信默认词：invite task/gain、notice expect ----------------
    ("tools/letter_skeleton.py",
     "        'gain':    {'en': 'enjoy a lively stage performance', 'cn': '\u6b23\u8d4f\u751f\u52a8\u7684\u821e\u53f0\u8868\u6f14'},\n"
     "        'task':    {'en': 'watch other performances', 'cn': '\u89c2\u6469\u5176\u4ed6\u5267\u76ee'},",
     "        'gain':    {'en': 'enjoy a lively show', 'cn': '\u6b23\u8d4f\u751f\u52a8\u7684\u6f14\u51fa'},\n"
     "        'task':    {'en': 'compare different styles of acting', 'cn': '\u6bd4\u8f83\u4e0d\u540c\u7684\u8868\u6f14\u98ce\u683c'},"),

    ("tools/letter_skeleton.py",
     "        'expect': {'en': 'submit your registration form', 'cn': '\u63d0\u4ea4\u62a5\u540d\u8868'},",
     "        'expect': {'en': 'submit their registration forms', 'cn': '\u63d0\u4ea4\u62a5\u540d\u8868'},"),

    # ---------------- aspect1 默认词 ----------------
    ("tools/small_writing_extra.py",
     "    'aspect1': {'en': 'the origin of the exhibits', 'cn': '\u5c55\u54c1\u7684\u6765\u5386'},",
     "    'aspect1': {'en': 'the history behind these crafts', 'cn': '\u8fd9\u4e9b\u624b\u827a\u80cc\u540e\u7684\u5386\u53f2'},"),

    # ---------------- 句库副本同步（EXTRA 覆盖默认句，必须一起改） ----------------
    ("tools/patch_bank_p2_effect.py",
     " 'p2_apology_s2#0': ('One point worth noting is that the problem with {{topic}} was due to an oversight on my part. I take full responsibility for it.',\n"
     "                     '\u503c\u5f97\u6ce8\u610f\u7684\u4e00\u70b9\u662f\uff0c{{topic}}\u7684\u95ee\u9898\u6e90\u4e8e\u6211\u7684\u758f\u5ffd\u3002\u6211\u5bf9\u6b64\u627f\u62c5\u5168\u90e8\u8d23\u4efb\u3002'),",
     " 'p2_apology_s2#0': ('One point worth noting is that {{topic}} was due to an oversight on my part. I take full responsibility for it.',\n"
     "                     '\u503c\u5f97\u6ce8\u610f\u7684\u4e00\u70b9\u662f\uff0c{{topic}}\u6e90\u4e8e\u6211\u7684\u758f\u5ffd\u3002\u6211\u5bf9\u6b64\u627f\u62c5\u5168\u90e8\u8d23\u4efb\u3002'),"),

    ("tools/patch_bank_p2_effect.py",
     " 'p2_complaint_s2#0': ('One point worth noting is that the {{product}} I purchased has failed to function properly. It has caused me real inconvenience.',\n"
     "                       '\u503c\u5f97\u6ce8\u610f\u7684\u4e00\u70b9\u662f\uff0c\u6211\u8d2d\u4e70\u7684{{product}}\u65e0\u6cd5\u6b63\u5e38\u8fd0\u8f6c\u3002\u5b83\u7ed9\u6211\u5e26\u6765\u4e86\u5b9e\u5b9e\u5728\u5728\u7684\u4e0d\u4fbf\u3002'),",
     " 'p2_complaint_s2#0': ('One point worth noting is that it has failed to function properly. This has caused me real inconvenience.',\n"
     "                       '\u503c\u5f97\u6ce8\u610f\u7684\u4e00\u70b9\u662f\uff0c\u5b83\u65e0\u6cd5\u6b63\u5e38\u8fd0\u8f6c\u3002\u8fd9\u7ed9\u6211\u5e26\u6765\u4e86\u5b9e\u5b9e\u5728\u5728\u7684\u4e0d\u4fbf\u3002'),"),

    ("tools/patch_bank_p2_effect.py",
     " 'p2_notice_s3#0': ('Beyond that, the agenda centers on {{content1}}, {{content2}} and {{content3}}. These all align closely with the theme.',\n"
     "                    '\u9664\u6b64\u4e4b\u5916\uff0c\u8bae\u7a0b\u56f4\u7ed5{{content1}}\u3001{{content2}}\u548c{{content3}}\u5c55\u5f00\u3002\u8fd9\u4e9b\u90fd\u7d27\u6263\u4e3b\u9898\u3002'),",
     " 'p2_notice_s3#0': ('Beyond that, the agenda centers on {{content1}}, {{content2}} and {{content3}}. The whole event runs for about two hours.',\n"
     "                    '\u9664\u6b64\u4e4b\u5916\uff0c\u8bae\u7a0b\u56f4\u7ed5{{content1}}\u3001{{content2}}\u548c{{content3}}\u5c55\u5f00\u3002\u6574\u573a\u6d3b\u52a8\u5927\u7ea6\u6301\u7eed\u4e24\u4e2a\u5c0f\u65f6\u3002'),"),

    ("tools/patch_bank_p2_effect.py",
     " 'p2_notice_s4#0': ('Finally, all {{audience}} should abide by {{requirement}}. This ensures that {{topic}} proceeds in an orderly way.',\n"
     "                    '\u6700\u540e\uff0c\u5168\u4f53{{audience}}\u987b\u9075\u5b88{{requirement}}\u3002\u8fd9\u80fd\u786e\u4fdd{{topic}}\u6709\u5e8f\u8fdb\u884c\u3002'),",
     " 'p2_notice_s4#0': ('Finally, all {{audience}} should abide by {{requirement}}. This keeps the event running smoothly.',\n"
     "                    '\u6700\u540e\uff0c\u5168\u4f53{{audience}}\u9700\u9075\u5b88{{requirement}}\u3002\u8fd9\u80fd\u786e\u4fdd\u6d3b\u52a8\u987a\u5229\u8fdb\u884c\u3002'),"),
]


def main():
    # 读全部
    texts = {}
    for path, _old, _new in EDITS:
        if path not in texts:
            with io.open(path, encoding='utf-8', newline='') as f:
                texts[path] = f.read()
    # 前置全断言
    errs = []
    for path, old, new in EDITS:
        if old not in texts[path]:
            errs.append('%s 未匹配：%s' % (path, old.strip().splitlines()[0][:90]))
    if errs:
        for e in errs:
            print('  MISS ' + e)
        raise SystemExit('预检未通过，未写盘（可能已应用过）')
    # 应用
    for path, old, new in EDITS:
        texts[path] = texts[path].replace(old, new, 1)
    for path, text in texts.items():
        with io.open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(text)
    print('OK 已应用 %d 处改动，涉及 %d 个文件' % (len(EDITS), len(texts)))


if __name__ == '__main__':
    main()
