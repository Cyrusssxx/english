# -*- coding: utf-8 -*-
"""押题 NO37「年轻人缓解压力」：把"几乎不需要器材"换成"容易上手"（2026-12-12）。

用户：运动整体不能说不需要器材（球类、游泳都要），换掉这个说法。
原句 It needs little equipment and can fit into a busy schedule.
新句 It is easy to start and can fit into a busy schedule.（保留 fit into a busy schedule 词条不动）

改真源：yati_orig_en.json / yati_orig_cn.py / yati_swaps.py
改素材：expressions.json / expressions_mine.json / expressions_index.json
yati.json 由 build_yati_template.py 重建，不手改。

用法：python tools/patch_stress_equipment.py
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

OLD_EN = "It needs little equipment and can fit into a busy schedule."
NEW_EN = "It is easy to start and can fit into a busy schedule."
OLD_CN = "\u5b83\u51e0\u4e4e\u4e0d\u9700\u8981\u5668\u6750\uff0c\u4e5f\u80fd\u5b89\u6392\u8fdb\u7e41\u5fd9\u7684\u65e5\u7a0b\u3002"
NEW_CN = "\u5b83\u5f88\u5bb9\u6613\u4e0a\u624b\uff0c\u4e5f\u80fd\u5b89\u6392\u8fdb\u7e41\u5fd9\u7684\u65e5\u7a0b\u3002"

# (文件, 旧, 新, 是否全替换)
EDITS = [
    ("tools/yati_orig_en.json", OLD_EN, NEW_EN, True),
    ("tools/yati_orig_cn.py", OLD_CN, NEW_CN, False),

    ("tools/yati_swaps.py",
     "'match': \"It needs little equipment and can fit into a busy schedule\"",
     "'match': \"It is easy to start and can fit into a busy schedule\"", False),
    ("tools/yati_swaps.py",
     "\u5199\u300c\u4e0d\u6311\u5668\u6750\u3001\u89c1\u7f1d\u63d2\u9488\u300d\uff0c\u522b\u53e6\u5199\u573a\u5730",
     "\u5199\u300c\u95e8\u69db\u4f4e\u3001\u89c1\u7f1d\u63d2\u9488\u300d\uff0c\u522b\u53e6\u5199\u573a\u5730", False),
    ("tools/yati_swaps.py",
     "It asks for almost no equipment and can squeeze into a crowded day.",
     "It asks for no special training and can squeeze into a crowded day.", False),
    ("tools/yati_swaps.py",
     "\u5b83\u51e0\u4e4e\u4e0d\u9700\u8981\u5668\u6750\uff0c\u4e5f\u80fd\u6324\u8fdb\u5fd9\u788c\u7684\u4e00\u5929\u3002",
     "\u5b83\u4e0d\u9700\u8981\u4e13\u95e8\u8bad\u7ec3\uff0c\u4e5f\u80fd\u6324\u8fdb\u5fd9\u788c\u7684\u4e00\u5929\u3002", False),

    ("pwa/data/expressions.json", OLD_EN, NEW_EN, True),
    ("pwa/data/expressions.json", OLD_CN, NEW_CN, True),
    ("tools/expressions_mine.json", OLD_EN, NEW_EN, True),
    ("tools/expressions_mine.json", OLD_CN, NEW_CN, True),
    ("tools/expressions_index.json", OLD_EN, NEW_EN, True),
    ("tools/expressions_index.json", OLD_EN.lower(), NEW_EN.lower(), True),
    ("tools/expressions_index.json", OLD_CN, NEW_CN, True),
]


def main():
    texts = {}
    for path, _o, _n, _a in EDITS:
        if path not in texts:
            with io.open(path, encoding='utf-8', newline='') as f:
                texts[path] = f.read()
    errs = []
    for path, old, new, _a in EDITS:
        if old not in texts[path]:
            errs.append('%s 未匹配：%s' % (path, old[:60]))
    if errs:
        for e in errs:
            print('  MISS ' + e)
        raise SystemExit('预检未通过，未写盘（可能已应用过）')
    cnt = 0
    for path, old, new, all_ in EDITS:
        n = texts[path].count(old)
        texts[path] = texts[path].replace(old, new) if all_ else texts[path].replace(old, new, 1)
        cnt += n if all_ else 1
    for path, text in texts.items():
        with io.open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(text)
    print('OK 替换 %d 处，涉及 %d 个文件' % (cnt, len(texts)))


if __name__ == '__main__':
    main()
