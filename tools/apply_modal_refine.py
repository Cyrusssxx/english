# -*- coding: utf-8 -*-
"""细化情态词：建议句 should→ought to，措施句 can→could（定点、字节级）。

边界（别越界）：
  · can be attributed to / 倒装 only...can / 结果从句 so that sb can / 能力 can 一律不动。
  · the gains should last / should you require / should not have happened 一律不动。
  · 报告类从句（the meeting decided that students should...）不动。

用法：
  python tools/apply_modal_refine.py --dry
  python tools/apply_modal_refine.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def P(old, new):
    return (old, new)


# ── 大作文模板（真源 + JSON）──────────────────────────────
WT = [
    P("Media should report on {{topic}} honestly, without exaggerating its benefits or its risks.",
      "Media ought to report on {{topic}} honestly, without exaggerating its benefits or its risks."),
    P("Documentaries and short videos can show how {{topic}} works in real life.",
      "Documentaries and short videos could demonstrate how {{topic}} works in real life."),
    P("Platforms should design simple, honest services instead of ones that hold users’ attention for as long as possible.",
      "Platforms ought to design simple, honest services instead of ones that hold users’ attention for as long as possible."),
    P("Authorities should set clear limits and make sure they are genuinely enforced.",
      "Authorities ought to set clear limits and make sure they are genuinely enforced."),
    P("Employers should find out why experienced staff are the least satisfied, not just look at the overall figure.",
      "Employers ought to find out why experienced staff are the least satisfied, not just look at the overall figure."),
    P("Government can fund public facilities so that {{topic}} is not limited to those who can pay.",
      "Government could fund public facilities so that {{topic}} is not limited to those who can pay."),
    P("Schools can build {{topic}} into daily routines instead of treating it as an extra.",
      "Schools could build {{topic}} into daily routines instead of treating it as an extra."),
    P("Companies can make {{topic}} cheaper and easier to use, so that it reaches more people.",
      "Companies could make {{topic}} cheaper and easier to use, so that it reaches more people."),
    P("Documentaries and short videos can demonstrate how {{topic}} works in real life.",
      "Documentaries and short videos could demonstrate how {{topic}} works in real life."),
    P("Classes on {{topic}} can help students tell safe use from misuse.",
      "Classes on {{topic}} could help students tell safe use from misuse."),
]

# ── 大作文示范文（具体题材，真源不重跑）──────────────────
APPLY = [
    P("Individuals should choose what fits their own situation rather than follow the crowd.",
      "Individuals ought to choose what fits their own situation rather than follow the crowd."),
    P("Media should report on travelling honestly, without exaggerating its benefits or its risks.",
      "Media ought to report on travelling honestly, without exaggerating its benefits or its risks."),
    P("Media should report on mobile reading honestly, without exaggerating its benefits or its risks.",
      "Media ought to report on mobile reading honestly, without exaggerating its benefits or its risks."),
    P("Media should report on health literacy honestly, without exaggerating its benefits or its risks.",
      "Media ought to report on health literacy honestly, without exaggerating its benefits or its risks."),
    P("Companies can make domestic car brands cheaper and easier to use, so that they reach more people.",
      "Companies could make domestic car brands cheaper and easier to use, so that they reach more people."),
    P("Companies can make dining out cheaper and easier to use, so that it reaches more people.",
      "Companies could make dining out cheaper and easier to use, so that it reaches more people."),
    P("Schools can build part-time work into daily routines instead of treating it as an extra.",
      "Schools could build part-time work into daily routines instead of treating it as an extra."),
    P("Schools can build career planning into daily routines instead of treating it as an extra.",
      "Schools could build career planning into daily routines instead of treating it as an extra."),
    P("Schools can build practical training into daily routines instead of treating it as an extra.",
      "Schools could build practical training into daily routines instead of treating it as an extra."),
    P("Schools can build outdoor activity into daily routines instead of treating it as an extra.",
      "Schools could build outdoor activity into daily routines instead of treating it as an extra."),
    P("Government can fund public facilities so that city living is not limited to those who can pay.",
      "Government could fund public facilities so that city living is not limited to those who can pay."),
    P("Government can fund public facilities so that museum visiting is not limited to those who can pay.",
      "Government could fund public facilities so that museum visiting is not limited to those who can pay."),
    P("Documentaries and short videos can show how museum visiting works in real life.",
      "Documentaries and short videos could demonstrate how museum visiting works in real life."),
]

# ── 小作文模板/范文 ─────────────────────────────────────
SW = [
    P("One point worth noting is that {{ving}} {{topic}} into practice can help you grasp {{detail}} better.",
      "One point worth noting is that {{ving}} {{topic}} into practice could help you grasp {{detail}} better."),
]

# ── 押题范文默认句 ─────────────────────────────────────
YATI = [
    P("Employers can provide on-the-job training, while individuals should select courses that align with their personal goals.",
      "Employers could provide on-the-job training, while individuals ought to select courses that align with their personal goals."),
    P("New services such as ride-hailing and shared bikes should complement public transport rather than replace it.",
      "New services such as ride-hailing and shared bikes ought to complement public transport rather than replace it."),
    P("While encouraging new forms of mobility, the authorities should ensure that essential bus routes continue to operate properly.",
      "While encouraging new forms of mobility, the authorities ought to ensure that essential bus routes continue to operate properly."),
    P("Ultimately, everyday transport should first serve those who depend on it most.",
      "Ultimately, everyday transport ought to first serve those who depend on it most."),
    P("Universities should help students judge an offer by more than its starting salary.",
      "Universities ought to help students judge an offer by more than its starting salary."),
    P("Operators should shape their offer around the people they serve.",
      "Operators ought to shape their offer around the people they serve."),
    P("One point worth noting is that applicants should be interested in local culture, communicate clearly and work well in a team.",
      "One point worth noting is that applicants ought to be interested in local culture, communicate clearly and work well in a team."),
    P("Authorities should extend these facilities to more locations and ensure that existing routes remain unobstructed and well maintained.",
      "Authorities ought to extend these facilities to more locations and ensure that existing routes remain unobstructed and well maintained."),
    P("User feedback should also guide future designs, since it can reveal problems that planners overlook.",
      "User feedback ought to also guide future designs, since it can reveal problems that planners overlook."),
    P("With more residents still to be reached, courses should stay affordable and easy to join.",
      "With more residents still to be reached, courses ought to stay affordable and easy to join."),
    P("Qualified instructors should provide practical courses, and participants should refresh their knowledge regularly.",
      "Qualified instructors ought to provide practical courses, and participants ought to refresh their knowledge regularly."),
    P("Employers should provide fair recruitment procedures and opportunities for professional growth, while returnees should adapt their knowledge to practical needs.",
      "Employers ought to provide fair recruitment procedures and opportunities for professional growth, while returnees ought to adapt their knowledge to practical needs."),
    P("Authorities should improve healthcare and community services, while families should provide companionship.",
      "Authorities ought to improve healthcare and community services, while families ought to provide companionship."),
    P("The figures suggest that businesses should take both channels into account when planning their sales strategies.",
      "The figures suggest that businesses ought to take both channels into account when planning their sales strategies."),
    P("We should bear in mind that independent thinking is of great importance to our personal development.",
      "We ought to bear in mind that independent thinking is of great importance to our personal development."),
    P("Students should attempt problems first and use AI to review their reasoning.",
      "Students ought to attempt problems first and use AI to review their reasoning."),
    P("Teachers should also explain the proper boundaries of its use.",
      "Teachers ought to also explain the proper boundaries of its use."),
    P("We should bear in mind that meaningful companionship is of great importance to family life.",
      "We ought to bear in mind that meaningful companionship is of great importance to family life."),
    P("Parents should put their phones aside during meals and conversations and make time for activities with their children.",
      "Parents ought to put their phones aside during meals and conversations and make time for activities with their children."),
    P("Individuals should set reasonable priorities, take regular breaks and seek support when necessary.",
      "Individuals ought to set reasonable priorities, take regular breaks and seek support when necessary."),
    P("Employers should also distribute tasks fairly and respect reasonable working hours.",
      "Employers ought to also distribute tasks fairly and respect reasonable working hours."),
    P("We should bear in mind that responsible consumption is of great importance to environmental protection.",
      "We ought to bear in mind that responsible consumption is of great importance to environmental protection."),
    P("Businesses should use simple packaging that protects products effectively, and consumers should pay more attention to usefulness than to appearance.",
      "Businesses ought to use simple packaging that protects products effectively, and consumers ought to pay more attention to usefulness than to appearance."),
    P("Authorities can encourage recyclable materials and discourage wasteful practices.",
      "Authorities could encourage recyclable materials and discourage wasteful practices."),
    P("We should bear in mind that honesty is of great importance to online communication.",
      "We ought to bear in mind that honesty is of great importance to online communication."),
    P("Users should check sources, compare reports and avoid forwarding doubtful claims.",
      "Users ought to check sources, compare reports and avoid forwarding doubtful claims."),
    P("Content creators should take responsibility for accuracy, while platforms should make corrections visible and provide effective reporting channels.",
      "Content creators ought to take responsibility for accuracy, while platforms ought to make corrections visible and provide effective reporting channels."),
    P("We should bear in mind that cultural inheritance requires active participation.",
      "We ought to bear in mind that cultural inheritance requires active participation."),
    P("Schools and communities should invite skilled artists to offer practical workshops, while young people should approach these traditions with curiosity and patience.",
      "Schools and communities ought to invite skilled artists to offer practical workshops, while young people ought to approach these traditions with curiosity and patience."),
    P("We should bear in mind that a suitable choice is of great importance to personal development.",
      "We ought to bear in mind that a suitable choice is of great importance to personal development."),
    P("Students should assess their interests and abilities, investigate the curriculum and seek advice from teachers and professionals.",
      "Students ought to assess their interests and abilities, investigate the curriculum and seek advice from teachers and professionals."),
    P("Universities should also provide clear information about different paths.",
      "Universities ought to also provide clear information about different paths."),
    P("Authorities should manage visitor numbers and improve waste collection, while operators should adopt responsible business practices.",
      "Authorities ought to manage visitor numbers and improve waste collection, while operators ought to adopt responsible business practices."),
    P("Tourists should also avoid littering and respect local rules.",
      "Tourists ought to also avoid littering and respect local rules."),
    P("Online platforms should improve content quality, while libraries and communities make offline activities more inviting.",
      "Online platforms ought to improve content quality, while libraries and communities make offline activities more inviting."),
    P("To make the most of its benefits, students should examine AI-generated answers critically, while universities should promote responsible use.",
      "To make the most of its benefits, students ought to examine AI-generated answers critically, while universities ought to promote responsible use."),
    P("To sustain this positive trend, communities should improve facilities and guide beginners.",
      "To sustain this positive trend, communities ought to improve facilities and guide beginners."),
    P("To make the most of this trend, communities should support second-hand markets and charity collection.",
      "To make the most of this trend, communities ought to support second-hand markets and charity collection."),
    P("Colleges can help by offering better guidance on both study and career planning.",
      "Colleges could help by offering better guidance on both study and career planning."),
    P("Individuals can set realistic goals and stick to a weekly plan, while relevant organizations can provide accessible facilities and training guidance.",
      "Individuals could set realistic goals and stick to a weekly plan, while relevant organizations could provide accessible facilities and training guidance."),
    P("To keep the trend going, communities should make green choices simpler and more visible.",
      "To keep the trend going, communities ought to make green choices simpler and more visible."),
    P("To make them work better, schools and workplaces should leave room for exercise and conversation.",
      "To make them work better, schools and workplaces ought to leave room for exercise and conversation."),
    P("To make the most of it, students should set clear priorities and keep some time for rest.",
      "To make the most of it, students ought to set clear priorities and keep some time for rest."),
    P("Equally importantly, you can ask it to explain difficult concepts, generate practice questions or give feedback on your English writing.",
      "Equally importantly, you could ask it to explain difficult concepts, generate practice questions or give feedback on your English writing."),
    P("You can then contact him as soon as you arrive.",
      "You could then contact him as soon as you arrive."),
    P("If you are interested, you can register at the department office before Friday.",
      "If you are interested, you could register at the department office before Friday."),
    P("As for suggestions, we should bring water and wear comfortable shoes, since the walk may take a couple of hours.",
      "As for suggestions, we ought to bring water and wear comfortable shoes, since the walk may take a couple of hours."),
]

# ── 押题替换句 + 定位前缀 ───────────────────────────────
YSWAP = [
    P("Employers can provide on-the-job training", "Employers could provide on-the-job training"),
    P("Ultimately, everyday transport should first serve", "Ultimately, everyday transport ought to first serve"),
    P("Universities should help students judge an offer by more", "Universities ought to help students judge an offer by more"),
    P("Operators should shape their offer around the people they serve", "Operators ought to shape their offer around the people they serve"),
    P("Authorities should extend these facilities to more locations", "Authorities ought to extend these facilities to more locations"),
    P("User feedback should also guide future designs", "User feedback ought to also guide future designs"),
    P("Qualified instructors should provide practical courses", "Qualified instructors ought to provide practical courses"),
    P("Employers should provide fair recruitment procedures", "Employers ought to provide fair recruitment procedures"),
    P("Authorities should improve healthcare and community services", "Authorities ought to improve healthcare and community services"),
    P("The figures suggest that businesses should take both channels into account", "The figures suggest that businesses ought to take both channels into account"),
    P("One point worth noting is that applicants should be interested in local culture", "One point worth noting is that applicants ought to be interested in local culture"),
    P("To sustain this positive trend, communities should improve facilities", "To sustain this positive trend, communities ought to improve facilities"),
    P("To make the most of this trend, communities should support second-hand markets", "To make the most of this trend, communities ought to support second-hand markets"),
    P("To make the most of it, students should set clear priorities and keep some time for rest", "To make the most of it, students ought to set clear priorities and keep some time for rest"),
    P("Colleges can help by offering better guidance on both study and career planning.", "Colleges could help by offering better guidance on both study and career planning."),
    P("To keep the trend going, communities should make green choices simpler and more visible", "To keep the trend going, communities ought to make green choices simpler and more visible"),
    P("To make them work better, schools and workplaces should leave room for exercise and conversation", "To make them work better, schools and workplaces ought to leave room for exercise and conversation"),
    P("As for suggestions, we should bring water and wear comfortable shoes", "As for suggestions, we ought to bring water and wear comfortable shoes"),
    P("Employers can make training easier to access, while individuals should choose courses by what they actually teach.",
      "Employers could make training easier to access, while individuals ought to choose courses by what they actually teach."),
    P("Those who run courses should make them easy to join, while learners should judge a programme by what it really offers.",
      "Those who run courses ought to make them easy to join, while learners ought to judge a programme by what it really offers."),
    P("New modes should grow alongside the old ones, not at their expense.",
      "New modes ought to grow alongside the old ones, not at their expense."),
    P("The authorities should keep essential routes running for those who need them.",
      "The authorities ought to keep essential routes running for those who need them."),
    P("The city should make sure basic lines remain reliable while new services find their place.",
      "The city ought to make sure basic lines remain reliable while new services find their place."),
    P("Universities should teach students to weigh a whole offer, not just the salary line.",
      "Universities ought to teach students to weigh a whole offer, not just the salary line."),
    P("Operators should adjust what they sell to the needs of the people around them.",
      "Operators ought to adjust what they sell to the needs of the people around them."),
    P("The responsible bodies should widen coverage and keep existing provision well maintained.",
      "The responsible bodies ought to widen coverage and keep existing provision well maintained."),
    P("More locations should be equipped, and what is already there should stay unobstructed.",
      "More locations ought to be equipped, and what is already there ought to stay unobstructed."),
    P("Feedback from users should shape later improvements, since it reveals what planners miss.",
      "Feedback from users ought to shape later improvements, since it reveals what planners miss."),
    P("With many people still unreached, courses should stay affordable and easy to join.",
      "With many people still unreached, courses ought to stay affordable and easy to join."),
    P("Qualified teachers should offer hands-on courses, and participants should refresh what they know regularly.",
      "Qualified teachers ought to offer hands-on courses, and participants ought to refresh what they know regularly."),
    P("Skilled instructors should give practical training, while learners revisit their knowledge from time to time.",
      "Skilled instructors ought to give practical training, while learners revisit their knowledge from time to time."),
    P("Employers should offer fair recruitment and room to grow, while returnees put their knowledge to practical use.",
      "Employers ought to offer fair recruitment and room to grow, while returnees put their knowledge to practical use."),
    P("The public sector should improve care and community services, while families offer companionship.",
      "The public sector ought to improve care and community services, while families offer companionship."),
    P("Authorities should strengthen services for the elderly, and families should stay involved in their daily lives.",
      "Authorities ought to strengthen services for the elderly, and families ought to stay involved in their daily lives."),
    P("The figures suggest that firms should sell through both channels rather than choose between them.",
      "The figures suggest that firms ought to sell through both channels rather than choose between them."),
    P("Those who apply should care about local culture, express themselves clearly and cooperate well with others.",
      "Those who apply ought to care about local culture, express themselves clearly and cooperate well with others."),
    P("Those interested should register at the association office no later than November 28.",
      "Those interested ought to register at the association office no later than November 28."),
    P("To further promote this healthy trend, communities should improve facilities and guide beginners.",
      "To further promote this healthy trend, communities ought to improve facilities and guide beginners."),
    P("To keep the trend going, neighbourhoods should make the green option the easy option.",
      "To keep the trend going, neighbourhoods ought to make the green option the easy option."),
    P("To make the most of it, students should decide what matters first and leave room to recharge.",
      "To make the most of it, students ought to decide what matters first and leave room to recharge."),
    P("Colleges can help by giving clearer guidance on study and career planning.",
      "Colleges could help by giving clearer guidance on study and career planning."),
    P("Universities can support this by offering practical advice on study and future careers.",
      "Universities could support this by offering practical advice on study and future careers."),
    P("To make them work better, schools and workplaces should treat rest and conversation as part of the day.",
      "To make them work better, schools and workplaces ought to treat rest and conversation as part of the day."),
    P("Individuals can set realistic goals and stick to a weekly plan, while relevant organizations can provide accessible facilities and training guidance.",
      "Individuals could set realistic goals and stick to a weekly plan, while relevant organizations could provide accessible facilities and training guidance."),
    P("Individuals can set realistic goals and keep a weekly routine, while schools and clubs can open facilities and offer guidance.",
      "Individuals could set realistic goals and keep a weekly routine, while schools and clubs could open facilities and offer guidance."),
    P("Individuals can fix a simple weekly target, while organizations can provide accessible venues and basic training.",
      "Individuals could fix a simple weekly target, while organizations could provide accessible venues and basic training."),
]

# 真源里的 \u2019 是字面转义，JSON/标注里是真昏引号
WT_SRC = [
    P(r"Platforms should design simple, honest services instead of ones that hold users\u2019 attention for as long as possible.",
      r"Platforms ought to design simple, honest services instead of ones that hold users\u2019 attention for as long as possible."),
]
SW_SRC = [
    P("To start with, {{ving}} {{topic}} into practice can help you grasp {{detail}} better.",
      "To start with, {{ving}} {{topic}} into practice could help you grasp {{detail}} better."),
]
# 标注文件停留在上一轮模板版本，顺手对齐到当前模板
MARKS_FIX = [
    P("Media should report on {{topic}} honestly, without exaggerating its benefits or its risks.",
      "Media ought to report on {{topic}} honestly, without exaggerating its benefits or its risks."),
    P("Individuals should choose what fits their own situation rather than follow the crowd.",
      "Individuals ought to choose what fits their own situation rather than follow the crowd."),
    P("Documentaries and short videos can show how {{topic}} works in real life.",
      "Documentaries and short videos could demonstrate how {{topic}} works in real life."),
    P("a real problem with {{topic}}", "a genuine problem with {{topic}}"),
]

TARGETS = [
    ("tools/rebuild_skeleton.py", WT_SRC + [p for p in WT if "Platforms should design" not in p[0]]),
    ("pwa/data/writing_templates.json", WT),
    ("pwa/data/writing_apply.json", WT + APPLY),
    ("pwa/data/writing_apply_marks.json", WT + MARKS_FIX),
    ("tools/small_writing_extra.py", SW_SRC),
    ("pwa/data/small_writing.json", SW),
    ("tools/yati_orig_en.json", YATI),
    ("tools/yati_swaps.py", YSWAP),
]


def main():
    dry = "--dry" in sys.argv
    total = 0
    misses = []
    for rel, pairs in TARGETS:
        path = ROOT / rel
        raw = path.read_bytes()
        text = raw.decode("utf-8")
        print("=== %s ===" % rel)
        changed = 0
        for old, new in pairs:
            n = text.count(old)
            if not n:
                misses.append((rel, old))
                continue
            changed += n
            if not dry:
                text = text.replace(old, new)
        print("  小计 %d 处" % changed)
        total += changed
        if not dry and changed:
            data = text.encode("utf-8")
            assert raw.count(b"\r\n") == data.count(b"\r\n"), (rel, "换行被破坏")
            path.write_bytes(data)
    if misses:
        print("\n⚠ 未命中 %d 条：" % len(misses))
        for rel, old in misses:
            print("  %s | %s" % (rel, old[:78]))
    print("\n总计 %d 处%s" % (total, "（dry-run）" if dry else "（已写盘）"))


if __name__ == "__main__":
    main()
