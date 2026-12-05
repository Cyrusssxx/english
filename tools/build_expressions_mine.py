#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把用户自己的模板句 / 范文句抽成 expressions.json 的附加主题（tools/expressions_mine.json）。

真源：pwa/data/writing_templates.json（大作文句池）、small_writing.json（小作文 banks）、
yati.json（押题逐句范文）；writing_apply.json 只用来给带 {{占位符}} 的模板句找一句
真题里填好的实例作为 example。输出由 tools/fetch_expressions.py 合并进站点数据。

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
                "role": "大作文模板 · " + role, "freq": x.get("freq") or 0,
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
                "role": "小作文模板 · " + role, "freq": x.get("freq") or 0,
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
                        "role": "押题范文 · NO%s 第%d段" % (no, bi + 1),
                    })
    return {"id": "m3", "title": "我的范文句 · 押题", "sortOrder": 103, "entries": items}


def main():
    # 三方题号 / 段数 / 句数没有硬断言（只做摘抄），但结构缺失必须报错，避免静默产出空组
    for f in ("writing_templates.json", "small_writing.json", "yati.json", "writing_apply.json"):
        if not (DATA / f).is_file():
            sys.exit("缺少真源: " + f)
    topics = [big_topic(filled_examples()), small_topic(), yati_topic()]
    for t in topics:
        if not t["entries"]:
            sys.exit("空组: " + t["id"])
        # 生成文件不携带内部 freq 字段
        for e in t["entries"]:
            e.pop("freq", None)
            if not all(k in e for k in ("en", "zh", "example", "role")):
                sys.exit("字段不全: %r" % e)
    OUT.write_text(json.dumps({"topics": topics}, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n",
                   encoding="utf-8", newline="")
    print("written %s: %s" % (OUT.relative_to(ROOT), ", ".join("%s=%d" % (t["id"], len(t["entries"])) for t in topics)))


if __name__ == "__main__":
    main()
