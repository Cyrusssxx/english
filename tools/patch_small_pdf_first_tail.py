#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把《2.27 小作文模板》PDF 的首段/过渡/尾段标准句补进 small_writing.json 句库。

只加 tier=ammo，不改 core/must（必背 24 句数不变）；按 en 去重，幂等。
p1s2 的「来意·结合型」必须保持末位（DOM 回归断言）。
真源构建脚本 build_small_writing.py 被 md 源未映射占位符阻断，故走定点补丁。
"""
import io
import json

PATH = 'pwa/data/small_writing.json'

ADD = {
    'p1s1': [
        ('Thanks for your email. I am very glad to hear that {{topic}}.', '谢谢你的来信。很高兴得知{{topic}}。', '背景·积极'),
        ('Thank you for sharing {{topic}} with me. I truly enjoyed it.', '感谢你与我分享{{topic}}。我真的很喜欢。', '背景·积极'),
        ('I hope this letter finds you well, and I was delighted to receive your email about {{topic}}.', '展信佳。很高兴收到你关于{{topic}}的来信。', '背景·通用'),
        ('I am sorry to hear that {{topic}}, and I understand your concern about it.', '得知{{topic}}，我很难过，也理解你对此的担忧。', '背景·消极'),
        ('As a student in the {{field}} Department, it is my honor to inform you that {{topic}}.', '作为{{field}}系的学生，我很荣幸地通知你{{topic}}。', '公务自我介绍'),
        ('I am an undergraduate at a university, majoring in {{field}}.', '我是一名在校本科生，专业是{{field}}。', '公务自我介绍'),
    ],
    'p1s2': [
        ('The purpose of this letter is to {{task}}.', '本信旨在{{task}}。', '来意·正式'),
        ('It is my honor to invite you to {{join}} {{topic}}.', '我很荣幸地邀请你参加{{topic}}。', '来意·正式'),
        ('I would like to inquire about {{topic}} and ask for further details.', '我想询问{{topic}}，并了解进一步的细节。', '来意·正式'),
    ],
    'p2s1': [
        ('The details can be listed as follows.', '具体情况如下。', '过渡'),
        ('As for the questions you raised, here are my answers.', '关于你提出的问题，答复如下。', '过渡'),
        ('Let me answer your questions one by one.', '让我逐一回答你的问题。', '过渡'),
    ],
    'p3': [
        ('I would like to express my gratitude for your kind consideration of my {{topic}}.', '感谢你认真考虑我的{{topic}}。', '情感'),
        ('I hope all the members will enjoy the journey.', '希望各位都能享受这段旅程。', '情感'),
        ('For more information about {{topic}}, please do not hesitate to contact me.', '如需了解{{topic}}的更多信息，请随时与我联系。', '情感'),
        ('We would appreciate it very much if you could accept our invitation.', '如蒙应允，我们将不胜感激。', '情感'),
        ('We hope for your active participation and make this event a grand success.', '期待大家积极参与，共同使本次活动圆满成功。', '情感'),
        ('Please give my best regards to your family.', '请代我向你的家人问好。', '情感'),
        ('I would be grateful if you could reply at your earliest convenience.', '如能尽早回复，我将不胜感激。', '期待回信'),
        ('Your prompt reply will be highly appreciated.', '非常感谢您的及时回复。', '期待回信'),
        ('I am looking forward to hearing from you soon.', '期待很快收到你的来信。', '期待回信'),
    ],
}


def main():
    with io.open(PATH, encoding='utf-8') as f:
        d = json.load(f)
    banks = {b['id']: b for b in d['banks']}
    added = []
    for bid, rows in ADD.items():
        b = banks[bid]
        have = {it['en'] for it in b['items']}
        last = None
        # p1s2 的末位结合型必须留在最后
        if bid == 'p1s2':
            assert b['items'][-1].get('tag') == '来意·结合型', 'p1s2 末位结构变了'
            last = b['items'].pop()
        for en, cn, tag in rows:
            if en in have:
                continue
            b['items'].append({'en': en, 'cn': cn, 'tier': 'ammo', 'must': False,
                               'freq': 1, 'tag': tag})
            added.append(bid + ' :: ' + en[:48])
            have.add(en)
        if last:
            b['items'].append(last)
    must = sum(1 for b in d['banks'] for it in b['items']
               if it.get('tier') in ('core', 'must'))
    assert must == 24, '必背句数变了: %d' % must
    with io.open(PATH, 'w', encoding='utf-8', newline='\r\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print('新增 %d 句（必背仍 %d）' % (len(added), must))
    for a in added:
        print(' +', a)


if __name__ == '__main__':
    main()
