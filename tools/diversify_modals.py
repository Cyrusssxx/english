# -*- coding: utf-8 -*-
"""范文情态词去重复：同一篇里别通篇 ought to / could。

只用 word_swaps.json 里 should 组的方案：
  机构责任 → are supposed to
  个人建议 → are advised to
  We ought to bear in mind 是模板锚点，保留不换。

字节级定点替换，幂等；改完需重建 yati + sync_apply + build_sw。
用法：python tools/diversify_modals.py [--dry]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def P(old, new):
    return (old, new)


# 押题范文默认句（v + sents 各出现一次）
YATI = [
    P("Students ought to attempt problems first and use AI to review their reasoning.",
      "Students are advised to attempt problems first and use AI to review their reasoning."),
    P("Teachers ought to also explain the proper boundaries of its use.",
      "Teachers are also supposed to explain the proper boundaries of its use."),
    P("Parents ought to put their phones aside during meals and conversations and make time for activities with their children.",
      "Parents are advised to put their phones aside during meals and conversations and make time for activities with their children."),
    P("Individuals ought to set reasonable priorities, take regular breaks and seek support when necessary.",
      "Individuals are advised to set reasonable priorities, take regular breaks and seek support when necessary."),
    P("Employers ought to also distribute tasks fairly and respect reasonable working hours.",
      "Employers are also supposed to distribute tasks fairly and respect reasonable working hours."),
    P("Businesses ought to use simple packaging that protects products effectively, and consumers ought to pay more attention to usefulness than to appearance.",
      "Businesses are supposed to use simple packaging that protects products effectively, and consumers are advised to pay more attention to usefulness than to appearance."),
    P("Users ought to check sources, compare reports and avoid forwarding doubtful claims.",
      "Users are advised to check sources, compare reports and avoid forwarding doubtful claims."),
    P("Content creators ought to take responsibility for accuracy, while platforms ought to make corrections visible and provide effective reporting channels.",
      "Content creators are supposed to take responsibility for accuracy, while platforms ought to make corrections visible and provide effective reporting channels."),
    P("New services such as ride-hailing and shared bikes ought to complement public transport rather than replace it.",
      "New services such as ride-hailing and shared bikes are supposed to complement public transport rather than replace it."),
    P("Ultimately, everyday transport ought to first serve those who depend on it most.",
      "Ultimately, everyday transport is supposed to first serve its most dependent users."),
    P("With more residents still to be reached, courses ought to stay affordable and easy to join.",
      "With more residents unreached, courses are supposed to stay affordable and easy to join."),
    P("Qualified instructors ought to provide practical courses, and participants ought to refresh their knowledge regularly.",
      "Qualified instructors are advised to provide practical courses, and participants ought to refresh their knowledge regularly."),
    P("Employers ought to provide fair recruitment procedures and opportunities for professional growth, while returnees ought to adapt their knowledge to practical needs.",
      "Employers are supposed to provide fair recruitment procedures and opportunities for professional growth, while returnees are advised to adapt their knowledge to practical needs."),
    P("Authorities ought to improve healthcare and community services, while families ought to provide companionship.",
      "Authorities are supposed to improve healthcare and community services, while families ought to provide companionship."),
    P("Schools and communities ought to invite skilled artists to offer practical workshops, while young people ought to approach these traditions with curiosity and patience.",
      "Schools and communities are supposed to invite skilled artists to offer practical workshops, while young people are advised to approach these traditions with curiosity and patience."),
    P("Students ought to assess their interests and abilities, investigate the curriculum and seek advice from teachers and professionals.",
      "Students are advised to assess their interests and abilities, investigate the curriculum and seek advice from teachers and professionals."),
    P("Universities ought to also provide clear information about different paths.",
      "Universities are also supposed to provide clear information about different paths."),
    P("Authorities ought to manage visitor numbers and improve waste collection, while operators ought to adopt responsible business practices.",
      "Authorities are supposed to manage visitor numbers and improve waste collection, while operators are advised to adopt responsible business practices."),
    P("To make the most of its benefits, students ought to examine AI-generated answers critically, while universities ought to promote responsible use.",
      "To make the most of its benefits, students are advised to examine AI-generated answers critically, while universities are supposed to promote responsible use."),
    P("Employers could provide on-the-job training, while individuals ought to select courses that align with their personal goals.",
      "Employers could provide on-the-job training, while individuals are advised to select courses that align with their personal goals."),
    P("To make the most of it, students ought to set clear priorities and keep some time for rest.",
      "To make the most of it, students are advised to set clear priorities and keep some time for rest."),
    P("To make them work better, schools and workplaces ought to leave room for exercise and conversation.",
      "To make them work better, schools and workplaces are supposed to leave room for exercise and conversation."),
    # 字数压回 200 以内（are supposed to 比 ought to 多一词）
    P("Ultimately, everyday transport is supposed to first serve those who depend on it most.",
      "Ultimately, everyday transport is supposed to first serve its most dependent users."),
    P("With more residents still to be reached, courses are supposed to stay affordable and easy to join.",
      "With more residents unreached, courses are supposed to stay affordable and easy to join."),
]

# 押题替换句 + 需要跟着变的 match 前缀
YSWAP = [
    P("Ultimately, everyday transport ought to first serve", "Ultimately, everyday transport is supposed to first serve"),
    P("With more residents still to be reached", "With more residents unreached"),
    P("Qualified instructors ought to provide practical courses", "Qualified instructors are advised to provide practical courses"),
    P("Employers ought to provide fair recruitment procedures", "Employers are supposed to provide fair recruitment procedures"),
    P("Authorities ought to improve healthcare and community services", "Authorities are supposed to improve healthcare and community services"),
    P("To make the most of it, students ought to set clear priorities and keep some time for rest", "To make the most of it, students are advised to set clear priorities and keep some time for rest"),
    P("To make them work better, schools and workplaces ought to leave room for exercise and conversation", "To make them work better, schools and workplaces are supposed to leave room for exercise and conversation"),
    P("Those who run courses ought to make them easy to join, while learners ought to judge a programme by what it really offers.",
      "Those who run courses are supposed to make them easy to join, while learners are advised to judge a programme by what it really offers."),
    P("Authorities ought to strengthen services for the elderly, and families ought to stay involved in their daily lives.",
      "Authorities are supposed to strengthen services for the elderly, and families are advised to stay involved in their daily lives."),
    P("To make them work better, schools and workplaces ought to treat rest and conversation as part of the day.",
      "To make them work better, schools and workplaces are supposed to treat rest and conversation as part of the day."),
    P("To make the most of it, students ought to decide what matters first and leave room to recharge.",
      "To make the most of it, students are advised to decide what matters first and leave room to recharge."),
    P("To keep the trend going, neighbourhoods ought to make the green option the easy option.",
      "To keep the trend going, neighbourhoods are supposed to make the green option the easy option."),
    P("Employers ought to offer fair recruitment and room to grow, while returnees put their knowledge to practical use.",
      "Employers are supposed to offer fair recruitment and room to grow, while returnees put their knowledge to practical use."),
    P("The public sector ought to improve care and community services, while families offer companionship.",
      "The public sector is supposed to improve care and community services, while families offer companionship."),
    P("New modes ought to grow alongside the old ones, not at their expense.",
      "New modes are supposed to grow alongside the old ones, not at their expense."),
    P("The authorities ought to keep essential routes running for those who need them.",
      "The authorities are supposed to keep essential routes running for those who need them."),
    P("The city ought to make sure basic lines remain reliable while new services find their place.",
      "The city is supposed to make sure basic lines remain reliable while new services find their place."),
    P("Universities ought to teach students to weigh a whole offer, not just the salary line.",
      "Universities are advised to teach students to weigh a whole offer, not just the salary line."),
    P("Operators ought to adjust what they sell to the needs of the people around them.",
      "Operators are supposed to adjust what they sell to the needs of the people around them."),
    P("The responsible bodies ought to widen coverage and keep existing provision well maintained.",
      "The responsible bodies are supposed to widen coverage and keep existing provision well maintained."),
    P("Feedback from users ought to shape later improvements, since it reveals what planners miss.",
      "Feedback from users is supposed to shape later improvements, since it reveals what planners miss."),
    P("With many people still unreached, courses ought to stay affordable and easy to join.",
      "With many people still unreached, courses are supposed to stay affordable and easy to join."),
    P("Those who apply ought to care about local culture, express themselves clearly and cooperate well with others.",
      "Those who apply are advised to care about local culture, express themselves clearly and cooperate well with others."),
    P("Those interested ought to register at the association office no later than November 28.",
      "Those interested are advised to register at the association office no later than November 28."),
    P("To further promote this healthy trend, communities ought to improve facilities and guide beginners.",
      "To further promote this healthy trend, communities are supposed to improve facilities and guide beginners."),
    P("To make the most of this trend, neighbourhoods ought to make the green option the easy option.",
      "To make the most of this trend, neighbourhoods are supposed to make the green option the easy option."),
]

# 大作文示范文 + 标注文件
APPLY = [
    P("Individuals ought to choose what fits their own situation rather than follow the crowd.",
      "Individuals are advised to choose what fits their own situation rather than follow the crowd."),
    P("Platforms ought to design simple, honest services instead of ones that hold users’ attention for as long as possible.",
      "Platforms are supposed to design simple, honest services instead of ones that hold users’ attention for as long as possible."),
    # 2018 多一词顶到 181，去掉 so that 的 that 压回 180
    P("Companies could make dining out cheaper and easier to use, so that it reaches more people.",
      "Companies could make dining out cheaper and easier to use, so it reaches more people."),
]

TARGETS = [
    ("tools/yati_orig_en.json", YATI),
    ("tools/yati_swaps.py", YSWAP),
    ("pwa/data/writing_apply.json", APPLY),
    ("pwa/data/writing_apply_marks.json", APPLY),
]


def main():
    dry = "--dry" in sys.argv
    total = 0
    for rel, pairs in TARGETS:
        path = ROOT / rel
        raw = path.read_bytes()
        text = raw.decode("utf-8")
        changed = 0
        hits = []
        for old, new in pairs:
            n = text.count(old)
            if n:
                changed += n
                hits.append((n, old))
                if not dry:
                    text = text.replace(old, new)
        print("=== %s === %d 处" % (rel, changed))
        for n, old in hits:
            print("  %d  %s" % (n, old[:76]))
        total += changed
        if not dry and changed:
            data = text.encode("utf-8")
            assert raw.count(b"\r\n") == data.count(b"\r\n"), (rel, "换行被破坏")
            path.write_bytes(data)
    print("\n总计 %d 处%s" % (total, "（dry-run）" if dry else "（已写盘）"))


if __name__ == "__main__":
    main()
