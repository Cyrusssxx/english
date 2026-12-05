#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把用户自己的模板句 / 范文句归类进站点原有主题，产出 tools/expressions_mine.json。

真源：pwa/data/writing_templates.json（大作文句池）、small_writing.json（小作文 banks）、
yati.json（押题逐句范文）；writing_apply.json 只用来给带 {{占位符}} 的模板句找一句
真题里填好的实例作为 example。输出按目标主题 id 分组，由 tools/fetch_expressions.py
并入对应主题（不单开「我的句子」分类），role 字段保留来源标签，source 写来源 id
（big_tpl / small_tpl / yati），供词句练习页按来源筛选。

不手改生成文件；重跑本脚本即可刷新。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "pwa" / "data"
OUT = ROOT / "tools" / "expressions_mine.json"

BIG_LABEL = {
    "chart_static": "开头 · 静态图",
    "chart_dynamic": "开头 · 动态图",
    "para2_why": "第二段 · 原因",
    "para3_positive": "第三段 · 正向",
    "para3_negative": "第三段 · 负向",
    "para3_neutral": "第三段 · 中性",
}
BIG_ORDER = list(BIG_LABEL)
YATI_BAD = ("One point worth noting is that", "I am writing to", "I hope this")

# 自有句子不单开主题：按内容归入站点原有的 11 类。
# 大作文按 tag 映射；开头段（静态图/动态图）一律归 10 图表数据描述。
# 小作文模板整体归 9；押题范文按 NO 的题目主题映射。
TOPIC_BY_TAG = {
    "收入": "11", "便利": "11", "观念": "7", "数据回扣": "10", "科技普及": "5",
    "AI 教育": "5", "教育公平": "2", "环保意识": "4", "绿色出行": "4",
    "文化新媒介": "1", "逐利": "11", "规则滞后": "11", "技术降本": "5",
    "供给响应": "11", "需求叠加": "11", "递进": "11", "转折": "11", "条件": "11",
    "竞争": "8", "示范效应": "7", "政策支持": "11", "信息传播": "5",
    "健康意识": "3", "技能更新": "8", "使用成本": "11", "路径依赖": "11",
    "供给多样": "11", "时间灵活": "11", "运营效率": "8", "公平权利": "11",
    "溢出效应": "11", "时效紧迫": "11", "门槛降低": "2", "机会供给": "8",
    "互补优势": "1", "人口转型": "11", "亲情": "7", "名企声誉": "8",
    "促销": "11", "线下即时": "11", "硬件设施": "11", "公共投入": "11",
    "城市化": "11", "久坐": "3", "职场时间": "8", "学校": "2", "文化传承": "1",
    "人口结构": "11", "国产替代": "5", "职场流动": "8", "家庭结构": "7",
    "教育扩张": "2", "营销": "11", "信息不对称": "5", "从众焦虑": "7",
    "短期行为": "11", "就业门槛": "8", "生活节奏": "3",
    "政府": "11", "家庭": "7", "企业/平台": "5", "媒体": "1", "个人": "7",
    "立场·中性": "11", "收尾·回扣": "11", "收尾·联合": "11", "收尾·条件": "11",
    "立场·重要性": "11", "分工·协同": "11", "政府·长效": "11", "平台·设计": "5",
    "媒体·展示": "1", "个人·习惯": "3", "学校/家庭": "2", "企业·雇主": "8",
    "企业·管理": "8", "学校·课程": "2", "家庭·作息": "3", "个人·记录": "3",
}
TOPIC_BY_NO = {
    1: "5", 2: "7", 3: "3", 4: "4", 5: "5", 6: "8", 7: "4", 8: "11",
    9: "8", 10: "11", 11: "11", 12: "3", 13: "8", 14: "3", 15: "11",
    16: "1", 17: "8", 18: "4", 19: "2", 20: "1", 21: "5", 22: "9",
    23: "1", 24: "6", 25: "6", 26: "4", 27: "1", 28: "11", 29: "5",
    30: "2", 31: "3", 32: "2", 34: "4", 35: "2", 36: "4", 37: "3",
    38: "3", 39: "2", 40: "9", 41: "1", 42: "9",
}
VALID_TOPICS = {str(i) for i in range(1, 12)}


def topic_of(entry):
    """按 role（保留的来源标签）判断该句应归入哪个站点主题。"""
    role = entry.get("role", "")
    if role.startswith("大作文模板"):
        if " · 开头 · " in role:
            return "10"
        tag = role.split(" · ")[-1]
        if tag not in TOPIC_BY_TAG:
            sys.exit("未映射的大作文 tag: " + tag)
        return TOPIC_BY_TAG[tag]
    if role.startswith("小作文模板"):
        return "9"
    m = re.search(r"押题范文 · NO(\d+)", role)
    if not m or int(m.group(1)) not in TOPIC_BY_NO:
        sys.exit("未映射的押题来源: " + role)
    return TOPIC_BY_NO[int(m.group(1))]


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip()).lower()


