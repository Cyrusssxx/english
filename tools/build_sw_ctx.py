# -*- coding: utf-8 -*-
"""小作文逐词语境义真源 → pwa/data/sw_ctx.json。
点词优先显示「在本句语境下的意思」，未命中回退离线词典。
两种表：
  CTX  —— 全局语境义（词 → 中文），覆盖全部实词；
  OVERRIDE —— 按句特例（英文句片段 → {词: 义}），用于多义词在不同句子里义项不同。
构建期校验：提取句子库全部实词，CTX 有缺漏即报错，防止新句子没标语境义。
"""
import json, re, io, collections, sys

# 与 _extract_ctx_words.py 同一套停用词：功能词不标语境义
STOP_WORDS_CTX = set(('a an the and or but of to in on at for as by with from into over under about '
    'is are was were be been being am it its this that these those there here their they them we our us '
    'he she his her you your i my me not no nor so than then thus such can could may might must should would will '
    'if when while which who whom what how why where whether also just only very more most much many few several '
    'has have had do does did done one two three all any each every both other another '
    'because although though unless until since before after during through above below up down out off again '
    'yours mine ours hers indeed ever never always often sometimes still even too either neither '
    'per via etc').split())

# ===== 全局语境义（词 → 小作文语境下的中文意思，简洁直译） =====
CTX = {
    # —— 高频（≥3）——
    'worth': '值得（worth noting 值得注意；it is worth 值得）',
    'suggestions': '建议', 'noting': '注意（worth noting 值得注意）', 'point': '点（one point 一点）',
    'hope': '希望', 'writing': '写信', 'practical': '实用的', 'appreciate': '感激；很乐意',
    'forward': '向前（look forward to 期待）', 'invite': '邀请', 'like': '愿意（would like 想要）',
    'share': '分享', 'equally': '同样地', 'finally': '最后', 'importantly': '重要地',
    'make': '使；做', 'please': '请', 'delighted': '很高兴的', 'event': '活动', 'find': '觉得；发现',
    'further': '更多的；进一步的', 'some': '一些', 'time': '时间', 'around': '围绕',
    'details': '细节', 'feel': '感觉', 'happy': '乐意的', 'help': '帮助', 'last': '最后（last but not least）',
    'least': '最不（last but not least 最后但同样重要）', 'life': '生活', 'look': '看（look forward to 期待）',
    'notice': '通知', 'offer': '提供；提出', 'place': '地方（take place 举行）', 'profound': '深深的；极大的',
    'questions': '问题', 'accept': '接受', 'advisable': '明智的；建议的', 'allow': '允许',
    'attention': '关注', 'beyond': '除…之外', 'daily': '日常的', 'doing': '做（by doing so 这样做）',
    'finds': '发现（finds you well 安好）', 'follows': '如下（as follows）', 'given': '考虑到',
    'great': '极大的', 'guidance': '指导', 'interest': '兴趣', 'letter': '信', 'looking': '期待（looking forward to）',
    'made': '使；取得（made progress）', 'main': '主要的', 'mentioned': '提到', 'message': '消息；信',
    'part': '部分（on my part 在我这边）', 'plan': '计划', 'reply': '回复', 'scheduled': '定于',
    'specific': '具体的', 'specifically': '具体地说', 'students': '学生', 'union': '学生会',
    'useful': '有用的', 'value': '重视；价值', 'way': '方式（this way 这样）', 'well': '好（finds you well 安好）',
    # —— 2 次 ——
    'able': '能够', 'accorded': '给予（接待）', 'adjustments': '调整', 'admit': '承认',
    'appreciation': '重视；欣赏', 'behalf': '代表（on behalf of）', 'better': '更好地',
    'closely': '密切地', 'concerned': '相关的', 'contact': '联系', 'customs': '习俗；海关',
    'dear': '亲爱的', 'deeply': '深深地', 'delay': '延误', 'distinguished': '尊贵的；杰出的',
    'due': '由于（due to）', 'easy': '容易的', 'enjoy': '享受；喜欢', 'especially': '尤其',
    'everyone': '每个人', 'feature': '以…为特色；特色', 'features': '特色（动词：以…为特色）',
    'feedback': '反馈', 'follow': '遵循；听从', 'free': '随意的（feel free 尽管）', 'full': '充分的',
    'generous': '慷慨的', 'genuinely': '真正地', 'gives': '给（gives me pleasure）', 'glad': '高兴的',
    'going': '将要（be going to）', 'greatly': '极大地', 'habit': '习惯', 'hear': '听说；听到',
    'high': '高的（high time 该…的时候）', 'highlighting': '凸显', 'highly': '高度地；强烈地',
    'hold': '举办', 'home': '家（feel at home 宾至如归）', 'immensely': '极大地', 'improve': '提高；改善',
    'introduce': '介绍', 'inviting': '邀请；征集', 'join': '参加', 'li': '李（落款姓名）',
    'love': '热爱', 'measures': '措施', 'meeting': '会面；会议', 'ming': '明（落款姓名）',
    'moved': '感动的', 'otherwise': '否则', 'oversight': '疏忽', 'participants': '参与者',
    'participate': '参加', 'participation': '参与', 'particular': '特别的（in particular 尤其）',
    'people': '人们', 'pleasure': '荣幸；高兴', 'primarily': '主要地', 'primary': '主要的',
    'progress': '进步', 'properly': '妥善地', 'prove': '证明；证明是', "public's": '公众的',
    'reason': '原因', 'reasons': '原因', 'reception': '接待', 'recommend': '推荐',
    'reflects': '反映', 'regard': '关于（with regard to）', 'regarding': '关于', 'regularly': '定期地',
    'remember': '记得', 'requested': '被要求', 'response': '回复', 'schedule': '日程',
    'showcase': '展示', 'sincere': '诚挚的', 'sincerely': '诚挚地（落款）', 'stay': '逗留',
    "students'": '学生们的', 'suit': '适合', 'sure': '确定的；确信', 'take': '参加；采取',
    'tell': '告诉', 'thank': '感谢', 'themed': '以…为主题', 'thereby': '从而', 'thoughts': '想法',
    'undoubtedly': '毫无疑问地', 'use': '使用；用处', 'warm': '热情的',
    # —— 1 次（A-C）——
    'abide': '遵守（abide by）', 'accountability': '责任', 'achievement': '成就', 'across': '（come across 看到）',
    'action': '行动', 'activities': '活动', 'activity': '活动', 'adapt': '适应', 'adaptations': '改编',
    'advised': '被建议（you are advised to 建议你）', 'afraid': '恐怕；担心', 'agenda': '议程',
    'aiming': '旨在', 'align': '一致（align with 与…契合）', 'announcement': '通知；公告',
    'answering': '回答', 'apologies': '歉意', 'apology': '道歉', 'appeared': '出现',
    'application': '申请；报名', 'arrange': '安排', 'arranged': '安排好', 'arrangements': '安排',
    'arrived': '到货；到达', 'ask': '询问', 'aspects': '方面', 'assistance': '帮助',
    'assisting': '协助', 'attend': '参加', 'available': '有空的；可参与', 'based': '基于（be based on）',
    'bears': '展现； bearing（bear testimony to 证明）', 'beauty': '美', 'become': '成为',
    'becomes': '变得', 'beneficial': '有益的', 'benefits': '益处', 'breakthrough': '突破',
    'broaden': '拓宽', 'brought': '带来', 'caliber': '水准；水平', 'came': '来（come across）',
    'camp': '营地；夏令营', 'candidate': '人选；候选', 'captured': '捕捉到', 'careful': '细致的',
    'carefully': '仔细地', 'catch': '赶上（catch up 叙旧）', 'center': '围绕（center around）',
    'chance': '机会', 'change': '变化', 'china': '中国', 'chinese': '中国的', 'clear': '清楚的',
    'company': '陪伴', 'compelling': '引人信服的；显著的', 'complaint': '投诉', 'complications': '复杂情况；意外',
    'concept': '概念', 'concerns': '关于；涉及', 'conclude': '总结', 'congratulations': '祝贺',
    'contributed': '促成；导致', 'convenient': '方便的', 'core': '核心的', 'craftspeople': '手艺人',
    'critical': '至关重要的', 'customs': '习俗',
    # —— 1 次（D-L）——
    'days': '天', 'decided': '决定', 'decision': '决定', 'decorations': '装饰', 'dedication': '投入；付出',
    'defects': '问题；缺陷', 'delicate': '细腻的', 'designated': '指定为', 'designed': '为…而设',
    'detail': '细节', 'dialogue': '对白', 'difference': '不同（make a difference 有所作为）',
    'disappointment': '失望', 'discuss': '讨论', 'distinctive': '独特的', 'duties': '职责',
    'eager': '渴望的', 'efficiency': '效率', 'emotional': '情感的', 'empowering': '使能够',
    'enable': '使能够', 'encompasses': '涵盖', 'endeavors': '努力；事业', 'english': '英语',
    'enrich': '丰富；增色', 'ensuring': '确保', 'establishing': '建立；养成', 'example': '例子',
    'excellence': '优秀；卓越', 'excellent': '极好的', 'exceptional': '出众的', 'exhibited': '展现出',
    'expected': '被期待；须', 'experience': '经历；经验', 'explain': '解释', 'express': '表达',
    'expressive': '富有表现力的', 'extend': '致以；给予', 'extended': '给予（帮助）', 'extent': '程度',
    'face': '面对', 'facts': '事实', 'failed': '未能', 'familiarity': '熟悉', 'family': '家庭',
    'far': '远（as far as 就…而言）', 'favourite': '最喜欢的', 'fellow': '同伴（fellow students 同学们）',
    'field': '领域', 'final': '最后的', 'following': '以下的', 'formal': '正式的',
    'friday': '星期五', 'fullest': '最充分（to the fullest 充分地）', 'function': '运转；运作',
    'gain': '获得；收获', 'genuine': '真挚的', 'get': '变得；养成（get into the habit）', 'good': '好的',
    'gracious': '亲切的；和蔼的', 'gradually': '逐渐地', 'gratitude': '感激', 'group': '小组',
    'guiding': '引导', 'hands': '手（join hands 携手）', 'happened': '发生', 'having': '（having given 考虑到）',
    'helpful': '有帮助的', 'helps': '有助于', "i'd": '我愿意（I would）', 'ideal': '理想的',
    'ideas': '想法；理念', 'immediate': '立即的', 'importance': '重要性', 'important': '重要的',
    'impressed': '印象深刻的', 'impressive': '令人印象深刻的', 'include': '包括', 'inconvenience': '不便',
    'increasingly': '日益', 'indispensable': '不可或缺的', 'inform': '通知', 'information': '信息',
    'inquiry': '询问', 'inspired': '启发；激发', 'inspiring': '鼓舞人心的', 'intend': '打算',
    'interactive': '互动的', 'invaluable': '极其宝贵的', 'involves': '涉及；包括', 'issue': '发布',
    'judges': '评委', 'kindly': '请（kindly requested 烦请）', 'know': '知道',
    # —— 1 次（L-R）——
    'large': '大的（to a large extent 在很大程度上）', 'learn': '得知；学习', "let's": '让我们',
    'lifestyle': '生活方式', 'light': '光线（in light of 鉴于）', 'lively': '生动的', 'local': '当地的',
    'lodge': '提出（lodge a complaint 投诉）', 'long': '长（in the long run 长远）', 'lot': '许多（a lot 很多）',
    'loyalty': '忠诚', 'mainly': '主要地', 'maintain': '保持', 'matter': '事情', 'mean': '意味着',
    'meet': '见面；满足', 'moments': '时刻', 'narrative': '叙述；作品', 'needs': '需求', 'next': '下一个',
    'nuance': '细微差别', 'observation': '观察', 'official': '正式的', 'opinion': '看法',
    'opportunity': '机会', 'option': '选择', 'order': '为了（in order to）', 'orderly': '有序的',
    'ordinary': '平凡的', "other's": '彼此的', 'outlined': '概述的', 'outstanding': '出色的',
    'overarching': '总体的', 'own': '自己的', 'paper-cut': '剪纸', 'partly': '部分地',
    'pass': '传递（pass on 转告）', 'patience': '耐心', 'patient': '耐心的', 'pay': '付出（pay attention 关注）',
    'performances': '表演', 'perhaps': '也许', 'perseverance': '毅力', 'perspective': '角度',
    'planned': '计划的', 'planning': '计划', 'play': '戏剧', 'popularity': '普及；流行',
    'positive': '积极的', 'possible': '可能的', 'practice': '实践（into practice 付诸实践）',
    'precious': '宝贵的', 'precisely': '恰恰；正是', 'preference': '优先', 'presence': '出席；到场',
    'present': '出席的（be present 到场）', 'probably': '可能', 'proceeds': '进行',
    'professional': '专业的', 'proficient': '熟练的', 'promote': '推动', 'prompt': '促使',
    'propel': '推动；激励', 'provide': '提供', 'punctually': '准时地', 'purchased': '购买',
    'reaching': '达成（reach a decision）', 'read': '阅读', 'receive': '收到', 'recent': '最近的',
    'recently': '最近', 'recommendations': '建议', 'recommended': '被推荐（it is recommended that 建议）',
    'rediscover': '重新发现', 'reflect': '反映', 'reflecting': '反映', 'reflective': '反思的；思考的',
    'refund': '退款', 'regret': '遗憾', 'regular': '定期的', 'related': '相关的', 'relevant': '相关的',
    'render': '使成为', 'replacement': '更换；换货', 'represents': '代表', 'reschedule': '改期',
    'rests': '在于（rests with me 责任在我）', 'result': '结果', 'rich': '丰富的', 'run': '（in the long run 长远）',
    # —— 1 次（S-Z）——
    'say': '说（if I may say so 容我说）', 'scenes': '场景', 'school': '学校', 'seeing': '见到',
    'serve': '担任', 'session': '环节', 'severe': '严重的', 'situation': '情况',
    'smoothly': '顺利地', 'sparing': '抽出（spare time）', 'start': '开始（to start with 首先）',
    'steady': '稳步的', 'stems': '源于（stem from）', 'store': '商店', 'story': '故事',
    'strictly': '严格地', 'striving': '努力', 'student': '学生', 'subsequent': '随后的',
    'substantial': '可观的；实实在在的', 'success': '成功', 'suggest': '建议', 'supposed': '应该（be supposed to）',
    'surely': '必定', 'sustained': '持续的', 'taken': '（taken together 总的来说）', 'teachers': '老师',
    'testimony': '证明（bear testimony to）', 'theme': '主题', 'therefore': '因此', 'thought': '思考',
    'thoughtful': '体贴的；悉心的', 'throughout': '自始至终', 'together': '一起', 'took': '采取（took action）',
    'touching': '感人的', 'toward': '朝向', 'triumph': '成功；胜利', 'trouble': '麻烦',
    'truly': '真正地', 'try': '尽量', 'unable': '无法的', 'understand': '理解',
    'unfailing': '始终如一的', 'unforeseen': '未预见的', 'unity': '团结', 'university': '大学',
    'used': '被使用', 'usually': '通常', 'views': '看法', 'visitors': '参观者',
    'warmest': '最热烈的', 'warrant': '值得；需要', 'welcome': '欢迎', 'well-earned': '当之无愧的',
    'well-known': '著名的', 'widely': '广泛地', 'wise': '明智的', 'without': '没有',
    'work': '作品；奏效（work for you 适合你）', 'works': '作品', 'write': '写', 'yield': '带来；产生',
}

