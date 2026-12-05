#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""离线补丁：给现有 expressions.json 打来源 id、并入 tools/expressions_added.json、
统一改成「固定搭配 + 整句 + 小字中文」。不需要站点 Cookie，可重复执行。

全量联网重建仍走 fetch_expressions.py，末尾同样调用 reshape，结果一致。
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fetch_expressions as fx
from reshape_expressions import reshape


def main():
    data = json.loads(fx.OUT.read_text(encoding="utf-8"))
    data = fx.tag_sources(data)
    data = fx.merge_added(data)
    data = reshape(data)
    fx.write_data(data)
    print("patched %s: %d entries (%d mine / %d added)" % (
        fx.OUT.relative_to(fx.ROOT), data["meta"]["entries"],
        data["meta"]["customEntries"], data["meta"]["addedEntries"]))


if __name__ == "__main__":
    main()