def filled_examples():
    """模板句 → 历年范文里填好占位符的实例（只收确实出现在范文原句里的）。"""
    wa = load("writing_apply.json")
    out = {}
    for year, v in wa.items():
        slots = {}
        for s in v.get("slot_used") or []:
            if s.get("name") and s.get("en"):
                slots.setdefault(s["name"], s["en"])
        text = v.get("apply_en") or ""
        for p in v.get("key_phrases") or []:
            tpl = p.get("en") or ""
            if "{{" not in tpl or tpl in out:
                continue
            s = tpl
            for k, val in slots.items():
                s = s.replace("{{" + k + "}}", val)
            if "{{" not in s and s in text:
                out[tpl] = s
    return out


def big_topic(example_map):
    wt = load("writing_templates.json")
    seen, items = set(), []
    for sid in BIG_ORDER:
        sec = next(s for s in wt["sections"] if s["id"] == sid)
        rows = sorted(sec.get("sentences") or [], key=lambda x: -(x.get("freq") or 0))
        for x in rows:
            en = (x.get("en") or "").strip()
            cn = (x.get("cn") or "").strip()
            if not en or not cn or norm(en) in seen:
                continue
            seen.add(norm(en))
            tag = (x.get("tag") or "").strip()
            role = BIG_LABEL[sid] + (" · " + tag if tag else "")
            items.append({
                "en": en, "zh": cn, "example": example_map.get(en, ""),
                "role": "大作文模板 · " + role, "source": "big_tpl", "freq": x.get("freq") or 0,
            })
    return {"id": "m1", "title": "我的模板句 · 大作文", "sortOrder": 101, "entries": items}


def small_topic():
    sw = load("small_writing.json")
    seen, items = set(), []
    for b in sw["banks"]:
        rows = sorted(b.get("items") or [], key=lambda x: -(x.get("freq") or 0))
        for x in rows:
            if x.get("hidden"):
                continue
            en = (x.get("en") or "").strip()
            cn = (x.get("cn") or "").strip()
            if not en or not cn or norm(en) in seen:
                continue
            seen.add(norm(en))
            ex = x.get("ex") or []
            tag = (x.get("tag") or "").strip()
            role = (b.get("label") or b.get("id") or "").strip()
            if tag:
                role += " · " + tag
            items.append({
                "en": en, "zh": cn, "example": (ex[0].get("en") or "") if ex else "",
                "role": "小作文模板 · " + role, "source": "small_tpl", "freq": x.get("freq") or 0,
            })
    return {"id": "m2", "title": "我的模板句 · 小作文", "sortOrder": 102, "entries": items}


def yati_topic():
    y = load("yati.json")
    seen, items = set(), []
    for g in y["groups"]:
        for it in g["items"]:
            no = it["no"]
            taken = 0
            for bi, b in enumerate(it.get("blocks") or []):
                if bi == 0 or taken >= 2:      # 第一段多为图表数据，不放进通用句库
                    continue
                for s in b.get("sents") or []:
                    en = (s.get("en") or "").strip()
                    cn = (s.get("cn") or "").strip()
                    words = len(en.split())
                    if (not en or not cn or taken >= 2 or norm(en) in seen
                            or not (10 <= words <= 22) or not en.endswith(".")
                            or re.search(r"\d|%|\{\{", en)
                            or en.startswith(YATI_BAD)):
                        continue
                    seen.add(norm(en))
                    taken += 1
                    items.append({
                        "en": en, "zh": cn, "example": "",
                        "role": "押题范文 · NO%s 第%d段" % (no, bi + 1), "source": "yati",
                    })
    return {"id": "m3", "title": "我的范文句 · 押题", "sortOrder": 103, "entries": items}


def main():
    # 三方题号 / 段数 / 句数没有硬断言（只做摘抄），但结构缺失必须报错，避免静默产出空组
    for f in ("writing_templates.json", "small_writing.json", "yati.json", "writing_apply.json"):
        if not (DATA / f).is_file():
            sys.exit("缺少真源: " + f)
    items = big_topic(filled_examples())["entries"] + small_topic()["entries"] + yati_topic()["entries"]
    groups = {}
    for e in items:
        e.pop("freq", None)          # 内部排序字段不写进生成文件
        if not all(k in e for k in ("en", "zh", "example", "role", "source")):
            sys.exit("字段不全: %r" % e)
        tid = topic_of(e)
        if tid not in VALID_TOPICS:
            sys.exit("未知主题: " + tid)
        groups.setdefault(tid, []).append(e)
    if sum(len(v) for v in groups.values()) != len(items):
        sys.exit("归类后条数不一致")
    topics = [{"id": tid, "entries": groups[tid]} for tid in sorted(groups, key=int)]
    OUT.write_text(json.dumps({"topics": topics}, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n",
                   encoding="utf-8", newline="")
    print("written %s: %d entries / %d topics: %s" % (
        OUT.relative_to(ROOT), len(items), len(topics),
        ", ".join("%s=%d" % (t["id"], len(t["entries"])) for t in topics)))


if __name__ == "__main__":
    main()
