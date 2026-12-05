#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 eng.cxyonly.fans 拉取「词句练习」全量数据，生成 pwa/data/expressions.json。

接口 /api/expressions 需要登录态。Cookie 只从环境变量读取，不写进脚本或仓库：
    EXPRESSIONS_COOKIE='...' python tools/fetch_expressions.py

生成文件是纯静态数据（11 主题 / 372 词句，含归类到各主题的自有句与后续新增句 / 33 仿写题），
页面运行时不联网。每条词句带 source id，供前端按来源筛选：
    site=原站词句 / big_tpl=大作文模板 / small_tpl=小作文模板 / yati=押题范文 / added=后续新增。
手动新增的批次统一写 tools/expressions_added.json，不手改生成文件。
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

from reshape_expressions import reshape

ROOT = Path(__file__).resolve().parent.parent
API = "https://eng.cxyonly.fans/api/expressions"
OUT = ROOT / "pwa" / "data" / "expressions.json"
ADDED = ROOT / "tools" / "expressions_added.json"

ENTRY_KEYS = ("en", "zh", "example", "role", "source")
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
            e.setdefault("source", "site")   # 原站数据没有来源字段，统一打 site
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


def source_of_role(role):
    """兼容没有 source 字段的旧数据：按 role 前缀打来源 id。"""
    r = str(role or "")
    if r.startswith("大作文模板"):
        return "big_tpl"
    if r.startswith("小作文模板"):
        return "small_tpl"
    if r.startswith("押题范文"):
        return "yati"
    return "site"


def tag_sources(data):
    """给历史数据补 source；已有 source 不覆盖。"""
    for t in data["topics"]:
        for e in t["entries"]:
            if not e.get("source"):
                e["source"] = source_of_role(e.get("role"))
    return recount(data)


def recount(data):
    """按实际条目重算计数，重复执行同一脚本结果不变。"""
    all_entries = [e for t in data["topics"] for e in t["entries"]]
    m = data.setdefault("meta", {})
    m.pop("customTopics", None)
    m["topics"] = len(data["topics"])
    m["entries"] = len(all_entries)
    m["exercises"] = len(data.get("exercises", []))
    m["customEntries"] = sum(e.get("source") in ("big_tpl", "small_tpl", "yati") for e in all_entries)
    m["addedEntries"] = sum(e.get("source") == "added" for e in all_entries)
    return data


def merge_file(data, path, label):
    """通用追加：按目标主题 id 并入，英文归一化去重，source 由文件自带。"""
    if not path.is_file():
        return data
    rows = json.loads(path.read_text(encoding="utf-8"))
    def key(s):
        return " ".join(str(s or "").split()).lower()
    by_id = {t["id"]: t for t in data["topics"]}
    seen = {key(e.get("origin") or e["en"]) for t in data["topics"] for e in t["entries"]}
    added = 0
    for t in rows.get("topics", []):
        target = by_id.get(str(t["id"]))
        if target is None:
            raise ValueError("%s 指向未知主题: %s" % (label, t["id"]))
        for e in t.get("entries", []):
            k = key(e.get("en"))
            if not k or k in seen:
                continue
            row = {f: e.get(f, "") for f in ENTRY_KEYS}
            if not row["source"]:
                raise ValueError("%s 缺少 source: %s" % (label, e.get("en", "")))
            seen.add(k)
            target["entries"].append(row)
            added += 1
    return recount(data), added


def merge_mine(data):
    """把本地摘抄的模板句 / 范文句并入站点原有主题（tools/expressions_mine.json）。"""
    return merge_file(data, ROOT / "tools" / "expressions_mine.json", "自有句子")[0]


def merge_added(data):
    """把截图等后续新增批次并入站点原有主题（tools/expressions_added.json）。"""
    return merge_file(data, ADDED, "新增句子")[0]


def write_data(data):
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8", newline="")


def main():
    cookie = os.environ.get("EXPRESSIONS_COOKIE", "").strip()
    if not cookie:
        sys.exit("需要环境变量 EXPRESSIONS_COOKIE（站点登录 Cookie）")
    data = reshape(merge_added(merge_mine(tag_sources(normalize(fetch(cookie))))[0]))
    write_data(data)
    print("written %s: %d topics / %d entries (%d mine / %d added) / %d exercises" % (
        OUT.relative_to(ROOT), data["meta"]["topics"], data["meta"]["entries"],
        data["meta"].get("customEntries", 0), data["meta"].get("addedEntries", 0),
        data["meta"]["exercises"]))


if __name__ == "__main__":
    main()
