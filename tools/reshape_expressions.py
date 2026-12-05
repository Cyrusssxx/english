#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把词句条目统一成「固定搭配 + 整句 + 小字中文」结构，并填掉所有 {{槽位}}。

真源：tools/expressions_index.json（pid → 原始整句）、tools/expressions_pairs.json
（pid → 搭配/搭配中文/例句中文，由 build_pairs.py 生成）。填写后的 origin 与 _pid
写回条目，脚本可重复执行；全量重建走 fetch_expressions.py 时同样调用本模块。
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "expressions_index.json"
PAIRS = ROOT / "expressions_pairs.json"

SLOT = re.compile(r"\{\{\s*([^}]+?)\s*\}\}")

TOPIC_EN = {
    "1": "cultural exchange", "2": "personal growth", "3": "healthy living",
    "4": "environmental protection", "5": "digital technology", "6": "volunteering",
    "7": "interpersonal communication", "8": "career development", "9": "the activity",
    "10": "the chart", "11": "public services",
}
TOPIC_ZH = {
    "1": "文化交流", "2": "个人成长", "3": "健康生活", "4": "环境保护",
    "5": "数字科技", "6": "志愿服务", "7": "人际沟通", "8": "职业发展",
    "9": "该活动", "10": "该图表", "11": "公共服务",
}
SLOT_EN = {
    "audience": "students", "item1": "volunteering", "item2": "reading clubs",
    "item3": "sports activities", "detail": "the practical details", "task": "practice",
    "join": "take part in", "num1": "30%", "num2": "45%", "num3": "20%", "num4": "25%",
    "action": "do some reading", "gain": "valuable experience", "place": "the school library",
    "time1": "2019", "time2": "2024", "time3": "2021", "time4": "2020", "time5": "2018",
    "time6": "2023", "expect": "send your reply", "ving": "putting", "benefit": "enjoy the activity",
    "fault": "a delay in my reply", "impact": "inconvenience", "cause": "a tight schedule",
    "quality": "talent", "achievement": "the speech contest", "subject": "personal growth",
    "feature": "practical value", "content": "reading and discussion", "purpose": "help students learn",
    "habit1": "read every day", "habit2": "take regular exercise", "advantage": "an active mind",
    "aspect1": "reading and practice", "gain1": "gain practical skills",
    "need": "improve their skills", "time": "Friday afternoon",
    "content1": "a talk", "content2": "a workshop", "content3": "group discussion",
    "next step": "take further action", "goal": "greater success",
    "requirement": "the rules", "deadline": "Friday", "outcome": "benefit from it",
    "product": "device", "problem": "a strange noise", "percent total": "60%",
    "percent1": "42%", "percent3": "18%", "行为": "taking part in the activity",
    "主题名词": "the theme", "例子1": "reading clubs", "例子2": "sports activities",
    "例子3": "volunteer work",
}
SLOT_ZH = {
    "audience": "学生", "item1": "志愿活动", "item2": "阅读社团", "item3": "体育活动",
    "detail": "具体细节", "task": "练习", "join": "参加", "num1": "30%", "num2": "45%",
    "num3": "20%", "num4": "25%", "action": "做一些阅读", "gain": "宝贵经验",
    "place": "学校图书馆", "time1": "2019年", "time2": "2024年", "time3": "2021年",
    "time4": "2020年", "time5": "2018年",     "time6": "2023年", "expect": "回复",
    "ving": "", "benefit": "享受活动", "fault": "回复延误", "impact": "不便",
    "cause": "日程紧张", "quality": "才华", "achievement": "演讲比赛", "subject": "个人成长",
    "feature": "实用价值", "content": "阅读与讨论", "purpose": "帮助学生学习",
    "habit1": "每天阅读", "habit2": "规律锻炼", "advantage": "思维活跃",
    "aspect1": "阅读与实践", "gain1": "获得实用技能", "need": "提升技能", "time": "周五下午",
    "content1": "讲座", "content2": "工作坊", "content3": "小组讨论",
    "next step": "继续行动", "goal": "更大的成功",
    "requirement": "相关规定", "deadline": "周五", "outcome": "从中受益",
    "product": "设备", "problem": "异响", "percent total": "60%", "percent1": "42%",
    "percent3": "18%", "行为": "参加该活动", "主题名词": "该主题",
    "例子1": "阅读社团", "例子2": "体育活动", "例子3": "志愿活动",
}


def norm(s):
    return " ".join(str(s or "").split()).lower()


def fill(text, topic_id, zh=False):
    table = SLOT_ZH if zh else SLOT_EN

    def repl(m):
        k = m.group(1).strip()
        if k == "topic" or k == "主题名词":
            return TOPIC_ZH.get(str(topic_id), "该主题") if zh else TOPIC_EN.get(str(topic_id), "the topic")
        if str(topic_id) == "10" and k in ("item1", "item2", "item3"):
            chart = {"item1": ("the first category", "第一类"),
                     "item2": ("the second category", "第二类"),
                     "item3": ("the third category", "第三类")}
            return chart[k][1] if zh else chart[k][0]
        if k not in table:
            raise ValueError("未配置的槽位: " + k)
        return table[k]

    return SLOT.sub(repl, str(text or ""))


def reshape(data):
    index = json.loads(INDEX.read_text(encoding="utf-8"))
    pairs = json.loads(PAIRS.read_text(encoding="utf-8"))
    by_pid = {str(x["pid"]): x for x in index}
    by_en = {norm(x["en"]): x for x in index}
    for t in data["topics"]:
        for e in t["entries"]:
            pid = str(e.get("_pid") or "")
            row = by_pid.get(pid) if pid else by_en.get(norm(e["en"]))
            if row is None:
                raise ValueError("找不到词句索引: %s" % e.get("en", ""))
            pid = str(row["pid"])
            pair = pairs.get(pid)
            if not pair:
                raise ValueError("缺少搭配编排: pid %s" % pid)
            origin = row["en"]
            # 原站条目的 origin 是搭配本身，整句在索引 ex 里；自有整句按槽位填出实例。
            sent_en = row.get("ex") if row["s"] == "site" else fill(origin, t["id"])
            if sent_en:
                sent_en = sent_en[0].upper() + sent_en[1:]
            sent_zh = pair["sentenceZh"] if row["s"] == "site" else fill(row["zh"], t["id"], zh=True)
            if SLOT.search(sent_en + sent_zh):
                raise ValueError("槽位未填完: pid %s / %s" % (pid, sent_en))
            e["_pid"] = pid
            e["origin"] = origin
            if pair["phrase"]:
                e["en"] = pair["phrase"]
                e["zh"] = pair["phraseZh"]
            e["example"] = sent_en
            e["exampleZh"] = pair["sentenceZh"] or sent_zh
    return data
