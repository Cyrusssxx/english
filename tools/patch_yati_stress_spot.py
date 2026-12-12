# -*- coding: utf-8 -*-
"""定点改 pwa/data/yati.json 的 NO37 运动句（不重跑 build_yati_template.py）。

build_yati_template.py 会从 yati_orig_en.json 重新生成，把后手改的图表骨架标记
（To be specific / the percentages of 等 18 处）全部回退，所以 yati.json 只能定点替换。
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

P = 'pwa/data/yati.json'
REPS = [
    ("It needs little equipment and can fit into a busy schedule.",
     "It is easy to start and can fit into a busy schedule."),
    ("\u5b83\u51e0\u4e4e\u4e0d\u9700\u8981\u5668\u6750\uff0c\u4e5f\u80fd\u5b89\u6392\u8fdb\u7e41\u5fd9\u7684\u65e5\u7a0b\u3002",
     "\u5b83\u5f88\u5bb9\u6613\u4e0a\u624b\uff0c\u4e5f\u80fd\u5b89\u6392\u8fdb\u7e41\u5fd9\u7684\u65e5\u7a0b\u3002"),
    ("It asks for almost no equipment and can squeeze into a crowded day.",
     "It asks for no special training and can squeeze into a crowded day."),
    ("\u5b83\u51e0\u4e4e\u4e0d\u9700\u8981\u5668\u6750\uff0c\u4e5f\u80fd\u6324\u8fdb\u5fd9\u788c\u7684\u4e00\u5929\u3002",
     "\u5b83\u4e0d\u9700\u8981\u4e13\u95e8\u8bad\u7ec3\uff0c\u4e5f\u80fd\u6324\u8fdb\u5fd9\u788c\u7684\u4e00\u5929\u3002"),
    ("\u5199\u300c\u4e0d\u6311\u5668\u6750\u3001\u89c1\u7f1d\u63d2\u9488\u300d",
     "\u5199\u300c\u95e8\u69db\u4f4e\u3001\u89c1\u7f1d\u63d2\u9488\u300d"),
]

with io.open(P, encoding='utf-8', newline='') as f:
    s = f.read()
for old, new in REPS:
    assert s.count(old) >= 1, 'MISS: ' + old[:50]
for old, new in REPS:
    s = s.replace(old, new)
with io.open(P, 'w', encoding='utf-8', newline='') as f:
    f.write(s)
print('yati.json 定点替换完成')
