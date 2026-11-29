"""例句 → 真题文章反查表：给批量导入时没存 article_id 的词条补来源，供生词汇总按主题归类。

真源：pwa/data/{year}.json + pwa/data/en1/{year}.json 的 sentences[].en。
输出：pwa/data/vocab_src_map.json（norm(en) -> {a: article_id, s: sentence_id}）。
norm 规则必须与 pwa/js/vocabmap.js 的 vmNorm 完全一致。
"""
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def norm(s):
    s = re.sub(r"\s+", " ", str(s or "").strip().lower())
    s = s.replace("\u2018", "'").replace("\u2019", "'")
    return re.sub(r"[^a-z0-9' ]", "", s).strip()


def main():
    idx = {}
    files = sorted(glob.glob(os.path.join(ROOT, "pwa/data/20*.json")) +
                   glob.glob(os.path.join(ROOT, "pwa/data/en1/20*.json")))
    for f in files:
        try:
            d = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(d, dict) or not isinstance(d.get("articles"), list):
            continue
        for art in d["articles"]:
            aid = art.get("id")
            if not aid:
                continue
            for st in art.get("sentences", []):
                key = norm(st.get("en"))
                if not key or key in idx:
                    continue
                idx[key] = {"a": aid, "s": st.get("id") or ""}
    out = os.path.join(ROOT, "pwa/data/vocab_src_map.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(idx, fh, ensure_ascii=False, separators=(",", ":"))
    print("例句反查表：%d 条 → %s (%d bytes)" % (len(idx), out, os.path.getsize(out)))


if __name__ == "__main__":
    main()
