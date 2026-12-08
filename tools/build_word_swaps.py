# -*- coding: utf-8 -*-
"""速记页顶部「用词替换表」真源：生成 pwa/data/word_swaps.json。

挑词依据：写作模板/范文中高频且用词偏浅的 8 个简单词，每组 3 个替换方案，
每个方案带同语境英文例句与中性中文直译。改表只改这里的 GROUPS，不手改 JSON。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "pwa" / "data" / "word_swaps.json"

GROUPS = [
    {
        "id": "should", "word": "should", "cn": "应该", "freq": 231,
        "plans": [
            {"no": "方案一", "en": "are supposed to", "note": "按理说应该 / 有责任",
             "eg": "Communities are supposed to provide accessible sports amenities.",
             "egCn": "社区按理说应该提供便利的体育设施。"},
            {"no": "方案二", "en": "are advised to", "note": "被建议去做，语气温和",
             "eg": "Communities are advised to offer free access to public sports venues.",
             "egCn": "建议社区免费开放公共体育场馆。"},
            {"no": "方案三", "en": "it is advisable for sb to do sth", "note": "最正式、最客观",
             "eg": "It is advisable for communities to open public sports venues free of charge.",
             "egCn": "建议社区免费开放公共体育场馆。"},
        ],
    },
    {
        "id": "can", "word": "can", "cn": "能够 / 可以", "freq": 333,
        "plans": [
            {"no": "方案一", "en": "be able to", "note": "有能力做，中性",
             "eg": "Students are able to balance study and practice more effectively.",
             "egCn": "学生能更有效地平衡学习与实践。"},
            {"no": "方案二", "en": "have access to", "note": "有机会 / 渠道接触",
             "eg": "More students have access to online learning resources.",
             "egCn": "更多学生有机会接触线上学习资源。"},
            {"no": "方案三", "en": "it is possible for sb to do sth", "note": "最客观正式",
             "eg": "It is possible for young people to learn traditional culture online.",
             "egCn": "年轻人有可能在线上学习传统文化。"},
        ],
    },
    {
        "id": "will", "word": "will", "cn": "将会", "freq": 96,
        "plans": [
            {"no": "方案一", "en": "be likely to", "note": "很可能，留余地",
             "eg": "Graduates are likely to face fierce competition.",
             "egCn": "毕业生很可能面临激烈竞争。"},
            {"no": "方案二", "en": "be bound to", "note": "一定会，语气强",
             "eg": "Those who keep practicing are bound to make progress.",
             "egCn": "坚持练习的人一定会进步。"},
            {"no": "方案三", "en": "stand to gain / lose", "note": "有望获益 / 受损",
             "eg": "Communities stand to benefit from these measures.",
             "egCn": "社区有望从这些举措中获益。"},
        ],
    },
    {
        "id": "let", "word": "let", "cn": "让", "freq": 11,
        "plans": [
            {"no": "方案一", "en": "have sb do", "note": "安排某人做，中性",
             "eg": "Teachers can have students discuss the topic in groups.",
             "egCn": "老师可以让学生分组讨论这个话题。"},
            {"no": "方案二", "en": "enable sb to do", "note": "使能够，正式",
             "eg": "Online platforms enable students to learn at their own pace.",
             "egCn": "在线平台使学生能按自己的节奏学习。"},
            {"no": "方案三", "en": "give rise to", "note": "导致某事，后接名词",
             "eg": "Long hours of screen time may give rise to sleeping problems.",
             "egCn": "长时间看屏幕可能引发睡眠问题。"},
        ],
    },
    {
        "id": "make", "word": "make", "cn": "使 / 让", "freq": 140,
        "plans": [
            {"no": "方案一", "en": "enable", "note": "赋能，使能够",
             "eg": "These measures enable more people to take regular exercise.",
             "egCn": "这些措施让更多人能够规律锻炼。"},
            {"no": "方案二", "en": "drive", "note": "推动，促成",
             "eg": "Public investment drives the growth of community sports.",
             "egCn": "公共投资推动社区体育的发展。"},
            {"no": "方案三", "en": "render", "note": "使变得，很正式",
             "eg": "Convenient transport renders travel much easier.",
             "egCn": "便利的交通让出行容易得多。"},
        ],
    },
    {
        "id": "use", "word": "use", "cn": "使用", "freq": 71,
        "plans": [
            {"no": "方案一", "en": "make use of", "note": "利用，中性偏正式",
             "eg": "Students should make use of digital resources wisely.",
             "egCn": "学生应明智地利用数字资源。"},
            {"no": "方案二", "en": "adopt", "note": "采纳 / 采用方法",
             "eg": "Many families adopt a balanced approach to reading.",
             "egCn": "许多家庭采用平衡的阅读方式。"},
            {"no": "方案三", "en": "utilize", "note": "利用，最正式",
             "eg": "Schools can utilize AI tools to support teaching.",
             "egCn": "学校可以利用人工智能工具辅助教学。"},
        ],
    },
    {
        "id": "help", "word": "help", "cn": "帮助", "freq": 116,
        "plans": [
            {"no": "方案一", "en": "assist", "note": "协助，正式",
             "eg": "Volunteers assist elderly residents with daily reading.",
             "egCn": "志愿者协助老年居民日常阅读。"},
            {"no": "方案二", "en": "facilitate", "note": "促进，使便利",
             "eg": "Libraries facilitate access to printed books.",
             "egCn": "图书馆便利了纸质书的获取。"},
            {"no": "方案三", "en": "contribute to", "note": "有助于，后接名词",
             "eg": "Regular exercise contributes to better physical health.",
             "egCn": "规律运动有助于改善身体健康。"},
        ],
    },
    {
        "id": "important", "word": "important", "cn": "重要的", "freq": 92,
        "plans": [
            {"no": "方案一", "en": "essential", "note": "必不可少",
             "eg": "Reading is essential to personal growth.",
             "egCn": "阅读对个人成长必不可少。"},
            {"no": "方案二", "en": "vital", "note": "至关重要",
             "eg": "Community sports play a vital role in public health.",
             "egCn": "社区体育在公共卫生中起至关重要的作用。"},
            {"no": "方案三", "en": "of great significance", "note": "意义重大，最正式",
             "eg": "Traditional culture is of great significance to young people.",
             "egCn": "传统文化对年轻人意义重大。"},
        ],
    },
]


def main():
    assert len(GROUPS) == 8, "替换表应为 8 组"
    seen = set()
    for g in GROUPS:
        assert g["id"] not in seen, "重复组 id: " + g["id"]
        seen.add(g["id"])
        assert len(g["plans"]) == 3, "%s 方案数不是 3" % g["id"]
        for p in g["plans"]:
            assert all(p.get(k) for k in ("no", "en", "note", "eg", "egCn")), "字段不全: %r" % p
    data = {
        "meta": {
            "title": "用词替换表",
            "desc": "写作模板和范文里出现频率最高、也最容易显得用词浅的简单词，按语域从低到高各给 3 个替换方案。",
            "groups": len(GROUPS),
            "plans": sum(len(g["plans"]) for g in GROUPS),
        },
        "groups": GROUPS,
    }
    text = json.dumps(data, ensure_ascii=False, indent=1).replace("\n", "\r\n") + "\r\n"
    OUT.write_text(text, encoding="utf-8", newline="")
    print("written %s: %d groups / %d plans" % (
        OUT.relative_to(ROOT), data["meta"]["groups"], data["meta"]["plans"]))


if __name__ == "__main__":
    main()
