#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 eng.cxyonly.fans 拉取「词句练习」全量数据，生成 pwa/data/expressions.json。

接口 /api/expressions 需要登录态。Cookie 只从环境变量读取，不写进脚本或仓库：
    EXPRESSIONS_COOKIE='...' python tools/fetch_expressions.py

生成文件是纯静态数据（11 主题 / 363 词句，含归类到各主题的自有句 / 33 仿写题），页面运行时不联网。
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://eng.cxyonly.fans/api/expressions"
OUT = ROOT / "pwa" / "data" / "expressions.json"

ENTRY_KEYS = ("en", "zh", "example", "role")
EX_KEYS = ("id", "topicId", "title", "level", "sortOrder", "model", "pattern", "task", "reference", "checks")


def fetch(cookie: str) -> dict:
    req = urllib.request.Request(API, headers={
        "Cookie": cookie,
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0",
    })
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8"))


def normalize(raw: dict) -> dict:
    if not isinstance(raw.get("topics"), list) or not isinstance(raw.get("exercises"), list):
        raise ValueError("接口返回结构异常：缺少 topics / exercises")
    topics = []
    for t in sorted(raw["topics"], key=lambda x: int(x.get("sortOrder", 0))):
        entries = [{k: e[k] for k in ENTRY_KEYS if k in e} for e in t.get("entries", [])]
        for e in entries:
            if not all(e.get(k) for k in ENTRY_KEYS):
                raise ValueError("词条字段不全: %r" % e)
        topics.append({
            "id": str(t["id"]),
            "title": t["title"],
            "sortOrder": int(t.get("sortOrder", 0)),
            "entries": entries,
        })
    exercises = []
    for e in sorted(raw["exercises"], key=lambda x: (int(x.get("topicId", 0)), int(x.get("sortOrder", 0)))):
        row = {k: e[k] for k in EX_KEYS if k in e}
        if not all(row.get(k) for k in EX_KEYS):
            raise ValueError("仿写题字段不全: %r" % row)
        exercises.append(row)
    ids = {t["id"] for t in topics}
    for e in exercises:
        if e["topicId"] not in ids:
            raise ValueError("仿写题指向未知主题: %s" % e["id"])
    return {
        "meta": {
            "source": API,
            "fetchedAt": datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d"),
            "topics": len(topics),
            "entries": sum(len(t["entries"]) for t in topics),
            "exercises": len(exercises),
        },
        "topics": topics,
        "exercises": exercises,
    }


def merge_mine(data: dict) -> dict:
    """把本地摘抄的模板句 / 范文句并入站点原有主题（tools/expressions_mine.json）。

    生成文件按目标主题 id 分组；这里只往对应主题追加，不单开「我的句子」主题。
    英文归一化去重；role 保留来源标签（大作文模板 / 小作文模板 / 押题范文）。
    """
    path = ROOT / "tools" / "expressions_mine.json"
    if not path.is_file():
        return data
    mine = json.loads(path.read_text(encoding="utf-8"))
    def key(s):
        return " ".join(str(s or "").split()).lower()
    by_id = {t["id"]: t for t in data["topics"]}
    seen = {key(e["en"]) for t in data["topics"] for e in t["entries"]}
    added = 0
    for t in mine.get("topics", []):
        target = by_id.get(str(t["id"]))
        if target is None:
            raise ValueError("自有句子指向未知主题: %s" % t["id"])
        for e in t.get("entries", []):
            k = key(e.get("en"))
            if not k or k in seen:
                continue
            seen.add(k)
            target["entries"].append({f: e.get(f, "") for f in ENTRY_KEYS})
            added += 1
    data["meta"].pop("customTopics", None)
    data["meta"]["topics"] = len(data["topics"])
    data["meta"]["entries"] = sum(len(t["entries"]) for t in data["topics"])
    data["meta"]["customEntries"] = added
    return data


def main():
    cookie = os.environ.get("EXPRESSIONS_COOKIE", "").strip()
    if not cookie:
        sys.exit("需要环境变量 EXPRESSIONS_COOKIE（站点登录 Cookie）")
    data = merge_mine(normalize(fetch(cookie)))
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8", newline="")
    print("written %s: %d topics / %d entries (%d mine) / %d exercises" % (
        OUT.relative_to(ROOT), data["meta"]["topics"], data["meta"]["entries"],
        data["meta"].get("customEntries", 0), data["meta"]["exercises"]))


if __name__ == "__main__":
    main()
