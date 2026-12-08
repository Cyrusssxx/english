# -*- coding: utf-8 -*-
"""把用词替换表里的安全方案套到大作文模板 + 小作文模板/功能句。

只做语义等价、不破坏占位符/固定搭配/字数约束的替换。
假阳性（make up / not only...but also / can be attributed to / so that /
make sure / make a difference / of use / {{expect}} 占位符名等）一律不动。

真源：tools/rebuild_skeleton.py、tools/small_writing_extra.py
产物：pwa/data/writing_templates.json、pwa/data/small_writing.json
字节级定点替换，保持 CRLF + 1 空格缩进，不重跑会丢数据的构建脚本。

用法：
  python tools/apply_swaps_to_templates.py --dry   只统计命中，不写盘
  python tools/apply_swaps_to_templates.py         应用替换
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 大作文：真源与 JSON 共用（JSON 里因 TPL_SWAPS 注入会重复出现，命中数更大）
WT = [
    ("What the two charts above show is how {{topic1}} and {{topic2}} each changed",
     "What the two charts above reveal is how {{topic1}} and {{topic2}} each changed", "show→reveal"),
    ("Rules have not kept pace with how quickly {{topic}} has spread.",
     "Rules have not kept pace with how rapidly {{topic}} has spread.", "quickly→rapidly"),
    ("Suppliers have noticed the demand and moved quickly to meet it.",
     "Suppliers have noticed the demand and moved swiftly to meet it.", "quickly→swiftly"),
    ("Consumers often cannot tell good {{topic}} from bad until it is too late.",
     "Consumers frequently cannot tell good {{topic}} from bad until it is too late.", "often→frequently"),
    ("Developments in research, technology and business provide attractive opportunities.",
     "Developments in research, technology and business provide appealing opportunities.", "attractive→appealing"),
    ("Falling birth rates have gradually reduced the proportion of younger people in the population.",
     "Falling birth rates have progressively reduced the proportion of younger people in the population.", "gradually→progressively"),
    ("Media should report on {{topic}} honestly, without exaggerating its benefits or its risks.",
     "Media ought to report on {{topic}} honestly, without exaggerating its benefits or its risks.", "should→ought to"),
    ("Individuals should choose what fits their own situation rather than follow the crowd.",
     "Individuals ought to choose what fits their own situation rather than follow the crowd.", "should→ought to"),
    ("We should bear in mind that what is at stake goes far beyond the figures themselves.",
     "We ought to bear in mind that what is at stake goes far beyond the figures themselves.", "should→ought to"),
    ("We should bear in mind that {{topic}} is of great importance to long-term development.",
     "We ought to bear in mind that {{topic}} is of great importance to long-term development.", "should→ought to"),
    ("Documentaries and short videos can show how {{topic}} works in real life.",
     "Documentaries and short videos can demonstrate how {{topic}} works in real life.", "show→demonstrate"),
    ("On balance, the figures show {{topic}} yielding both benefits and drawbacks at the same time.",
     "On balance, the figures reveal {{topic}} yielding both benefits and drawbacks at the same time.", "show→reveal"),
    ("a real problem with {{topic}}", "a genuine problem with {{topic}}", "real→genuine"),
    ("Authorities should set clear limits and make sure they are actually enforced.",
     "Authorities should set clear limits and make sure they are genuinely enforced.", "actually→genuinely"),
    ("Schools and families should warn young people before the habit takes hold.",
     "Schools and families ought to warn young people before the habit takes hold.", "should→ought to"),
    ("Platforms should label or restrict content that encourages misuse.",
     "Platforms ought to label or restrict content that encourages misuse.", "should→ought to"),
    ("Media should report the real risks rather than treat them as scare stories.",
     "Media ought to report the genuine risks rather than treat them as scare stories.", "should→ought to / real→genuine"),
]

# 小作文真源（small_writing_extra.py）：注意 escaped 单引号
SW_SRC = [
    ("I am truly glad to hear from you / It is a real pleasure to hear from you.",
     "I am genuinely glad to hear from you / It is a real pleasure to hear from you.", "truly→genuinely"),
    ("can help you understand {{detail}} better.", "can help you grasp {{detail}} better.", "understand→grasp"),
    ("captured in your narrative, especially {{detail}}.", "captured in your narrative, particularly {{detail}}.", "especially→particularly"),
    ("rediscover profound beauty in ordinary moments.", "rediscover profound beauty in everyday moments.", "ordinary→everyday"),
    ("I would be truly grateful for your valuable insight regarding the following points.",
     "I would be genuinely grateful for your valuable insight regarding the following points.", "truly→genuinely"),
    ("several reasons for this change in {{topic}}.", "several reasons for this shift in {{topic}}.", "change→shift"),
    ("I am sure you will not only enjoy {{experience}} but also gain {{benefit}}.",
     "I am certain you will not only enjoy {{experience}} but also gain {{benefit}}.", "sure→certain"),
    ("a great deal of useful experience", "a great deal of worthwhile experience", "useful→worthwhile"),
    ("learn useful translation techniques more quickly and avoid common mistakes",
     "learn useful translation techniques more rapidly and avoid common mistakes", "quickly→rapidly"),
    ("I hope you will find these suggestions useful. I look forward to your reply.",
     "I hope you will find these suggestions beneficial. I look forward to your reply.", "useful→beneficial"),
    ("I hope you will find these suggestions useful. Looking forward to your reply.",
     "I hope you will find these suggestions beneficial. Looking forward to your reply.", "useful→beneficial"),
    ("I especially enjoy {{activity}}, as it gives us time to catch up and enjoy each other\\'s company.",
     "I particularly enjoy {{activity}}, as it gives us time to catch up and enjoy each other\\'s company.", "especially→particularly"),
]

# 小作文 JSON（小作文 JSON 里是未转义单引号，另有两句只在 JSON 里、真源无）
SW_JSON = SW_SRC[:-1] + [
    ("I especially enjoy {{activity}}, as it gives us time to catch up and enjoy each other's company.",
     "I particularly enjoy {{activity}}, as it gives us time to catch up and enjoy each other's company.", "especially→particularly"),
    ("so that you can gradually improve {{detail}}.",
     "so that you can progressively enhance {{detail}}.", "gradually→progressively / improve→enhance"),
    ("your success in {{achievement}} is truly impressive and inspiring.",
     "your success in {{achievement}} is genuinely impressive and inspiring.", "truly→genuinely"),
]

TARGETS = [
    ("tools/rebuild_skeleton.py", WT),
    ("pwa/data/writing_templates.json", WT),
    ("tools/small_writing_extra.py", SW_SRC),
    ("pwa/data/small_writing.json", SW_JSON),
]


def main():
    dry = "--dry" in sys.argv
    total = 0
    for rel, pairs in TARGETS:
        path = ROOT / rel
        raw = path.read_bytes()
        text = raw.decode("utf-8")
        print("=== %s ===" % rel)
        changed = 0
        for old, new, why in pairs:
            n = text.count(old)
            if not n:
                print("  MISS  %-32s | %s" % (why, old[:58]))
                continue
            print("  HIT%-2d %-32s | %s" % (n, why, old[:58]))
            changed += n
            if not dry:
                text = text.replace(old, new)
        total += changed
        print("  小计 %d 处" % changed)
        if not dry and changed:
            data = text.encode("utf-8")
            assert raw.count(b"\r\n") == data.count(b"\r\n"), (rel, "换行被破坏")
            path.write_bytes(data)
    print("总计 %d 处替换%s" % (total, "（dry-run，未写盘）" if dry else "（已写盘）"))


if __name__ == "__main__":
    main()
