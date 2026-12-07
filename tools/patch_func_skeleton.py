# -*- coding: utf-8 -*-
"""定点同步 func_cards 里单套骨架的 en/cn（2026-12-08）。

背景：FUNC_CARDS 真源在 tools/small_writing_extra.py，但**不能重跑
build_small_writing.py**（会丢 minutes / 场景决策 / LETTER_VARIANTS / 会议纪要）。
本脚本只把指定 card + 指定 name 的骨架 en/cn 从真源覆盖进 small_writing.json，
**字节级定点替换**：不动缩进/换行/其余任何字节（原文件 1 空格缩进 + CRLF）。

用法：改完 EXTRA.FUNC_CARDS 里目标骨架后跑本脚本；可重复运行（已同步则跳过）。
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import small_writing_extra as EXTRA  # noqa: E402

JSON_PATH = os.path.join(ROOT, 'pwa', 'data', 'small_writing.json')
CARD_ID = 'sw_func_p2'
SKELETON_NAME = '建议信'


def main():
    src_card = next((c for c in EXTRA.FUNC_CARDS if c.get('id') == CARD_ID), None)
    assert src_card, '真源找不到卡片 %s' % CARD_ID
    src = next((s for s in src_card.get('skeletons', []) if s.get('name') == SKELETON_NAME), None)
    assert src, '真源找不到骨架 %s' % SKELETON_NAME

    text = io.open(JSON_PATH, encoding='utf-8', newline='').read()

    # 1 空格缩进下的 JSON 行：定位到卡片后再找目标 en/cn，避免全局误替换
    card_pos = text.find('"id": "%s"' % CARD_ID)
    assert card_pos > 0, 'JSON 找不到卡片 %s' % CARD_ID
    # 卡片结束取下一个 '"id": "' 之前（func_cards 内连续卡片）
    next_pos = text.find('"id": "', card_pos + 10)
    if next_pos < 0:
        next_pos = len(text)
    seg = text[card_pos:next_pos]
    name_pos = seg.find('"name": "%s"' % SKELETON_NAME)
    assert name_pos >= 0, 'JSON 找不到骨架 %s' % SKELETON_NAME

    # 从 name 往后取第一处 en/cn（骨架字段顺序 name/tip/en/cn/def）
    tail = seg[name_pos:]
    en_start = tail.find('"en": "')
    cn_start = tail.find('"cn": "', en_start)
    en_end = tail.find('",\r\n', en_start)
    cn_end = tail.find('",\r\n', cn_start)
    assert min(en_start, cn_start, en_end, cn_end) > 0, '骨架字段解析失败'
    old_en = tail[en_start + len('"en": "'):en_end]
    old_cn = tail[cn_start + len('"cn": "'):cn_end]

    if old_en == src['en'] and old_cn == src['cn']:
        print('已同步，无需改动: %s / %s' % (CARD_ID, SKELETON_NAME))
        return

    new_seg = (tail[:en_start] + '"en": "' + src['en'] + tail[en_end:])
    # 重算 cn 位置（en 长度变了）
    cn_start = new_seg.find('"cn": "')
    cn_end = new_seg.find('",\r\n', cn_start)
    new_seg = new_seg[:cn_start] + '"cn": "' + src['cn'] + new_seg[cn_end:]

    new_text = text[:card_pos] + seg[:name_pos] + new_seg + text[next_pos:]
    with io.open(JSON_PATH, 'w', encoding='utf-8', newline='') as f:
        f.write(new_text)

    print('骨架已同步: %s / %s' % (CARD_ID, SKELETON_NAME))
    print('  OLD EN:', old_en)
    print('  NEW EN:', src['en'])
    print('  NEW CN:', src['cn'])


if __name__ == '__main__':
    main()