# ===== 按句特例：key=英文句唯一片段（含 {{}}），value={词: 该句义} =====
OVERRIDE = {}

def build():
    SW = json.load(io.open('pwa/data/small_writing.json', encoding='utf-8'))
    WORD = re.compile(r"[A-Za-z][A-Za-z'’-]*")
    def words(s):
        s = re.sub(r'\{\{[^{}]*\}\}', ' ', s or '')
        return set(m.group(0).lower() for m in WORD.finditer(s)
                   if m.group(0).lower() not in STOP_WORDS_CTX and len(m.group(0)) > 1)
    allw = set()
    sents = []
    for c in SW.get('func_cards', []):
        for s in [c.get('skeleton')] + c.get('skeletons', []) + c.get('pool', []):
            if s and s.get('en'):
                sents.append(s['en']); allw |= words(s['en'])
    for b in SW.get('banks', []):
        for it in b.get('items', []):
            if it.get('en'):
                sents.append(it['en']); allw |= words(it['en'])

    miss = sorted(w for w in allw if w not in CTX)
    if miss:
        print('!! CTX 缺 %d 词: %s' % (len(miss), ', '.join(miss)))
        sys.exit(1)
    # 校验 override 的词都在 CTX 或本句出现过
    for frag, od in OVERRIDE.items():
        hit = [s for s in sents if frag in s]
        if not hit:
            print('!! OVERRIDE 片段未命中任何句子: ' + frag); sys.exit(1)
        sw = words(hit[0])
        for w in od:
            if w not in sw:
                print('!! OVERRIDE 词不在该句: %s / %s' % (frag, w)); sys.exit(1)

    data = {'meta': {'note': '小作文逐词语境义：CTX 全局 + OVERRIDE 按句', 'words': len(CTX)},
            'ctx': CTX, 'override': OVERRIDE}
    io.open('pwa/data/sw_ctx.json', 'w', encoding='utf-8').write(
        json.dumps(data, ensure_ascii=False, indent=1))
    print('OK sw_ctx.json: %d 词 / %d 按句特例 / %d 句' % (len(CTX), len(OVERRIDE), len(sents)))

if __name__ == '__main__':
    build()
