/* 小作文（英语二 A 节 · 应用文）功能句库
   数据：pwa/data/small_writing.json（tools/build_small_writing.py 生成）
   两种视图：按段落（第一/二/三段） · 按信件类型（建议/邀请/道歉/祝贺/介绍/通知）
   正文可划词高亮 + 行批注（浮条交互，模块与作文页同源，见文件末尾） */
let SW = null;                 // 数据
let SW_CTX = null;             // 逐词语境义词表（data/sw_ctx.json）：点词优先显示在此
let swView = 'type';           // type（动线，默认） | theme（功能主题） | part（按段落检索）
const SW_VIEW_KEY = 'sw_view_v1';

function swEsc(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
}

/* ==================== {{topic}} 点选替换（2026-12-02） ====================
   小作文模板里 {{topic}} 是全篇共用的主题槽位：点芯片挑一个具体主题词，
   选中后整页嵌入（英文句填英文、中文句填中文），复制整封也带填好的词。
   候选词真源：tools/build_writing_words.py 的 lettertopic 组 → data/writing_words.json。
   与点句翻译/查词/划词互不抢事件：选词卡在 document 捕获阶段拦 click。 */
const SW_TOPIC_KEY = 'sw_topic_v1';
const SW_FILL_KEY = 'sw_fills_v1';
let swTopic = null;          // { en, cn }，null = 保留 {{topic}} 模板
let swFills = {};            // 其它占位符：{ token: { en, cn } }，全篇按 token 统一替换
let swTopicWords = null;     // lettertopic 组候选词
let swFillPop = null, swFillAnchor = null;
let swFillToken = 'topic';

function swFillLoadState() {
    try {
        const raw = JSON.parse(localStorage.getItem(SW_TOPIC_KEY) || 'null');
        swTopic = (raw && typeof raw.en === 'string' && raw.en.trim())
            ? { en: raw.en.trim(), cn: String(raw.cn || raw.en).trim() } : null;
    } catch (e) { swTopic = null; }
    try {
        const raw = JSON.parse(localStorage.getItem(SW_FILL_KEY) || '{}');
        swFills = (raw && typeof raw === 'object' && !Array.isArray(raw)) ? raw : {};
    } catch (e) { swFills = {}; }
}
swFillLoadState();

/** 中文译文里嵌中文主题词，英文句嵌英文；整段有汉字即判中文 */
function swTopicIsCn(s) { return /[\u4e00-\u9fff]/.test(String(s || '')); }

/** 占位符芯片：所有 {{token}} 都可点替换。
   显示优先级：用户选过的词 > 本句默认词(def) > 全局默认词 > {{token}}。
   is-default 只标「自动填的默认词」，颜色弱于用户填的 is-filled；仍可点换。 */
function swChip(tok, cn, defs) {
    const own = tok === 'topic' ? swTopic : swFills[tok];
    const def = (defs && defs[tok]) || null;
    const isOwn = !!(own && String(own.en || '').trim());
    const isDef = !isOwn && !!(def && String(def.en || '').trim());
    const v = isOwn ? own : (isDef ? def : null);
    const cls = 'sw-ph sw-fill-ph' + (tok === 'topic' ? ' sw-topic-ph' : '')
        + (isOwn ? ' is-filled' : (isDef ? ' is-default' : ''));
    const label = v ? (cn ? (v.cn || v.en) : v.en) : '{{' + tok + '}}';
    const title = isOwn
        ? '当前：' + v.en + (v.cn ? '（' + v.cn + '）' : '') + ' · 点击更换或恢复 {{' + tok + '}}'
        : (isDef ? '默认：' + v.en + (v.cn ? '（' + v.cn + '）' : '') + ' · 点击换成自己的词或恢复 {{' + tok + '}}'
                 : '点这里填 {{' + tok + '}}');
    return '<span class="' + cls + '" data-sw-token="' + swEsc(tok) + '"'
        + (tok === 'topic' ? ' data-sw-topic="1"' : '')
        + (isDef ? ' data-sw-def-en="' + swEsc(v.en) + '" data-sw-def-cn="' + swEsc(v.cn || '') + '"' : '')
        + ' title="' + swEsc(title) + '">' + swEsc(label) + '</span>';
}

/** 先把 {{token}} 抽出来做成占位符芯片，再转义其余文本。
   defs 传逐句默认词（s.def）或全局默认词（SW.func_defaults）；不传就保持旧行为（空槽）。 */
function swPh(s, defs) {
    const str = String(s == null ? '' : s);
    const cn = swTopicIsCn(str);
    return str.split(/(\{\{[^}]+\}\})/g).map(seg => {
        const m = /^\{\{([^}]+)\}\}$/.exec(seg);
        return m ? swChip(m[1], cn, defs) : swEsc(seg);
    }).join('');
}

/** 功能句卡专用：本句 def 优先，其余 token 用全局默认词；英文句同时带逐词点译 */
function swFuncPh(s, defs) {
    const all = Object.assign({}, (SW && SW.func_defaults) || {}, defs || {});
    return swRichPh(s, all);
}

/** 普通词可点：词组(.kw) 之外的英文词拆成 .sw-w，点开优先显示语境义词表 SW_CTX，未命中回退词典。
    占位符/数字时间不拆（拆了会拿到查不到的 token）。传入 defs 时占位符照旧是替换芯片。 */
const SW_WORD_STOP = new Set(('a an the and or but of to in on at for as by with from into over under about '
    + 'is are was were be been being am it its this that these those there here their they them we our us '
    + 'he she his her you your i my me not no nor so than then thus such can could may might must should would will '
    + 'if when while which who whom what how why where whether also just only very more most much many few several '
    + 'has have had do does did done one two three all any each every both other another').split(' '));
function swCtxWords(str) {
    const out = [];
    let last = 0, m;
    const W = /[A-Za-z][A-Za-z'’-]*/g;
    while ((m = W.exec(str)) !== null) {
        out.push(swEsc(str.slice(last, m.index)));
        const low = m[0].toLowerCase();
        const cx = SW_CTX && SW_CTX[low];
        const attr = cx ? ' data-cx="' + swEsc(cx) + '"' : '';
        out.push(SW_WORD_STOP.has(low) ? swEsc(m[0])
            : '<span class="sw-w" data-w="' + swEsc(low) + '"' + attr + '>' + swEsc(m[0]) + '</span>');
        last = m.index + m[0].length;
    }
    out.push(swEsc(str.slice(last)));
    return out.join('');
}
/* 第二段衔接词可替换（2026-12-05）：默认口径不动，悬停/点击看同档换法。
   短语级而非整句：正文仍是原来的衔接词，气泡只列候选衔接词 + 中文直译，
   替换时连同后半句一起念即可；点单个词仍是查译（swWBind 捕获阶段优先）。 */
/* 讲义三处候选（2026-12-05，27 强化讲义 p7–p22）：默认正文不动，悬停看讲义原句。 */
const SW_HANDOUT_IDENTITY = [
    { en: "I, as the chairman of the Students' Union, am planning to...", cn: '作为学生会主席，我打算……（讲义·主席身份）' },
    { en: "On behalf of the Students' Union, I am writing to...", cn: '我代表学生会写信……（讲义·代表身份）' },
    { en: "I, on behalf of the Students' Union, am writing for the purpose of...", cn: '我代表学生会写信目的是……（讲义·正式版）' }
];
const SW_HANDOUT_THREE = [
    { en: 'In the first place, ... What is more, ... Finally, ...', cn: '讲义原版三点框架（简单衔接词，仅作参考）' },
    { en: 'One point worth noting is that ... Equally importantly, ... Finally, ...', cn: '用你库里高级衔接词重写的三点框架（推荐）' }
];

const SW_LINKER_ALTS = {
    'One point worth noting is that': { tag: '第一点 · 换说法', tips: 'As for 已引出安排，这里换成直接切入的说法；接原句后半段', alts: [
        { en: 'In the first place,', cn: '首先，……（讲义三点框架原句，直接切入）' },
        { en: 'First of all,', cn: '首先，……（3 词，最直白）' },
        { en: 'The first point is that', cn: '第一点是，……（名词化，接从句）' },
        { en: 'To start with,', cn: '首先，……（2 词，好写）' },
        { en: 'For one thing,', cn: '一方面，……（和 For another 呼应）' }
    ] },
    'Equally importantly,': { tag: '第二点 · 换说法', tips: '递进衔接；和 Beyond that 同档', alts: [
        { en: 'Beyond that,', cn: '除此之外，……' },
        { en: 'In particular,', cn: '具体而言，……' },
        { en: 'What is more,', cn: '而且，……' },
        { en: 'Moreover,', cn: '此外，……' }
    ] },
    'Beyond that,': { tag: '第二点 · 换说法', tips: '递进衔接；和 Equally importantly 同档', alts: [
        { en: 'Equally importantly,', cn: '同样重要的是，……' },
        { en: 'In particular,', cn: '具体而言，……' },
        { en: 'Moreover,', cn: '此外，……' }
    ] },
    'In particular,': { tag: '细化 · 换说法', tips: '细化衔接，换着用避免撞句', alts: [
        { en: 'Equally importantly,', cn: '同样重要的是，……' },
        { en: 'Beyond that,', cn: '除此之外，……' },
        { en: 'More specifically,', cn: '更具体地说，……' }
    ] },
    'Finally,': { tag: '收尾 · 换说法', tips: '最后一点；别和前面衔接词重复', alts: [
        { en: 'In the end,', cn: '最后，……' },
        { en: 'Above all,', cn: '最重要的是，……' },
        { en: 'To conclude,', cn: '总之，……' }
    ] },
    /* 讲义缺口（2026-12-05）：27 强化讲义 p7–p22 的三类写法，默认正文不动，悬停看讲义原句。
       锚点必须落在不含 {{}} 的片段里——swRichPh 先把占位符切成芯片，含槽位的整句匹配不到。 */
    'Feel free to contact me if you have any further questions.': { tag: '联系方式 · 讲义写法', tips: '讲义给的 3 种具体写法；按题目要求挑一个，电话/邮箱自己换', alts: [
        { en: 'If you are interested in this activity, please contact us no later than this Friday.', cn: '若想参加本次活动，请在本周五前联系我们。（讲义·截止时间）' },
        { en: 'Please call 12345 or send your application to 123@qq.com.', cn: '请致电 12345，或将申请材料发至 123@qq.com。（讲义·电话+邮箱）' },
        { en: 'Please contact me via 12345@sina.com when you have made your decision.', cn: '决定后请通过 12345@sina.com 联系我。（讲义范文·邮箱）' }
    ] },
    'In this letter, I would like to introduce': { tag: '身份 / 来意 · 讲义写法', tips: '讲义给的学生会身份开头；替换整个来意句，后面接具体事项', alts: SW_HANDOUT_IDENTITY },
    'It gives me great pleasure to invite you': { tag: '身份 / 来意 · 讲义写法', tips: '讲义给的学生会身份开头；替换整个来意句，后面接具体事项', alts: SW_HANDOUT_IDENTITY },
    'In order to further promote': { tag: '身份 / 来意 · 讲义写法', tips: '讲义给的学生会身份开头；替换整个来意句，后面接具体事项', alts: SW_HANDOUT_IDENTITY },
    'I am writing to share with you': { tag: '身份 / 来意 · 讲义写法', tips: '讲义给的学生会身份开头；替换整个来意句，后面接具体事项', alts: SW_HANDOUT_IDENTITY },
    'I would like to offer': { tag: '身份 / 来意 · 讲义写法', tips: '讲义给的学生会身份开头；替换整个来意句，后面接具体事项', alts: SW_HANDOUT_IDENTITY },
    'I am writing to express': { tag: '身份 / 来意 · 讲义写法', tips: '讲义给的学生会身份开头；替换整个来意句，后面接具体事项', alts: SW_HANDOUT_IDENTITY },
    'are as follows': { tag: '第二段 · 讲义三点要求', tips: '讲义要求第二段写满 3 点；默认 2 点够用，想冲高分照此补第 3 点', alts: SW_HANDOUT_THREE },
    'warrant your attention': { tag: '第二段 · 讲义三点要求', tips: '讲义要求第二段写满 3 点；默认 2 点够用，想冲高分照此补第 3 点', alts: SW_HANDOUT_THREE }
};
const SW_LINKER_KEYS = Object.keys(SW_LINKER_ALTS).sort((a, b) => b.length - a.length);
const SW_LINKER_RE = new RegExp('(' + SW_LINKER_KEYS.map(k => k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')', 'g');
/** 衔接词短语本体：不走词组卡，只拆逐词点译，避免 hover 时词组卡抢气泡 */
function swLinkerWordHtml(k) { return swCtxWords(k); }

/** 英文富文本：占位符 → 衔接词可替换 → .kw 词组 → 普通词 .sw-w → 点句翻译。中文句不用它。 */
function swRichSegBase(seg) {
    if (typeof kwMarkText === 'function' && typeof KW_BY_KEY !== 'undefined' && KW_BY_KEY && KW_BY_KEY.size) {
        return kwMarkText(seg, swCtxWords);
    }
    return swCtxWords(seg);
}
function swRichSeg(seg) {
    SW_LINKER_RE.lastIndex = 0;
    let out = '', last = 0, m;
    while ((m = SW_LINKER_RE.exec(seg)) !== null) {
        const k = m[1], cfg = SW_LINKER_ALTS[k];
        if (!cfg) continue;
        out += swRichSegBase(seg.slice(last, m.index));
        const data = swEsc(JSON.stringify({ tag: cfg.tag, tips: cfg.tips, orig: k, alts: cfg.alts }));
        out += '<span class="wr-swap sw-linker" data-swap="' + data + '">' + swLinkerWordHtml(k) + '</span>';
        last = m.index + k.length;
    }
    return out + swRichSegBase(seg.slice(last));
}
function swRichPh(s, defs) {
    const str = String(s == null ? '' : s);
    const cn = swTopicIsCn(str);
    if (cn) return swPh(s, defs);   // 中文句：占位符成芯片，不拆词
    return str.split(/(\{\{[^}]+\}\})/g).map(seg => {
        const m = /^\{\{([^}]+)\}\}$/.exec(seg);
        return m ? swChip(m[1], false, defs) : swRichSeg(seg);
    }).join('');
}
/** 重点短语版（旧名保留兼容）：现在也带逐词点译 */
function swKwPh(s) { return swRichPh(s); }

/* ---------- 逐词点译：优先语境义(data-cx)，未命中查离线词典 ---------- */
let SW_WPOP = null;
function swWClose() {
    if (SW_WPOP) { SW_WPOP.remove(); SW_WPOP = null; }
    document.querySelectorAll('.sw-w.on').forEach(el => el.classList.remove('on'));
}
function swWOpen(el) {
    const word = el.getAttribute('data-w') || '';
    const cx = el.getAttribute('data-cx') || '';
    const entry = cx ? null : ((typeof dictLookup === 'function') ? dictLookup(word) : null);
    if (typeof wrCancelPopTimers === 'function') wrCancelPopTimers();
    if (typeof wrCloseUpgPop === 'function') wrCloseUpgPop();
    if (typeof wrSwClose === 'function') wrSwClose();
    if (typeof wrTopicClose === 'function') wrTopicClose();
    if (typeof kwClose === 'function') kwClose();
    if (typeof ytWClose === 'function') ytWClose();
    swWClose();
    const pop = document.createElement('div');
    pop.className = 'word-pop kw-pop sw-wpop';
    pop.innerHTML = '<span class="wp-word">' + swEsc(el.textContent) + '</span>'
        + (entry ? '<span class="wp-phonetic">' + swEsc(entry.p || '') + '</span>' : '')
        + '<div class="wp-meaning">' + swEsc(cx || (entry ? entry.t : '（常用词，离线词典只收难词）')) + '</div>'
        + (cx ? '<div class="sw-wpop-tag">语境义 · 本句</div>' : (entry && typeof freqBadge === 'function' ? freqBadge(word) : ''));
    document.body.appendChild(pop);
    SW_WPOP = pop;
    el.classList.add('on');
    if (typeof popNear === 'function') popNear(el, pop, 7);
}
function swWBind() {
    if (document.body.dataset.swWBound === '1') return;
    document.body.dataset.swWBound = '1';
    document.addEventListener('click', e => {
        if (!e.target || !e.target.closest) return;
        const el = e.target.closest('.sw-w');
        if (el) {
            e.preventDefault();
            e.stopPropagation();   // 捕获阶段拦住，别冒泡给点句翻译/划词
            swWOpen(el);
            return;
        }
        if (SW_WPOP && !(e.target.closest && e.target.closest('.sw-wpop'))) swWClose();
    }, true);
    document.addEventListener('keydown', e => { if (e.key === 'Escape') swWClose(); });
    window.addEventListener('resize', swWClose, { passive: true });
    document.addEventListener('scroll', e => {
        if (e.target && e.target.closest && e.target.closest('.word-pop')) return;
        swWClose();
    }, { capture: true, passive: true });
}

/* ---------- 占位符选词卡（topic 与其它 token 通用，2026-12-02） ---------- */

/** 其它 token 的候选填法：每个 2~3 条，少而准；不在表里的 token 只给「自己写」 */
const SW_FILL_WORDS = {
    // 意图候选词（备用）：原「万能意图句」已换成用户指定的万能句，此表留作 {{intent}} 占位符的填词备选
    intent: [
        { en: 'express my gratitude for your kind assistance', cn: '对你的热情帮助表示感谢' },
        { en: 'reply to your email about the plan', cn: '回复你关于该计划的邮件' },
        { en: 'offer some practical suggestions on the project', cn: '就该项目提出几点实用建议' },
        { en: 'inform you of the relevant details', cn: '告知你相关事宜' },
        { en: 'invite you to join our activity', cn: '邀请你参加我们的活动' },
        { en: 'recommend this book to you', cn: '向你推荐这本书' },
        { en: 'inquire about the detailed arrangements', cn: '询问具体安排' },
        { en: 'congratulate you on your remarkable achievement', cn: '祝贺你取得的优异成绩' },
        { en: 'apologize for the trouble I have caused', cn: '为我造成的麻烦道歉' },
        { en: 'lodge a formal complaint about the poor service', cn: '就糟糕的服务提出正式投诉' },
        { en: 'clarify some misunderstandings about the policy', cn: '澄清关于该政策的一些误解' },
        { en: 'call on everyone to protect the environment', cn: '号召大家保护环境' },
    ],
    task: [
        { en: 'take an online course', cn: '参加在线课程' },
        { en: 'practise regularly', cn: '定期练习' },
        { en: 'seek professional guidance', cn: '寻求专业指导' },
    ],
    goal: [
        { en: 'improve your translation skills', cn: '提高翻译能力' },
        { en: 'make steady progress', cn: '稳步进步' },
        { en: 'build up your confidence', cn: '建立信心' },
    ],
    activity: [
        { en: 'the English speech contest', cn: '英语演讲比赛' },
        { en: 'the charity sale', cn: '义卖活动' },
        { en: 'the book donation drive', cn: '图书捐赠活动' },
    ],
    action: [
        { en: 'practise every day', cn: '每天练习' },
        { en: 'ask for feedback', cn: '寻求反馈' },
    ],
    prep: [
        { en: 'learning about the basics', cn: '了解基础知识' },
        { en: 'making a simple plan', cn: '制定简单计划' },
    ],
    result: [
        { en: 'make a wiser choice', cn: '做出更明智的选择' },
        { en: 'avoid common mistakes', cn: '避免常见错误' },
    ],
    reason: [
        { en: 'a heavy workload', cn: '学业负担重' },
        { en: 'a lack of practice', cn: '缺乏练习' },
    ],
    benefit: [
        { en: 'build up your confidence', cn: '建立信心' },
        { en: 'save a lot of time', cn: '节省大量时间' },
    ],
    noun: [
        { en: 'regular practice', cn: '定期练习' },
        { en: 'a clear plan', cn: '清晰的计划' },
    ],
    audience: [
        { en: 'students', cn: '学生' },
        { en: 'beginners', cn: '初学者' },
    ],
    person: [
        { en: 'the university', cn: '学校' },
        { en: 'your teacher', cn: '你的老师' },
    ],
    verb: [
        { en: 'offer more practical courses', cn: '开设更多实用课程' },
        { en: 'give more feedback', cn: '提供更多反馈' },
    ],
    bad_result: [
        { en: 'you may lose motivation', cn: '你可能失去动力' },
        { en: 'you may fall behind', cn: '你可能落后' },
    ],
    purpose: [
        { en: 'ask for advice', cn: '征求意见' },
        { en: 'share some practical suggestions', cn: '分享几条实用建议' },
    ],
    point1: [
        { en: 'regular practice is the key', cn: '定期练习是关键' },
        { en: 'a clear plan comes first', cn: '先要有清晰的计划' },
    ],
    point2: [
        { en: 'feedback can speed up your progress', cn: '反馈能加快进步' },
        { en: 'small steps add up', cn: '小步骤累积起来很有效' },
    ],
    expect: [
        { en: 'reply to me', cn: '给我回信' },
        { en: 'let me know your decision', cn: '告诉我你的决定' },
    ],
    deadline: [
        { en: 'this Friday', cn: '本周五' },
        { en: 'the end of this month', cn: '本月底' },
    ],
};

/** fetch 失败时也能 lazily 重试；词表为空仍可用「自己写」 */
function swTopicEnsureWords() {
    if (swTopicWords) return Promise.resolve(swTopicWords);
    return fetch('data/writing_words.json', { cache: 'no-cache' })
        .then(r => r.json()).then(d => {
            const g = (d.groups || []).find(x => x.id === 'lettertopic');
            const seen = Object.create(null);
            swTopicWords = ((g && g.items) || []).map(x => ({
                en: String(x.en || ''), cn: String(x.cn || ''), sub: String(x.sub || '')
            })).filter(w => {
                const k = w.en.trim().toLowerCase();
                if (!k || seen[k]) return false;
                seen[k] = 1;
                return true;
            });
            return swTopicWords;
        }).catch(() => { swTopicWords = []; return swTopicWords; });
}

/** 按 token 取候选，统一按 en 小写去重（topic 走外部词表） */
function swFillWords(tok) {
    if (tok === 'topic') return swTopicEnsureWords();
    const seen = Object.create(null), out = [];
    (SW_FILL_WORDS[tok] || []).forEach(w => {
        const k = String(w.en || '').trim().toLowerCase();
        if (!k || seen[k]) return;
        seen[k] = 1;
        out.push({ en: String(w.en).trim(), cn: String(w.cn || w.en).trim(), sub: '常用填法' });
    });
    return Promise.resolve(out);
}

function swFillClose() {
    if (swFillPop) { swFillPop.remove(); swFillPop = null; swFillAnchor = null; }
}
function swTopicClose() { swFillClose(); }

function swFillValue(tok) { return tok === 'topic' ? swTopic : swFills[tok]; }

/** 当前整信类型的逐信默认词：topic_def（话题）+ defs（本型语境专属词，如 invite 的 gain）。
    用于渲染/复制时把占位符填成贴合本型的词；未列出的 token 仍由 swFuncPh 走全局默认。
    只作兜底：用户点芯片选过的词（swTopic/swFills）始终优先。 */
function swLetterDefs() {
    const L = SW && SW.letters && SW.letters[swType];
    if (!L) return null;
    const out = Object.assign({}, L.defs || {});
    if (L.topic_def) out.topic = L.topic_def;
    return Object.keys(out).length ? out : null;
}

/** 复制时把占位符嵌进去（英文填 en）：用户选词 > 逐信默认词 > 全局默认词 > 保留 {{token}}。
    2026-12-11：整信正文已默认填词，复制必须和屏幕所见一致，不能又变回空槽。 */
function swFillText(s, defs) {
    if (!s) return s;
    const own = defs || {};
    return String(s).replace(/\{\{([^}]+)\}\}/g, (m, tok) => {
        const v = swFillValue(tok);
        if (v && String(v.en || '').trim()) return String(v.en).trim();
        const def = own[tok] || (SW && SW.func_defaults && SW.func_defaults[tok]);
        return (def && String(def.en || '').trim()) ? String(def.en).trim() : m;
    });
}
function swTopicFillText(s, defs) { return swFillText(s, defs); }

/** 填好主题词后重渲染所有用到占位符芯片的区域；高亮按主题词分桶，避免字符偏移错位 */
function swTopicSyncBtn() {
    const b = document.getElementById('swTopicBtn');
    if (b) b.textContent = swTopic ? ('🎯 主题词：' + swTopic.en) : '🎯 选主题词：{{topic}}';
}

function swTopicRerender() {
    if (!SW) return;
    swMkLoad();
    swFuncRender();
    swDrillRender();
    swRenderSteps();
    swRenderGuide();
    swRenderDecisions();
    swRender();
    swLetterRender();
    swRestoreAll();
    swTopicSyncBtn();
}

function swFillApply(token, next) {
    const v = (next && String(next.en || '').trim())
        ? { en: String(next.en).trim(), cn: String(next.cn || next.en).trim() }
        : null;
    if (token === 'topic') {
        swTopic = v;
        try {
            if (v) localStorage.setItem(SW_TOPIC_KEY, JSON.stringify(v));
            else localStorage.removeItem(SW_TOPIC_KEY);
        } catch (e) { /* ignore */ }
    } else {
        if (v) swFills[token] = v; else delete swFills[token];
        try { localStorage.setItem(SW_FILL_KEY, JSON.stringify(swFills)); } catch (e) { /* ignore */ }
    }
    swFillClose();
    swTopicRerender();
}
function swTopicApply(next) { swFillApply('topic', next); }

/** 候选列表（可搜索）；按 sub 分块，顺序即数据顺序 */
function swTopicPaintList(pop, q) {
    const list = pop.querySelector('.swt-list');
    if (!list) return;
    const words = pop._swWords || [];
    const needle = String(q || '').trim().toLowerCase();
    const hit = words.filter(w => !needle
        || w.en.toLowerCase().indexOf(needle) >= 0
        || w.cn.indexOf(needle) >= 0
        || w.sub.indexOf(needle) >= 0);
    if (!hit.length) { list.innerHTML = '<div class="swt-none">没找到，用下面的「自己写」</div>'; return; }
    const groups = {};
    hit.forEach(w => { (groups[w.sub || '其他'] = groups[w.sub || '其他'] || []).push(w); });
    list.innerHTML = Object.keys(groups).map(k =>
        '<div class="swt-grp"><div class="swt-grp-n">' + swEsc(k) + '</div>'
        + groups[k].map(w => '<button type="button" class="swt-item" data-en="' + swEsc(w.en) + '" data-cn="' + swEsc(w.cn) + '">'
            + '<span class="swt-en">' + swEsc(w.en) + '</span><span class="swt-cn">' + swEsc(w.cn) + '</span></button>').join('')
        + '</div>').join('');
}

function swFillOpen(token, anchor) {
    swFillClose();
    token = token || 'topic';
    swFillToken = token;
    if (typeof wrCloseWordPops === 'function') wrCloseWordPops();   // 与查词卡互斥，不叠两层
    if (typeof wrTopicClose === 'function') wrTopicClose();         // 大作文那张 topic 预览卡（本页不会命中）
    // 当前值：用户选过的优先；没选过则用芯片上的默认词（data-sw-def-*）
    let cur = swFillValue(token);
    if (!cur && anchor && anchor.dataset && anchor.dataset.swDefEn) {
        cur = { en: anchor.dataset.swDefEn, cn: anchor.dataset.swDefCn || anchor.dataset.swDefEn };
    }
    const ph = '{{' + token + '}}';
    const pop = document.createElement('div');
    pop.className = 'sw-topic-pop';
    pop.dataset.token = token;
    pop._swWords = [];
    pop.innerHTML = '<div class="swt-head"><span class="swt-title">替换 ' + swEsc(ph) + '</span>'
        + '<button type="button" class="swt-x" title="关闭">✕</button></div>'
        + '<div class="swt-cur">当前：' + (cur && String(cur.en || '').trim()
            ? '<b>' + swEsc(cur.en) + '</b> · ' + swEsc(cur.cn || '')
            : '<b>' + swEsc(ph) + '</b> · 未填') + '</div>'
        + '<input type="search" class="swt-search" placeholder="搜填法：中文 / 英文 / 分类">'
        + '<div class="swt-list"><span class="swt-loading">加载中…</span></div>'
        + '<div class="swt-custom"><span class="swt-custom-t">自己写</span>'
        + '<input type="text" class="swt-en" placeholder="英文填法，如 the charity sale">'
        + '<input type="text" class="swt-cn" placeholder="中文（可留空）">'
        + '<button type="button" class="swt-apply">套用</button></div>'
        + '<button type="button" class="swt-clear">↩ 恢复 ' + swEsc(ph) + '</button>';
    document.body.appendChild(pop);
    swFillPop = pop;
    swFillAnchor = anchor;
    if (typeof wrPopPlace === 'function') wrPopPlace(pop, anchor);
    else { pop.style.left = '12px'; }

    swFillWords(token).then(words => {
        if (swFillPop !== pop) return;
        pop._swWords = words;
        const search = pop.querySelector('.swt-search');
        swTopicPaintList(pop, search ? search.value : '');
    });

    pop.addEventListener('click', e => {
        if (!e.target.closest) return;
        if (e.target.closest('.swt-x')) { swFillClose(); return; }
        const it = e.target.closest('.swt-item');
        if (it) { swFillApply(token, { en: it.dataset.en, cn: it.dataset.cn }); return; }
        if (e.target.closest('.swt-apply')) {
            const en = pop.querySelector('.swt-en');
            const cn = pop.querySelector('.swt-cn');
            if (en && en.value.trim()) swFillApply(token, { en: en.value, cn: cn && cn.value.trim() ? cn.value : en.value });
            return;
        }
        if (e.target.closest('.swt-clear')) { swFillApply(token, null); return; }
    });
    const search = pop.querySelector('.swt-search');
    if (search) search.addEventListener('input', () => swTopicPaintList(pop, search.value));
    [pop.querySelector('.swt-en'), pop.querySelector('.swt-cn')].forEach(inp => {
        if (inp) inp.addEventListener('keydown', e => {
            if (e.key === 'Enter') { e.preventDefault(); pop.querySelector('.swt-apply').click(); }
        });
    });
}
function swTopicOpen(anchor) { swFillOpen('topic', anchor); }

/* 捕获阶段拦 click：芯片在 .sw-ls 内，冒泡会给点句翻译；查词/划词也在冒泡阶段。
   这里 stopPropagation 一次性全挡住，且点选卡内部点击不往外漏。 */
if (typeof document !== 'undefined') {
    document.addEventListener('click', e => {
        if (!e.target || !e.target.closest) return;
        const chip = e.target.closest('.sw-fill-ph');
        if (chip) {
            // 填空自测里这一下先给「显示答案」，不弹选词卡
            if (chip.classList.contains('sw-drill-ph') && swDrillFill) return;
            e.preventDefault();
            e.stopPropagation();
            swFillOpen(chip.dataset.swToken || 'topic', chip);
            return;
        }
        if (swFillPop && !e.target.closest('.sw-topic-pop')) swFillClose();
    }, true);
    document.addEventListener('keydown', e => {
        if (e.key === 'Escape' && swFillPop) swFillClose();
    });
    /* 滚动/缩放不再关卡（滚轮滚到列表尽头会串到页面滚动，老逻辑误关）。
       改为跟着锚点重新定位；锚点随重渲染失效时静默忽略。 */
    const swFillReposition = () => {
        if (!swFillPop || !swFillAnchor || typeof wrPopPlace !== 'function') return;
        if (!swFillAnchor.isConnected || !document.body.contains(swFillPop)) return;
        try { wrPopPlace(swFillPop, swFillAnchor); } catch (e) { /* ignore */ }
    };
    window.addEventListener('scroll', swFillReposition, { passive: true });
    window.addEventListener('resize', swFillReposition, { passive: true });
}

function swBank(id) { return (SW.banks || []).find(b => b.id === id); }

/** 考研口径词数 */
function swWords(t) {
    return ((t || '').match(/[A-Za-z0-9][A-Za-z0-9'’%.,:_-]*/g) || []).length;
}

/** 星级：⭐⭐ 骨架（任何信都用）/ ⭐ 必背（每类型 2 句）/ ★★★ 通用 · ★★ 常用 · ★ 专场 */
function swStars(it) {
    if (it.tier === 'core') return '<span class="sw-star s-core" title="骨架句：任何一封信都要用">⭐⭐</span>';
    if (it.tier === 'must') return '<span class="sw-star s-must" title="必背：这一类题最万能的一句">⭐</span>';
    const f = it.freq || 2;
    return '<span class="sw-star" title="通用度：★★★ 任何题都能接 · ★★ 常用 · ★ 专场">'
        + '★'.repeat(f) + '</span>';
}

/** 允许 <b> 的富文本：先转义/包占位符，再把 &lt;b&gt; 还原 */
function swRich(s) {
    return swPh(s).replace(/&lt;(\/?b)&gt;/g, '<$1>');
}

/** 组内分层统计 */
function swBankTier(bank) {
    let core = 0, must = 0, ammo = 0, cw = 0, mw = 0;
    (bank.items || []).forEach(it => {
        if (it.tier === 'core') { core++; cw += swWords(it.en); }
        else if (it.tier === 'must') { must++; mw += swWords(it.en); }
        else ammo++;
    });
    return { core: core, must: must, ammo: ammo, cw: cw, mw: mw };
}

/* 高亮块编号：与「视图」无关的稳定索引（key = 组id#序号），
   否则切「按段落 / 按类型」时 DOM 顺序变了、高亮会跳到别的句子上 */
const swKeyMap = new Map();
let swKeyNext = 0;

function swKeyIdxOf(key) {
    if (!swKeyMap.has(key)) swKeyMap.set(key, swKeyNext++);
    return swKeyMap.get(key);
}

function swBuildKeyMap() {
    swKeyMap.clear();
    swKeyNext = 0;
    (SW.banks || []).forEach(b => (b.items || []).forEach((_, i) => swKeyIdxOf(b.id + '#' + i)));
    ['note1', 'note2', 'note3', 'noteType'].forEach(swKeyIdxOf);
    // 精选范文里润色过的句子用独立键 L:类型#序（放在既有键之后，保证老高亮索引不移位）
    // letters 值为 {rows, cn_paras}（兼容旧的纯 list 结构）
    Object.keys(SW.letters || {}).forEach(t => {
        const v = SW.letters[t];
        const rows = (v && v.rows) || (Array.isArray(v) ? v : []);
        rows.forEach((_, i) => swKeyIdxOf('L:' + t + '#' + i));
    });
    // 场景范文（letters[t].variants）的改写句用带变体名的键：L:类型:变体#序。
    // 必须追加在最后 —— 老键索引一个都不动，本地已存的高亮/批注才不会错位。
    Object.keys(SW.letters || {}).forEach(t => {
        const v = SW.letters[t];
        ((v && v.variants) || []).forEach(vr => {
            (vr.rows || []).forEach((_, i) => swKeyIdxOf('L:' + t + ':' + vr.id + '#' + i));
        });
    });
    // 功能主题视图复用 func_cards.pool 的句子，用独立键 TH:<card>#<i>，同样追加在最后。
    // 按 card.id 分组，序号为该句在 pool 中的下标（与视图渲染一致）。
    (SW.func_cards || []).forEach(c => {
        (c.pool || []).forEach((_, i) => swKeyIdxOf('TH:' + c.id + '#' + i));
    });
}

/* ---------- 渲染 ---------- */

function swLine(it, no, key, useDef, role) {
    const ex = (it.ex || []).map(e => `
        <div class="sw-ex">
            <div class="sw-ex-tag">✍ 真题示例${e.src ? ' · ' + swEsc(e.src) : ''}</div>
            <div class="sw-ex-en">${swKwPh(e.en)}</div>
            ${e.cn ? `<div class="sw-ex-cn">${swPh(e.cn)}</div>` : ''}
        </div>`).join('');
    // useDef：功能主题视图复用 func_cards.pool，句子自带 def，显示填好的词（与本句功能句卡一致）
    const enTxt = useDef ? swFuncPh(it.en, it.def) : swKwPh(it.en);
    const cnTxt = it.cn ? (useDef ? swFuncPh(it.cn, it.def) : swPh(it.cn)) : '';
    return `<li class="sw-line" data-k="${key}">
        <div class="sw-en"><span class="sw-no">${no}</span>${role ? `<span class="sw-role">${swEsc(role)}</span>` : ''}${swStars(it)}${it.tag ? `<span class="sw-tag">${swEsc(it.tag)}</span>` : ''}<span class="sw-en-txt">${enTxt}</span></div>
        ${cnTxt ? `<div class="sw-cn">${cnTxt}</div>` : ''}
        ${it.alts ? swAlts(it.alts) : ''}
        ${ex}
    </li>`;
}

function swAlts(alts) {
    if (!alts) return '';
    return `<div class="wr-alts">✎ 同义升级：${swEsc(alts)}</div>`;
}

function swFrameHtml(fw) {
    if (!fw || !fw.length) return '';
    return `<div class="wr-frame"><div class="wr-frame-title">🧩 信件拼装框架（${fw.length} 步 · 所有信都这么拼）</div>`
        + fw.map((f, i) => `<div class="wr-frame-step"><span class="wr-frame-no">${i + 1}</span><span class="wr-frame-txt"><span class="wr-frame-en">${swEsc(f.en)}</span>${f.trans ? `<span class="wr-frame-trans">${swEsc(f.trans)}</span>` : ''}<span class="wr-frame-cn">${swEsc(f.cn)}</span></span></div>`).join('')
        + '</div>';
}

function swLinkersHtml(lk) {
    if (!lk || !lk.length) return '';
    return `<div class="wr-alts">✎ 高级衔接词：${lk.map(x => `<span class="wr-alt"><b>${swEsc(x.banned)}</b> → ${swEsc(x.better)}</span>`).join('<span class="wr-alt-sep">｜</span>')}</div>`;
}

function swCard(bank, order, uid) {
    const items = (bank.items || []).filter(x => !x.hidden);   // hidden = 数据层判定的不实用句，检索页不渲染
    const n = items.length;
    const tb = swBankTier(bank);
    const opened = n <= 14 || tb.core > 0;
    const badges = (tb.core ? `<span class="sw-badge b-core">⭐⭐ 骨架 ${tb.core} 句 · ${tb.cw} 词</span>` : '')
        + (tb.must ? `<span class="sw-badge b-must">⭐ 必背 ${tb.must} 句 · ${tb.mw} 词</span>` : '')
        + `<span class="sw-badge b-ammo">⚡ 弹药 ${tb.ammo} 句</span>`;
    return `<details class="sw-card"${opened ? ' open' : ''} id="${swEsc(uid)}" data-bank="${swEsc(bank.id)}">
        <summary class="sw-card-head">
            <span class="sw-card-title">${order ? `<span class="sw-ord">${order}</span>` : ''}${swEsc(bank.label)}</span>
            ${badges}
            <span class="sw-card-n">${n} 句</span>
            <button type="button" class="sw-copy" data-copy="${swEsc(bank.id)}" title="复制这一组句子">复制</button>
        </summary>
        <ol class="sw-list">${bank.items.map((it, i) => it.hidden ? '' : swLine(it, i + 1, bank.id + '#' + i)).join('')}</ol>
    </details>`;
}

function swPartNote(part) {
    const ns = (SW.notes || []).filter(n => n.part === part).map(n => n.text);
    return ns.length ? `<div class="sw-note" data-k="note${part}">💡 ${ns.map(swEsc).join('<br>')}</div>` : '';
}

/** 类型动线：一类一条连续编号的背诵线（开头→通用首句→本类二三四句→收尾），
    句子按拼装顺序排好、不再拆成多个折叠卡。key 仍用 bank.id#序号，老高亮不跳。 */
function swRouteCard(t) {
    const bs = (t.banks || []).map(swBank).filter(Boolean);
    if (!bs.length) return '';
    const rows = [];
    let no = 0;
    bs.forEach(b => {
        const items = (b.items || []).filter(x => !x.hidden);
        const role = b.part === 1 ? (b.id === 'p1s1' ? '开头·问候' : '开头·来意')
            : b.part === 3 ? '收尾' : (b.id === 'p2s1' ? '主体·引出' : b.label.replace('第二段 · ', '').replace(/（.*?）/g, '').trim());
        items.forEach((it, i) => {
            no += 1;
            rows.push(swLine(it, no, b.id + '#' + i, false, role));
        });
    });
    const copies = bs.map(b => b.id).join(',');
    return `<details class="sw-card sw-route" open id="swRoute-${swEsc(t.id)}" data-route="${swEsc(t.id)}">
        <summary class="sw-card-head">
            <span class="sw-card-title">${swEsc(t.name)}</span>
            <span class="sw-route-n">${no} 句 · 一条线背完</span>
            <button type="button" class="sw-copy sw-copy-route" data-route="${swEsc(t.id)}" title="复制这条动线的所有句子">复制</button>
        </summary>
        <div class="sw-route-flow">${bs.map(b => `<span class="sw-path-node">${swEsc(b.label.replace('第一段 · ', '').replace('第二段 · ', '').replace('第三段 · ', ''))}</span>`).join('<span class="sw-path-arrow">→</span>')}</div>
        <ol class="sw-list sw-route-list">${rows.join('')}</ol>
    </details>`;
}

/** 功能主题视图：把 func_cards.pool 按主题组聚合（建议三步法 / 介绍说明 / …），
    跨段落挑弹药。key 用 TH:<card>#<i>，在 swBuildKeyMap 末尾注册，老高亮零位移。 */
function swThemeView() {
    if (!(SW.func_cards || []).length) return '';
    let html = '';
    (SW.func_cards || []).forEach(c => {
        const groups = c.pool_groups || [];
        if (!groups.length || !(c.pool || []).length) return;
        const seg = groups.map(g => {
            const items = c.pool.map((it, i) => ({ it, i })).filter(x => x.it.cat === g.name && !x.it.hidden)
                .sort((a, b) => (a.it.rank || 99) - (b.it.rank || 99) || a.i - b.i);
            if (!items.length) return '';
            return `<div class="sw-theme-grp">
                <div class="sw-theme-grp-head"><b>${swEsc(g.name)}</b><span>${items.length} 句 · ${swEsc(g.desc || '')}</span></div>
                <ol class="sw-list">${items.map(({ it, i }) => swLine(it, i + 1, 'TH:' + c.id + '#' + i, true)).join('')}</ol>
            </div>`;
        }).join('');
        const total = c.pool.filter(x => !x.hidden).length;
        html += `<details class="sw-card sw-theme-card" open id="swTheme-${swEsc(c.id)}">
            <summary class="sw-card-head">
                <span class="sw-card-title">${swEsc(c.title.replace('小作文 · ', ''))} · 按主题</span>
                <span class="sw-card-n">${total} 句 · ${groups.length} 组</span>
            </summary>
            ${seg}
        </details>`;
    });
    return html;
}

function swRender() {
    const box = document.getElementById('swContent');
    if (!box || !SW) return;
    let html = '';
    html += swFrameHtml(SW.framework) + swLinkersHtml(SW.linkers);
    if (swView === 'part') {
        const heads = { 1: '第一段 · 开头（问候 + 来意）', 2: '第二段 · 主体（展开内容）', 3: '第三段 · 收尾（客套 / 期待回复）' };
        [1, 2, 3].forEach(p => {
            const bs = SW.banks.filter(b => b.part === p);
            if (!bs.length) return;
            html += `<section class="sw-part"><h2 class="sw-h2" id="swP${p}">${heads[p]}</h2>`
                + swPartNote(p) + bs.map(b => swCard(b, '', 'swB-p-' + b.id)).join('') + '</section>';
        });
    } else if (swView === 'theme') {
        html += `<div class="sw-note" data-k="noteTheme">💡 按<b>功能主题</b>把句子聚在一起（建议三步法 / 介绍说明 / 通知安排 / 原因解释 / 询问反馈 / 道歉感谢…），跨信件类型挑着用。句子已填好默认词，点占位符可换；想按真题一封封背，切到「按类型 · 动线」。</div>`;
        html += swThemeView();
    } else {  // type（默认）：按信件类型的背诵动线
        html += `<div class="sw-note" data-k="noteType">💡 每一类按<b>成文顺序连成一条线</b>：开头 → 通用首句 → 该类主体 → 收尾，序号连续。拿到题先定类型，顺着一条线背；想跨类型混搭弹药，切到「按功能主题」。</div>`;
        (SW.types || []).forEach(t => {
            const r = swRouteCard(t);
            if (!r) return;
            html += `<section class="sw-part"><h2 class="sw-h2" id="swT-${swEsc(t.id)}">${swEsc(t.name)}</h2>
                ${t.note ? `<div class="sw-note">⚠ ${swEsc(t.note)}</div>` : ''}
                ${r}</section>`;
        });
    }
    box.innerHTML = html;
    swRestoreAll();
    swSyncOpenBtn();
    swTocBuild();
}

function swExpandAll(on) {
    document.querySelectorAll('#swContent details.sw-card').forEach(d => { d.open = !!on; });
    swSyncOpenBtn();
}

function swSyncOpenBtn() {
    const all = [...document.querySelectorAll('#swContent details.sw-card')];
    const b = document.getElementById('swExpandBtn');
    if (!b) return;
    const allOpen = all.length && all.every(d => d.open);
    b.textContent = allOpen ? '收起全部' : '展开全部';
}

/* ==================== 整信背诵（主区） ====================
   一次拼一封完整信（称呼/标题 → P1 问候+来意 → P2 引出+本类句 → P3 收尾 → 落款），
   点句子切换当前句（展开该句译文/示例），← → 键翻句；译文默认遮住方便自背。 */
const SW_TYPE_KEY = 'sw_type_v1';
let swType = 'intro';             // 当前信件类型 id（默认＝types 首项，2027 讲义优先级：介绍开头）
let swVariant = '';               // 当前类型的场景范文 id（'' = 通用范文）
let swAllCn = false;              // 「显示全部译文」开关
let swLetterCache = [];           // 当前信的行结构（复制整封用）
let swLetterCnParas = [];         // 当前信的分三段译文（段末按钮展开）
let swLetterBound = false;

/** 各类型来意句（p1s2）与引出句（p2s1）的 tag 匹配词 */
const SW_TYPE_KW = {
    advice: '建议', invite: '邀请', thanks: '感谢', congrats: '祝贺', apology: '道歉',
    complaint: '投诉', intro: '介绍', notice: '通知', inquire: '询问', opinion: '观点',
    minutes: '纪要'
};

/** 当前类型的场景范文对象（letters[类型].variants 里按 id 取；空 = 通用范文） */
function swVariantOf(typeId) {
    if (!swVariant) return null;
    const raw = (SW.letters || {})[typeId];
    const vs = (raw && raw.variants) || [];
    return vs.filter(v => v.id === swVariant)[0] || null;
}

/** 从 bank 里挑一句：kw 非空按 tag 匹配 → 否则 core → 兜底第一句 */
function swPick(bankId, kw) {
    const b = swBank(bankId);
    const items = (b && b.items) || [];
    if (!items.length) return null;
    if (kw) { const hit = items.find(it => (it.tag || '').indexOf(kw) >= 0); if (hit) return hit; }
    return items.find(it => it.tier === 'core') || items[0];
}

/** 拼一封完整信 → 行结构数组（kind: title/sal/sent/br/sig/signame/signote）
 *  优先用数据层精选润色范文 SW.letters[类型]（行 = [src, en, cn]，src=来源 bank#idx）；
 *  缺失时回落机械拼装（tag 匹配 + must 优先）。 */
function swLetterLines(typeId) {
    const types = SW.types || [];
    const t = types.find(x => x.id === typeId) || types[0];
    if (!t) return [];
    const kw = SW_TYPE_KW[t.id] || '';
    const isNotice = t.id === 'notice';
    const isMinutes = t.id === 'minutes';   // 会议纪要：标题 Minutes，无称呼，落款 Minutes recorder
    const V = swVariantOf(t.id);            // 场景范文（招募志愿者 / 推荐信）；无则走通用整信
    const kscope = V ? (t.id + ':' + V.id) : t.id;   // 改写句的高亮键前缀，避免与通用整信撞键
    const out = [];
    let sentIdx = 0;
    /** src 来源句未改动 → 共享句库高亮键；润色过的句子 → 独立 L:类型#序 键 */
    const pushSent = (en, cn, src, orig) => {
        const same = !!orig && orig.en === en;
        const parts = String(src || '').split('#');
        out.push({
            kind: 'sent',
            bank: same ? parts[0] : null,
            idx: same ? Number(parts[1]) : -1,
            k: same ? src : ('L:' + kscope + '#' + sentIdx),
            item: {
                en: en, cn: cn,
                alts: same ? (orig.alts || '') : '',
                ex: same ? (orig.ex || []) : [],
                tier: '', tag: ''
            }
        });
        sentIdx++;
    };
    const srcOrig = src => {
        const p = String(src || '').split('#');
        const items = ((swBank(p[0]) || {}).items) || [];
        return items[Number(p[1])] || null;
    };
    const emitBank = (bankId, item) => {
        if (!item) return;
        const items = ((swBank(bankId) || {}).items) || [];
        const i = items.indexOf(item);
        pushSent(item.en, item.cn, bankId + '#' + i, item);
    };
    // 格式行：会议纪要 = 标题 Minutes（无称呼）；通知 = 居中标题 NOTICE；其余 = 称呼顶格
    // 场景范文可覆盖标题 / 称呼（如推荐信写给朋友 = Dear Jack,）
    if (isMinutes) out.push({ kind: 'title', text: (V && V.title) || 'Minutes' });
    else if (isNotice) out.push({ kind: 'title', text: (V && V.title) || 'NOTICE' });
    else out.push({ kind: 'sal', text: (V && V.sal) || 'Dear Sir or Madam,' });
    const Lraw = V || (SW.letters || {})[t.id];
    const L = Lraw && (Lraw.rows || (Array.isArray(Lraw) ? Lraw : null));
    swLetterCnParas = (Lraw && Lraw.cn_paras) || [];
    if (L && L.length) {
        // 精选范文：按来源 bank 的 part 自动分段（p1* / p2* / p3 之间插 br）
        let lastPart = null;
        L.forEach(row => {
            const src = String(row[0] || '');
            const bank = swBank(src.split('#')[0]);
            // 空 src = 整信专用句（letters 里新增的通用收尾等）→ 默认归第三段收尾，避免错分段
            const part = bank ? bank.part : 3;
            if (lastPart !== null && part !== lastPart) out.push({ kind: 'br' });
            lastPart = part;
            pushSent(row[1], row[2], src, srcOrig(src));
        });
    } else if (isMinutes) {
        // 会议纪要兜底拼装（数据层缺 letters.minutes 时）：目的 | 要素+讨论 | 结论
        emitBank('m_s1', swPick('m_s1', ''));
        out.push({ kind: 'br' });
        emitBank('m_s2', swPick('m_s2', ''));
        emitBank('m_s3', swPick('m_s3', ''));
        out.push({ kind: 'br' });
        emitBank('m_s4', swPick('m_s4', ''));
    } else {
        // 机械拼装（fallback）：问候 + 来意 | 引出 + 本类 must | 收尾
        emitBank('p1s1', swPick('p1s1', ''));
        emitBank('p1s2', swPick('p1s2', kw));
        out.push({ kind: 'br' });
        emitBank('p2s1', swPick('p2s1', t.id === 'advice' ? '建议' : (t.id === 'invite' ? '活动安排' : '')));
        const mid = (t.banks || []).filter(id => ['p1s1', 'p1s2', 'p2s1', 'p3'].indexOf(id) < 0);
        mid.forEach(id => {
            const items = ((swBank(id) || {}).items) || [];
            if (items.length) emitBank(id, items.find(it => it.tier === 'must') || items[0]);
        });
        out.push({ kind: 'br' });
        const p3items = ((swBank('p3') || {}).items) || [];
        emitBank('p3', (isNotice && p3items.find(it => /notice/i.test(it.en || ''))) || swPick('p3', ''));
    }
    // 落款：会议纪要 = Minutes recorder: Li Ming（不写 Yours sincerely）；通知不写人名落款
    if (isMinutes) out.push({ kind: 'sig', text: 'Minutes recorder: Li Ming' });
    else if (isNotice) out.push({ kind: 'signote', text: '（通知类不写人名落款 · 落款按题目写组织名）' });
    else { out.push({ kind: 'sig', text: 'Yours sincerely,' }); out.push({ kind: 'signame', text: 'Li Ming' }); }
    return out;
}

/** 渲染整封信到 #swLetter —— 作文排版 + 分三段翻译：
 *  正文句为 inline span 连排成段（首行缩进、无序号/星星/标签），段末带「📖 本段译文」按钮，
 *  点击展开该段整体中文（三段分开，替代逐句翻译）。data-k：来源未改 = 句库键（共享高亮），润色句 = L:键。 */
function swLetterRender() {
    const box = document.getElementById('swLetter');
    if (!box || !SW) return;
    swLetterCache = swLetterLines(swType);
    // 分段：br 断段；称呼/标题/落款各自成段
    const groups = [];
    let cur = null;
    swLetterCache.forEach(l => {
        if (l.kind === 'br') { cur = null; return; }
        if (l.kind === 'title' || l.kind === 'sal') { groups.push({ cls: 'sw-para', lines: [l] }); cur = null; return; }
        if (l.kind === 'sig' || l.kind === 'signame' || l.kind === 'signote') {
            if (!cur || cur.cls.indexOf('sw-para-sig') < 0) { cur = { cls: 'sw-para sw-para-sig', lines: [] }; groups.push(cur); }
            cur.lines.push(l); return;
        }
        if (!cur || cur.cls.indexOf('sw-para-body') < 0) { cur = { cls: 'sw-para sw-para-body', lines: [] }; groups.push(cur); }
        cur.lines.push(l);
    });
    let no = 0, bodyNo = 0;
    box.innerHTML = groups.map(g => {
        const isBody = g.cls.indexOf('sw-para-body') >= 0;
        const pi = isBody ? bodyNo++ : -1;
        let html = g.lines.map(l => {
            if (l.kind === 'title') return `<div class="sw-title-line">${swEsc(l.text)}</div>`;
            if (l.kind === 'sal') return `<div class="sw-sal">${swEsc(l.text)}</div>`;
            if (l.kind === 'sig') return `<div class="sw-sig">${swEsc(l.text)}</div>`;
            if (l.kind === 'signame') return `<div class="sw-signame">${swEsc(l.text)}</div>`;
            if (l.kind === 'signote') return `<div class="sw-signote">${swEsc(l.text)}</div>`;
            const it = l.item;
            const i = no++;
            // 句译块：默认 hidden（不打断段落流），点句子开合（移植阅读页的点句翻译）
            // span 之间补一个空格：.sw-ls 是 inline，句末无空白会黏连（below.One point）
            // 一行两句（动作句 + 效果句）依赖这个空格自然连排。
            // 整信也走默认填词（和功能句卡一致）：屏幕上是能直接背的完整句，点芯片仍可换词。
            // 逐信 topic_def 作兜底，消掉「开头说义卖、正文讲别的」的错配；用户选词仍优先。
            const ldef = swLetterDefs();
            return `<span class="sw-ls" data-k="${swEsc(l.k)}" data-i="${i}" title="点句看该句中文">${swFuncPh(it.en, ldef)}</span> `
                + `<div class="sw-ls-cn" data-for="${i}" hidden>${it.cn ? swFuncPh(it.cn, ldef) : ''}</div>`;
        }).join('');
        if (isBody && swLetterCnParas[pi]) {
            html += `<button type="button" class="sw-para-cn-btn" data-para="${pi}">📖 本段译文 ▾</button>`
                + `<div class="sw-para-cn" data-para="${pi}" hidden>${swFuncPh(swLetterCnParas[pi], swLetterDefs())}</div>`;
        }
        return `<div class="${g.cls}">${html}</div>`;
    }).join('');
    swApplyAllCn();   // 「显示全部译文」状态跨类型保持
    swLetterSync();
    swRestoreAll();   // 高亮/批注按 data-k 重建（来源句与句子库视图共享，润色句走 L:键）
}

/** 同步「显示全部译文」按钮态 */
function swLetterSync() {
    const ab = document.getElementById('swAllCnBtn');
    if (ab) { ab.textContent = swAllCn ? '收起全部译文' : '显示全部译文'; ab.setAttribute('aria-pressed', swAllCn ? 'true' : 'false'); }
}

/** 按 swAllCn 状态铺开/收起三段译文（连带段末按钮文案） */
function swApplyAllCn() {
    const box = document.getElementById('swLetter');
    if (!box) return;
    box.querySelectorAll('.sw-para-cn').forEach(d => { d.hidden = !swAllCn; });
    box.querySelectorAll('.sw-para-cn-btn').forEach(b => { b.textContent = swAllCn ? '📖 收起本段译文 ▴' : '📖 本段译文 ▾'; });
}

/** 点段末按钮：单独展开/收起该段译文 */
function swParaToggle(pi) {
    const box = document.getElementById('swLetter');
    if (!box) return;
    const d = box.querySelector('.sw-para-cn[data-para="' + pi + '"]');
    const b = box.querySelector('.sw-para-cn-btn[data-para="' + pi + '"]');
    if (!d) return;
    d.hidden = !d.hidden;
    if (b) b.textContent = d.hidden ? '📖 本段译文 ▾' : '📖 收起本段译文 ▴';
}

/** 复制整封：未选主题词时保留 {{}} 当模板；选好后 {{topic}} 带填好的词 */
function swLetterCopy() {
    const txt = [];
    let prev = null;
    const ldef = swLetterDefs();   // 复制与屏幕所见一致：逐信话题兜底
    swLetterCache.forEach(l => {
        if (l.kind === 'br') { txt.push(''); prev = 'br'; return; }
        if (l.kind === 'sent') { txt.push(swTopicFillText(l.item.en, ldef)); prev = 'sent'; return; }
        if (l.kind === 'sig') { if (prev !== 'br' && txt.length) txt.push(''); txt.push(l.text); prev = 'sig'; return; }
        if (txt.length && prev !== 'br') txt.push('');
        txt.push(l.text); prev = l.kind;
    });
    const body = txt.join('\n');
    const btn = document.getElementById('swCopyLetter');
    const done = () => { if (btn) { btn.textContent = '已复制'; setTimeout(() => { btn.textContent = '复制整封'; }, 1200); } };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(body).then(done, done);
    else {
        const ta = document.createElement('textarea');
        ta.value = body; document.body.appendChild(ta); ta.select();
        try { document.execCommand('copy'); } catch (e) { /* ignore */ }
        ta.remove(); done();
    }
}

/** 类型 tab + 初始化（swInit 调用一次） */
function swLetterTabs() {
    const box = document.getElementById('swTypeTabs');
    if (!box || !SW) return;
    box.innerHTML = (SW.types || []).map(t =>
        `<button type="button" class="sw-ttab${t.id === swType ? ' on' : ''}" data-t="${swEsc(t.id)}">${swEsc(t.name)}</button>`).join('');
}

/** 场景范文切换条（仅当当前类型有 variants 时显示；无则整条隐藏） */
function swVariantTabs() {
    const box = document.getElementById('swVarTabs');
    const note = document.getElementById('swVarNote');
    if (!box || !SW) return;
    const raw = (SW.letters || {})[swType];
    const vs = (raw && raw.variants) || [];
    if (!vs.length) {
        swVariant = '';
        box.hidden = true;
        box.innerHTML = '';
        if (note) { note.hidden = true; note.innerHTML = ''; }
        return;
    }
    box.hidden = false;
    box.innerHTML = '<span class="sw-var-tip">范文</span>'
        + [{ id: '', name: '通用' }].concat(vs).map(v =>
            `<button type="button" class="sw-vtab${(v.id || '') === swVariant ? ' on' : ''}" data-v="${swEsc(v.id || '')}">${swEsc(v.name)}</button>`
        ).join('');
    const cur = swVariantOf(swType);
    if (note) {
        note.hidden = !(cur && cur.note);
        note.innerHTML = (cur && cur.note) ? '💡 ' + swPh(cur.note) : '';
    }
}

function swLetterInit() {
    try { swType = localStorage.getItem(SW_TYPE_KEY) || 'intro'; } catch (e) { swType = 'intro'; }
    if (!(SW.types || []).some(t => t.id === swType)) swType = ((SW.types || [])[0] || {}).id || 'advice';
    swLetterTabs();
    swVariantTabs();
    swLetterRender();
    if (swLetterBound) return;
    swLetterBound = true;
    // 段末「本段译文」按钮（委托，重渲染后仍有效）
    // 点击委托（重渲染后仍有效）：段末译文按钮 / 点句开合该句中文 / 点译块关闭
    const lbox = document.getElementById('swLetter');
    if (lbox) lbox.addEventListener('click', e => {
        if (!e.target.closest) return;
        const pb = e.target.closest('.sw-para-cn-btn');
        if (pb && pb.dataset.para != null) { swParaToggle(Number(pb.dataset.para)); return; }
        const cnBox = e.target.closest('.sw-ls-cn');
        if (cnBox) { cnBox.hidden = true; return; }
        const s = e.target.closest('.sw-ls');
        if (s && s.dataset.i != null) {
            // 划词选中文字 / 点已有高亮时不触发（避免选词高亮误开译文）
            const sel = typeof window.getSelection === 'function' ? window.getSelection() : null;
            if (sel && String(sel).length) return;
            if (e.target.closest('mark.note-hl')) return;
            const cn = lbox.querySelector('.sw-ls-cn[data-for="' + s.dataset.i + '"]');
            if (cn) cn.hidden = !cn.hidden;
        }
    });
    const tbox = document.getElementById('swTypeTabs');
    if (tbox) tbox.addEventListener('click', e => {
        const b = e.target.closest ? e.target.closest('.sw-ttab') : null;
        if (!b || b.dataset.t === swType) return;
        swType = b.dataset.t;
        swVariant = '';                    // 换类型 → 回到「通用」范文
        try { localStorage.setItem(SW_TYPE_KEY, swType); } catch (e2) { /* ignore */ }
        swLetterTabs();
        swVariantTabs();
        swLetterRender();
        swDrillRender();
    });
    const vbox = document.getElementById('swVarTabs');
    if (vbox) vbox.addEventListener('click', e => {
        const b = e.target.closest ? e.target.closest('.sw-vtab') : null;
        if (!b || b.dataset.v === swVariant) return;
        swVariant = b.dataset.v || '';
        swVariantTabs();
        swLetterRender();
    });
    const ab = document.getElementById('swAllCnBtn');
    if (ab) ab.addEventListener('click', () => { swAllCn = !swAllCn; swApplyAllCn(); swLetterSync(); });
    const cb = document.getElementById('swCopyLetter');
    if (cb) cb.addEventListener('click', swLetterCopy);
    const tb = document.getElementById('swTopicBtn');
    if (tb) tb.addEventListener('click', () => swTopicOpen(tb));
    swTopicSyncBtn();
}

/* ---------- 初始化 ---------- */

function swRenderLegend() {
    const ph = (SW.placeholders || []);
    const box = document.getElementById('swLegend');
    if (!box) return;
    box.innerHTML = `
        <summary class="wr-legend-head">占位符图例<span class="wr-legend-tip">模板里 <b>{{ }}</b> 包住的英文，按你的题目替换；词句本身不要动（共 ${ph.length} 个 · 点开查看）</span></summary>
        <div class="wr-legend-grid">${ph.map(x => `
            <div class="wr-legend-row">
                <code class="wr-legend-tok">{{${swEsc(x[0])}}}</code>
                <span class="wr-legend-cn">${swEsc(x[1])}</span>
            </div>`).join('')}</div>`;
}

function swRenderSteps() {
    const box = document.getElementById('swSteps');
    if (!box) return;
    box.innerHTML = (SW.steps || []).map(s => {
        let inner = '';
        if (s.layout === 'compare' && s.compare) {
            const c = s.compare;
            inner = '<div class="sw-step-cmp">'
                + '<div class="sw-cmp-h"><span></span>'
                + (c.heads || []).map(h => `<span>${swEsc(h)}</span>`).join('') + '</div>'
                + (c.rows || []).map(r => `<div class="sw-cmp-r">`
                    + `<span class="sw-cmp-k">${swEsc(r[0])}</span>`
                    + `<span>${swRich(r[1] || '')}</span>`
                    + `<span>${swRich(r[2] || '')}</span></div>`).join('')
                + '</div>'
                + (c.same ? `<div class="sw-cmp-same">${swRich(c.same)}</div>` : '');
        } else {
            if (s.layout === 'pairs' && s.pairs) {
                inner = '<div class="sw-step-pairs">'
                    + (s.pairs || []).map(p => `<div class="sw-pair">`
                        + `<span class="sw-pair-k">${swEsc(p[0])}</span>`
                        + `<span>${swRich(p[1] || '')}</span></div>`).join('')
                    + '</div>';
            }
            if (s.body) inner += `<div class="sw-step-body">${swRich(s.body)}</div>`;
        }
        return `<div class="sw-step${s.layout ? ' sw-step-' + swEsc(s.layout) : ''}">
            <div class="sw-step-no">${s.no}</div>
            <div class="sw-step-main"><div class="sw-step-title">${swEsc(s.name)}</div>${inner}</div>
        </div>`;
    }).join('');
}

function swSyncViewBtns() {
    document.querySelectorAll('.sw-vbtn').forEach(b => b.classList.toggle('on', b.dataset.view === swView));
}

function swBind() {
    document.querySelectorAll('.sw-vbtn').forEach(b => {
        b.addEventListener('click', () => {
            swView = b.dataset.view;
            try { localStorage.setItem(SW_VIEW_KEY, swView); } catch (e) { /* ignore */ }
            swSyncViewBtns();
            swRender();
        });
    });
    const eb = document.getElementById('swExpandBtn');
    if (eb) eb.addEventListener('click', () => {
        const all = [...document.querySelectorAll('#swContent details.sw-card')];
        swExpandAll(!(all.length && all.every(d => d.open)));
    });
    document.addEventListener('click', e => {
        const c = e.target.closest ? e.target.closest('.sw-copy') : null;
        if (!c) return;
        e.preventDefault();
        e.stopPropagation();
        let txt = '';
        if (c.classList.contains('sw-copy-route')) {
            // 动线：按拼装顺序拼该类型所有 bank 的句子，连续编号
            const t = (SW.types || []).find(x => x.id === c.dataset.route);
            if (!t) return;
            let n = 0;
            txt = (t.banks || []).map(swBank).filter(Boolean).reduce((acc, b) => {
                (b.items || []).filter(x => !x.hidden).forEach(it => { acc.push((++n) + '. ' + swTopicFillText(it.en)); });
                return acc;
            }, []).join('\n');
        } else {
            const b = swBank(c.dataset.copy);
            if (!b) return;
            txt = b.items.map((it, i) => (i + 1) + '. ' + swTopicFillText(it.en)).join('\n');
        }
        const done = () => { c.textContent = '已复制'; setTimeout(() => { c.textContent = '复制'; }, 1200); };
        if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(txt).then(done, done);
        } else {
            const ta = document.createElement('textarea');
            ta.value = txt; document.body.appendChild(ta); ta.select();
            try { document.execCommand('copy'); } catch (err) { /* ignore */ }
            ta.remove(); done();
        }
    });
}

async function swInit() {
    const box = document.getElementById('swContent');
    await kwLoad();            // 范文重点短语：先就绪，首帧渲染就能点
    kwBind();
    swWBind();                 // 逐词点译（语境义优先）
    try {
        const [res, wres, cres] = await Promise.all([
            fetch('data/small_writing.json', { cache: 'no-cache' }),
            fetch('data/writing_words.json', { cache: 'no-cache' }).catch(() => null),
            fetch('data/sw_ctx.json', { cache: 'no-cache' }).catch(() => null)
        ]);
        SW = await res.json();
        try { SW_CTX = cres && cres.ok ? (await cres.json()).ctx || null : null; } catch (e3) { SW_CTX = null; }
        if (wres && wres.ok) {
            try {
                const wd = await wres.json();
                const g = (wd.groups || []).find(x => x.id === 'lettertopic');
                swTopicWords = ((g && g.items) || []).map(x => ({
                    en: String(x.en || ''), cn: String(x.cn || ''), sub: String(x.sub || '')
                }));
            } catch (e2) { swTopicWords = null; }
        }
    } catch (e) {
        if (box) box.innerHTML = '<p style="color:var(--text-light)">数据加载失败，请刷新重试</p>';
        return;
    }
    const m = SW.meta || {};
    const t = document.getElementById('swTitle');
    if (t && m.title) t.textContent = '📝 ' + m.title;
    const d = document.getElementById('swDesc');
    if (d) d.innerHTML = swEsc(m.desc || '');
    document.title = (m.title || '小作文') + ' - 英语真题精翻';
    try { swView = localStorage.getItem(SW_VIEW_KEY) || 'type'; } catch (e) { swView = 'type'; }
    if (['type', 'theme', 'part'].indexOf(swView) < 0) swView = 'type';
    swMkLoad();          // 载入已存的划词高亮 + 行批注（此前漏调会被空数组覆盖，2026-09-22 修复）
    swBuildKeyMap();
    swRenderLegend();
    swRenderSteps();
    swFuncRender();
    swDrillBind();
    swRenderStats();
    swRenderGuide();
    swRenderDecisions();
    swSyncViewBtns();
    swRender();
    swLetterInit();
    swDrillRender();
    swBind();
    swTocBind();
    swTocSpy();
    const st = document.getElementById('swStudy');
    if (st && SW.study) st.innerHTML = '📌 <b>怎么用</b>：' + swEsc(SW.study);
    const n = document.getElementById('swMkCount');
    if (n) n.textContent = String(swMarks.length);
    swHlBind();
    swNavHVar();
    window.addEventListener('resize', swNavHVar);
    window.addEventListener('navheightchange', () => { swNavHVar(); swTocSpy(); });
}


/* ==================== 功能句骨架 + 弹药池（2026-12-02，照大作文 wrSectionCard 格式） ====================
   真源 tools/small_writing_extra.py 的 FUNC_CARDS → data/small_writing.json 的 func_cards。
   每张卡 = 一段必背骨架 + 分类弹药句池；句池默认全展开，纯展示不写 swKeyMap（不影响划词键位）。
   骨架可为多套（card.skeletons），tab 标名字切换、按 card.id 记住选择；只有一套时用 skeleton。 */
const SW_SKEL_SEL_KEY = 'sw_skel_sel_v1';
function swSkelSelected(card, count) {
    let raw = {};
    try { raw = JSON.parse(localStorage.getItem(SW_SKEL_SEL_KEY) || '{}') || {}; } catch (e) {}
    const i = Number(raw[card.id]);
    return Number.isInteger(i) && i >= 0 && i < count ? i : 0;
}
function swSkelSave(cardId, i) {
    let raw = {};
    try { raw = JSON.parse(localStorage.getItem(SW_SKEL_SEL_KEY) || '{}') || {}; } catch (e) {}
    raw[cardId] = i;
    try { localStorage.setItem(SW_SKEL_SEL_KEY, JSON.stringify(raw)); } catch (e) {}
}
/** 骨架区 HTML：多套给 tab + 提示，单套照旧。sel 为当前下标 */
function swSkelHtml(card, sel) {
    const list = card.skeletons && card.skeletons.length ? card.skeletons : null;
    if (!list) {
        const sk = card.skeleton || {};
        return '<div class="wr-tpl-bar"><span class="wr-tpl-tag">⭐ 必背骨架（背熟这段，结构就稳了）</span></div>'
            + '<div class="sw-skel-en">' + swFuncPh(sk.en, sk.def) + '</div><div class="wr-cn">' + swFuncPh(sk.cn, sk.def) + '</div>';
    }
    const sk = list[sel] || list[0];
    const tabs = list.map((s, i) => '<button type="button" class="sw-skel-tab' + (i === sel ? ' on' : '')
        + '" data-skel-card="' + swEsc(card.id) + '" data-skel-i="' + i + '" title="' + swEsc(s.tip || s.name) + '">'
        + swEsc(s.name) + '</button>').join('');
    return '<div class="wr-tpl-bar"><span class="wr-tpl-tag">⭐ 必背骨架 · 挑一套背</span></div>'
        + '<div class="sw-skel-tabs">' + tabs + '</div>'
        + (sk.tip ? '<div class="sw-skel-tip">' + swEsc(sk.tip) + '</div>' : '')
        + '<div class="sw-skel-en">' + swFuncPh(sk.en, sk.def) + '</div><div class="wr-cn">' + swFuncPh(sk.cn, sk.def) + '</div>';
}
function swFuncRender() {
    const box = document.getElementById('swFuncCards');
    if (!box || !SW || !SW.func_cards || !SW.func_cards.length) return;
    box.innerHTML = SW.func_cards.map(card => {
        const pool = (card.pool || []).filter(s => !s.hidden);
        const groups = (card.pool_groups || []).filter(g => pool.some(s => s.cat === g.name));
        // 通用优先（2026-12-18）：★★★ 通用 → ★★ 常用 → ★ 专场；同星再按 rank 升序
        const byGeneral = (a, b) => ((b.freq || 0) - (a.freq || 0)) || ((a.rank || 99) - (b.rank || 99));
        const rest = pool.filter(s => !groups.some(g => g.name === s.cat)).sort(byGeneral);
        let no = 0;
        const sentItem = s => `
            <li class="wr-sent">
                <div class="wr-sent-en"><span class="wr-sent-no">${++no}</span>${s.freq ? `<span class="wr-freq">${'★'.repeat(s.freq)}</span>` : ''}${s.tag ? `<span class="wr-tag">${swEsc(s.tag)}</span>` : ''}<span class="wr-sent-txt">${swFuncPh(s.en, s.def)}</span></div>
                <div class="wr-sent-cn">${swFuncPh(s.cn, s.def)}</div>
            </li>`;
        const groupHtml = g => {
            const list = pool.filter(s => s.cat === g.name).sort(byGeneral);
            return `<div class="wr-pool-group">
                        <div class="wr-pool-head"><span class="wr-pool-name">${swEsc(g.name)}</span>${g.desc ? `<span class="wr-pool-desc">${swEsc(g.desc)}</span>` : ''}<span class="wr-pool-n">${list.length}</span></div>
                        <ol class="wr-sent-list">${list.map(sentItem).join('')}</ol>
                    </div>`;
        };
        const poolHtml = groups.map(groupHtml).join('')
            + (rest.length ? `<div class="wr-pool-group"><div class="wr-pool-head"><span class="wr-pool-name">其他</span><span class="wr-pool-n">${rest.length}</span></div><ol class="wr-sent-list">${rest.map(sentItem).join('')}</ol></div>` : '');
        // 分类思路链：第二段主体卡有 idea_groups，前置到骨架之前（对齐大作文 para2_why 5 条万能原因，2026-12-17）
        const ideaGroups = card.idea_groups || [];
        const ideaHtml = ideaGroups.length ? `<div class="wr-ideas wr-ideas-top">
            <div class="wr-uni-head"><span class="wr-uni-badge">⭐ 优先背</span><span class="wr-uni-title">第二段 · ${ideaGroups.length} 类思路链</span><span class="wr-uni-sub">先背熟这 ${ideaGroups.length} 类思路链，再去下面骨架和句池挑句子</span></div>
            <div class="wr-ideas-grid">${ideaGroups.map(g => `<div class="wr-idea-group">
                <div class="wr-idea-name">${swEsc(g.name)}</div>
                <div class="wr-idea-lines">${(g.lines || []).map(x => `<span class="wr-idea-line">${swEsc(x)}</span>`).join('')}</div>
            </div>`).join('')}</div>
        </div>` : '';
        // 第一段顶部：⭐ 优先背 · 万能开头公式（2026-12-18）
        const prio = card.priority_block;
        const prioHtml = prio ? `<div class="wr-uni wr-prio">
            <div class="wr-uni-head"><span class="wr-uni-badge">${swEsc(prio.badge || '⭐ 优先背')}</span><span class="wr-uni-title">${swEsc(prio.title || '')}</span>${prio.sub ? `<span class="wr-uni-sub">${swEsc(prio.sub)}</span>` : ''}</div>
            <ol class="wr-uni-list">${(prio.lines || []).map((x, i) => `<li class="wr-uni-item"><span class="wr-uni-no">${i + 1}</span><span>${swEsc(x)}</span></li>`).join('')}</ol>
        </div>` : '';
        const skCount = (card.skeletons || []).length;
        const skSel = swSkelSelected(card, skCount || 1);
        return `
        <section class="wr-card sw-func-card" id="${swEsc(card.id)}">
            <div class="wr-card-head">
                <div class="wr-card-head-txt">
                    <h3 class="wr-card-title">${swEsc(card.title)}</h3>
                    ${card.subtitle ? `<div class="wr-card-sub">${swEsc(card.subtitle)}</div>` : ''}
                    <div class="wr-badges">
                        <span class="wr-badge wr-badge-must">⭐ 必背骨架 ${skCount || 1} 套</span>
                        <span class="wr-badge wr-badge-ammo">⚡ 弹药 ${pool.length} 句</span>
                    </div>
                </div>
            </div>
            ${prioHtml}
            ${ideaHtml}
            <div class="wr-tpl" data-skel-box="${swEsc(card.id)}">${swSkelHtml(card, skSel)}</div>
            <div class="wr-sents">
                <div class="wr-sents-title">⚡ 弹药句池（挑 1~2 句接在骨架后面，共 ${pool.length} 句${groups.length ? ` · 分 ${groups.length} 类` : ''}）
                    <span class="wr-sents-legend"><b>★★★</b> 通用 · 跨话题都能接，优先挑；<b>★★</b> 常用；<b>★</b> 专场${groups.length ? '；<b>挑法</b> 先扫「建议·三步法」，再进题目所属那一类' : ''}</span>
                </div>
                ${poolHtml}
            </div>
        </section>`;
    }).join('');
}

/* 骨架切换：冒泡委托，只重绘该卡的 .wr-tpl，句池 DOM 与划词键位一律不动 */
if (typeof document !== 'undefined') {
    document.addEventListener('click', e => {
        if (!e.target || !e.target.closest) return;
        const tab = e.target.closest('.sw-skel-tab');
        if (!tab) return;
        const cardId = tab.getAttribute('data-skel-card');
        const i = Number(tab.getAttribute('data-skel-i'));
        const card = ((SW && SW.func_cards) || []).find(c => c.id === cardId);
        if (!card || !card.skeletons || !card.skeletons[i]) return;
        swSkelSave(cardId, i);
        const box = tab.closest('.wr-tpl');
        if (box) box.innerHTML = swSkelHtml(card, i);
    });
}

/* ==================== 第二段 50 句 · 讲义高频句清单（背诵主入口） ====================
   只读 data.sentence50 的 9 组句子；占位符按当前信型的 topic_def / defs 自动填词
   （用户点芯片选过的词优先）。纯展示：不写 swKeyMap、不挂 data-k。 */
const SW_DRILL_CN_KEY = 'sw_drill_cn_v1';
const SW_DRILL_FILL_KEY = 'sw_drill_fill_v1';
let swDrillCn = false, swDrillFill = false;

/** 把英文里的 {{token}} 变成可点填空（默认遮住，点开显示）；非填空态正常显示芯片 */
function swDrillEn(en, defs) {
    const own = defs || {};
    return String(en == null ? '' : en).split(/(\{\{[^}]+\}\})/g).map(seg => {
        const m = /^\{\{([^}]+)\}\}$/.exec(seg);
        if (!m) return swEsc(seg);
        const tok = m[1];
        // 用户点芯片选的词 > 当前信型默认词 > 全局默认词
        const v = swFillValue(tok) || own[tok] || (SW && SW.func_defaults && SW.func_defaults[tok]);
        const filled = !!(v && String(v.en || '').trim());
        const cls = 'sw-drill-ph sw-fill-ph' + (tok === 'topic' ? ' sw-topic-ph' : '') + (filled ? ' is-filled' : '');
        const title = filled
            ? '当前：' + v.en + ' · 点击更换或恢复 {{' + tok + '}}'
            : '点这里填 {{' + tok + '}}';
        return '<span class="' + cls + '" data-sw-token="' + swEsc(tok) + '"'
            + (tok === 'topic' ? ' data-sw-topic="1"' : '')
            + ' tabindex="0" role="button" title="' + swEsc(title) + '">'
            + swEsc(filled ? v.en : tok) + '</span>';
    }).join('');
}

/** 讲义「第二段 50 个高频句」：按 data.sentence50 的 9 个功能组直出 */
function swDrillGroups() {
    const s50 = SW && SW.sentence50;
    if (!(s50 && s50.groups && s50.groups.length)) return [];
    return s50.groups.map(g => ({
        title: g.title,
        rows: (g.items || []).map(it => ({ it: it, key: 's50#' + it.no }))
    }));
}

function swDrillRender() {
    const box = document.getElementById('swDrill');
    if (!box || !SW) return;
    const groups = swDrillGroups();
    const cnt = g => (g.subs ? g.subs.reduce((s, x) => s + x.rows.length, 0) : (g.rows || []).length);
    const total = groups.reduce((n, g) => n + cnt(g), 0);
    const ty = (SW.types || []).find(x => x.id === swType) || {};
    const L = (SW.letters || {})[swType] || {};
    const td = L.topic_def;
    let h = '<div class="sw-drill-sum">共 <b>' + total + '</b> 句 · 讲义 9 个功能组 · 当前题型 <b>'
        + swEsc(ty.name || swType) + '</b>' + (td ? '，{{topic}}＝<b>' + swEsc(td.en) + '</b>' : '')
        + ' · 第二段挑 <b>2~3</b> 句塞进骨架，不必全背</div>';
    h += '<div class="sw-drill-ctrl sw-drill-types"><span>按信型填词：</span>'
        + (SW.types || []).map(t => '<button type="button" class="sw-vbtn sw-drill-type'
            + (t.id === swType ? ' on' : '') + '" data-t="' + swEsc(t.id) + '">' + swEsc(t.name) + '</button>').join('')
        + '</div>';
    const defs = swLetterDefs();
    h += groups.map(g => {
        const subs = g.subs || [{ title: '', rows: g.rows || [] }];
        return '<details class="sw-drill-grp" open>'
            + '<summary><span class="sw-drill-gt">' + swEsc(g.title) + '</span>'
            + '<span class="sw-drill-gn">' + cnt(g) + ' 句</span></summary>'
            + subs.map(s => {
                const start = (s.rows[0] && s.rows[0].it && s.rows[0].it.no) || 1;
                return '<div class="sw-drill-sub">'
                    + (s.title ? '<div class="sw-drill-sub-t">' + swEsc(s.title) + '</div>' : '')
                    + '<ol class="sw-drill-list" start="' + start + '">' + s.rows.map(r => '<li class="sw-drill-line">'
                        + '<div class="sw-drill-en">' + swDrillEn(r.it.en, defs) + '</div>'
                        + '<div class="sw-drill-cn">' + swPh(r.it.cn || '', defs) + '</div>'
                        + '</li>').join('') + '</ol></div>';
            }).join('')
            + '</details>';
    }).join('');
    box.innerHTML = h;
    swDrillApply();
}

/** 应用中文显隐 + 填空遮罩状态（纯 class 切换，不重写 DOM，保留已点开的填空） */
function swDrillApply() {
    const box = document.getElementById('swDrill');
    if (box) box.classList.toggle('show-cn', swDrillCn);
    document.body.classList.toggle('sw-drill-on', swDrillFill);
    const cb = document.getElementById('swDrillCnBtn');
    const fb = document.getElementById('swDrillFillBtn');
    if (cb) { cb.textContent = swDrillCn ? '隐藏中文' : '显示中文'; cb.classList.toggle('on', swDrillCn); cb.setAttribute('aria-pressed', String(swDrillCn)); }
    if (fb) { fb.textContent = swDrillFill ? '退出填空' : '填空自测'; fb.classList.toggle('on', swDrillFill); fb.setAttribute('aria-pressed', String(swDrillFill)); }
}

function swDrillBind() {
    const cb = document.getElementById('swDrillCnBtn');
    const fb = document.getElementById('swDrillFillBtn');
    if (cb) cb.addEventListener('click', () => {
        swDrillCn = !swDrillCn;
        try { localStorage.setItem(SW_DRILL_CN_KEY, swDrillCn ? '1' : '0'); } catch (e) {}
        swDrillApply();
    });
    if (fb) fb.addEventListener('click', () => {
        swDrillFill = !swDrillFill;
        try { localStorage.setItem(SW_DRILL_FILL_KEY, swDrillFill ? '1' : '0'); } catch (e) {}
        if (!swDrillFill) document.querySelectorAll('#swDrill .sw-drill-ph.on').forEach(x => x.classList.remove('on'));
        swDrillApply();
    });
    const box = document.getElementById('swDrill');
    if (box) box.addEventListener('click', e => {
        if (!e.target.closest) return;
        const tb = e.target.closest('.sw-drill-type');
        if (tb) {
            const t = tb.dataset.t;
            if (!t || t === swType) return;
            swType = t;
            swVariant = '';
            try { localStorage.setItem(SW_TYPE_KEY, swType); } catch (e2) { /* ignore */ }
            swLetterTabs();
            swVariantTabs();
            swLetterRender();
            swDrillRender();
            return;
        }
        const ph = e.target.closest('.sw-drill-ph');
        if (ph && swDrillFill) ph.classList.toggle('on');
    });
    try { swDrillCn = localStorage.getItem(SW_DRILL_CN_KEY) === '1'; } catch (e) {}
    try { swDrillFill = localStorage.getItem(SW_DRILL_FILL_KEY) === '1'; } catch (e) {}
}

/* ==================== 顶部指标 ==================== */
function swRenderStats() {
    const box = document.getElementById('swStats');
    const s = SW.stats;
    if (!box || !s) return;
    const chips = [
        ['total', s.items + ' 句', '句库总量（' + s.banks + ' 组）'],
        ['core', '⭐⭐ 骨架 ' + s.core + ' 句', '任何一封信都要用 · 共 ' + s.core_words + ' 词'],
        ['must', '⭐ 必背 ' + s.must + ' 句', '每类型 2 句 · 共 ' + s.must_words + ' 词'],
        ['ammo', '⚡ 弹药 ' + s.ammo + ' 句', '不用背，写的时候现挑'],
        ['days', ((s.core_words + s.must_words) / 30).toFixed(1) + ' 词/天', '按 30 天背完 ⭐/⭐⭐ 算'],
        ['guide', s.guide + ' 年真题', '2010–2026 英语二 A 节'],
    ];
    box.innerHTML = chips.map(c =>
        '<div class="sw-chip c-' + c[0] + '" title="' + swEsc(c[2]) + '">' + swEsc(c[1]) + '</div>').join('');
}

/* ==================== 真题适配表 ==================== */
function swRenderGuide() {
    const box = document.getElementById('swGuide');
    if (!box || !SW.guide) return;
    box.innerHTML = '<table class="sw-gtable"><thead><tr>'
        + '<th>年份</th><th>题型</th><th>题目主题</th><th>该挑哪些句</th></tr></thead><tbody>'
        + SW.guide.map(r => '<tr>'
            + '<td class="sw-gy">' + swEsc(r.year) + '</td>'
            + '<td><span class="sw-gtag">' + swEsc(r.type) + '</span></td>'
            + '<td class="sw-gtop">' + swEsc(r.topic)
            + (r.aid ? ' <a class="sw-glink" href="article.html?id=' + encodeURIComponent(r.aid) + '" title="看题目原文">原文</a>' : '')
            + '</td>'
            + '<td class="sw-ghint">' + swRich(r.hint) + '</td>'
            + '</tr>').join('')
        + '</tbody></table>';
}

/* ==================== 选句决策 ==================== */
function swRenderDecisions() {
    const box = document.getElementById('swDecisions');
    if (!box || !SW.decisions) return;
    box.innerHTML = SW.decisions.map((x, i) => '<div class="sw-dec">'
        + '<div class="sw-dec-q"><span class="sw-dec-no">' + (i + 1) + '</span>' + swEsc(x.q) + '</div>'
        + '<div class="sw-dec-a">' + swRich(x.a) + '</div>'
        + '</div>').join('');
}

/* ==================== 悬浮目录（左侧，同大作文） ==================== */
const SW_TOC_KEY = 'sw_toc_fold';
const SW_TOC_NARROW = 1180;

function swTocItems() {
    const items = [];
    const push = (lv, id, text) => { if (document.getElementById(id)) items.push({ lv: lv, id: id, text: text }); };
    push(1, 'swLetterBlock', '整信背诵');
    (SW && SW.func_cards || []).forEach(c => push(1, c.id, c.title.replace('小作文 · ', '')));
    push(1, 'swDrillBlock', '第二段 50 句');
    push(1, 'swLegend', '占位符图例');
    push(1, 'swStepsTitle', '小作文怎么拼');
    push(1, 'swGuideBlock', '真题适配表');
    push(1, 'swDecisionsTitle', '选句决策');
    push(1, 'swBankBlock', '句子库 · 拆分检索');
    document.querySelectorAll('#swContent h2.sw-h2').forEach(h => {
        if (swTocHidden(h)) return;   // 在收起的折叠区里 → 不进目录
        items.push({ lv: 1, id: h.id, text: h.textContent.trim() });
        let n = h.nextElementSibling;
        while (n && n.tagName !== 'H2') {
            if (n.classList && n.classList.contains('sw-card') && n.id && !swTocHidden(n)) {
                const ct = n.querySelector('.sw-card-title');
                if (ct) items.push({ lv: 2, id: n.id, text: ct.textContent.trim() });
            }
            n = n.nextElementSibling;
        }
    });
    return items;
}

/** 元素是否被收起的 <details> 藏住（details 自身与其 summary 永远可见，不算） */
function swTocHidden(el) {
    const cd = el.closest ? el.closest('details:not([open])') : null;
    if (!cd || cd === el) return false;
    return !(el.tagName === 'SUMMARY' && el.parentElement === cd);
}

function swTocBuild() {
    const list = document.getElementById('swTocList');
    if (!list) return;
    const items = swTocItems();
    list.innerHTML = items.map(x =>
        '<a class="lv' + x.lv + '" href="#' + swEsc(x.id) + '" data-target="' + swEsc(x.id) + '">' + swEsc(x.text) + '</a>').join('');
    swTocApplyFold(localStorage.getItem(SW_TOC_KEY) === '1' || window.innerWidth <= SW_TOC_NARROW);
    swTocSpy();
}

function swTocSpy() {
    const list = document.getElementById('swTocList');
    if (!list) return;
    const links = Array.prototype.slice.call(list.querySelectorAll('a[data-target]'));
    const top = swNavH() + 24;
    let cur = null;
    for (const a of links) {
        const el = document.getElementById(a.dataset.target);
        if (!el || swTocHidden(el)) continue;   // 收起的目标不参与高亮
        if (el.getBoundingClientRect().top <= top) cur = a; else break;
    }
    if (!cur) cur = links[0];
    links.forEach(a => a.classList.toggle('on', a === cur));
    if (cur && list.scrollHeight > list.clientHeight + 4) {
        const r = cur.getBoundingClientRect(), lr = list.getBoundingClientRect();
        if (r.top < lr.top || r.bottom > lr.bottom) list.scrollTop += r.top - lr.top - 24;
    }
}

function swTocApplyFold(folded) {
    document.body.classList.toggle('wr-toc-folded', !!folded);
    try { localStorage.setItem(SW_TOC_KEY, folded ? '1' : '0'); } catch (e) { /* ignore */ }
    if (folded) swTocClose();
}

function swTocToggleFold() { swTocApplyFold(!document.body.classList.contains('wr-toc-folded')); }

function swTocOpen() {
    if (window.innerWidth <= SW_TOC_NARROW) {
        document.body.classList.add('wr-toc-open');
        const m = document.getElementById('swTocMask');
        if (m) m.hidden = false;
    } else {
        swTocApplyFold(false);
    }
}

function swTocClose() {
    document.body.classList.remove('wr-toc-open');
    const m = document.getElementById('swTocMask');
    if (m) m.hidden = true;
}

function swTocGo(id) {
    const el = document.getElementById(id);
    if (!el) return;
    const y = el.getBoundingClientRect().top + window.scrollY - swNavH() - 12;
    window.scrollTo({ top: y < 0 ? 0 : y, behavior: 'smooth' });
    try { history.replaceState(null, '', '#' + id); } catch (e) { /* ignore */ }
    if (window.innerWidth <= SW_TOC_NARROW) swTocClose();
}

function swTocBind() {
    const list = document.getElementById('swTocList');
    if (list) {
        list.addEventListener('click', e => {
            const a = e.target.closest ? e.target.closest('a[data-target]') : null;
            if (!a) return;
            e.preventDefault();
            swTocGo(a.dataset.target);
        });
    }
    window.addEventListener('scroll', () => { swTocSpy(); }, { passive: true });
    window.addEventListener('resize', () => { swTocSpy(); });
    // 参考区/句子库的 <details> 展开收起时，目录随之增删条目
    document.querySelectorAll('.sw-page details').forEach(d =>
        d.addEventListener('toggle', () => swTocBuild()));
}

/* ==================== 正文划词高亮 + 行批注（浮条交互，照搬 408 notes 页） ==================== */
const SW_MK_KEY = 'sw_mk_v1';
const SW_ANNO_KEY = 'sw_anno_v1';
/** 高亮存的是块内字符偏移；填进主题词后块内文字长度变了，必须分桶存，
   否则切回模板或换词时老高亮会错位。模板态仍用老 key，老数据不丢。 */
function swMkKey() { return swTopic ? (SW_MK_KEY + '_t_' + encodeURIComponent(swTopic.en)) : SW_MK_KEY; }
const SW_HL_COLORS = ['yellow', 'green', 'blue', 'pink'];
const SW_HL_CN = { yellow: '黄色', green: '绿色', blue: '蓝色', pink: '粉色' };
const SW_MK_SEL = '.sw-line, .sw-note, .sw-ls';   // .sw-ls = 整信正文的句 span（作文排版）
let swMarks = [];        // 高亮 [{ c: 正文块序号, s: 起, e: 止, k: 颜色名 }]
let swAnnos = {};        // 行批注 { 正文块序号: 文本 }
let swHlBar = null;      // 划词浮条
let swHlTimer = null;

function swMkLoad() {
    try { swMarks = JSON.parse(localStorage.getItem(swMkKey()) || '[]') || []; }
    catch (e) { swMarks = []; }
    if (!Array.isArray(swMarks)) swMarks = [];
    const LEGACY = { y: 'yellow', g: 'green', b: 'blue', p: 'pink' };
    swMarks = swMarks.filter(m => m && typeof m.c === 'number')
        .map(m => ({ c: m.c, s: m.s, e: m.e, k: SW_HL_COLORS.includes(m.k) ? m.k : (LEGACY[m.k] || 'yellow') }));
    try { swAnnos = JSON.parse(localStorage.getItem(SW_ANNO_KEY) || '{}') || {}; }
    catch (e) { swAnnos = {}; }
    if (!swAnnos || typeof swAnnos !== 'object' || Array.isArray(swAnnos)) swAnnos = {};
}

function swMkSave() {
    try { localStorage.setItem(swMkKey(), JSON.stringify(swMarks)); } catch (e) { /* ignore */ }
    const c = document.getElementById('swMkCount');
    if (c) c.textContent = String(swMarks.length);
    const b = document.getElementById('swMkClearBtn');
    if (b) b.hidden = !swMarks.length;
}

function swAnnoSave() {
    try { localStorage.setItem(SW_ANNO_KEY, JSON.stringify(swAnnos)); } catch (e) { /* ignore */ }
}

/** 可高亮正文块：一次 DFS 收集（命中即收、不再下钻，天然去掉嵌套），按文档序编号 data-mk */
function swMkBlocks() {
    const out = [];
    (function walk(node) {
        for (const el of node.children) {
            if (el.matches(SW_MK_SEL)) { out.push(el); continue; }
            walk(el);
        }
    })(document.body);
    for (const el of out) {
        const k = (el.dataset && el.dataset.k) || null;
        el.setAttribute('data-mk', String(k ? swKeyIdxOf(k) : swKeyNext++));
    }
    return out;
}

function swMkBlockOf(node) {
    const el = node && node.nodeType === 3 ? node.parentElement : node;
    return (el && el.closest) ? el.closest('[data-mk]') : null;
}

function swInAnno(node) {
    const el = node && node.nodeType === 3 ? node.parentElement : node;
    return !!(el && el.closest && el.closest('.wr-anno, .hl-toolbar'));
}

/** 块内全部 Text 节点 → [{node, start, len}]（按文档序，start = 块内字符偏移） */
function swMkTexts(el) {
    const tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    const out = []; let acc = 0;
    while (tw.nextNode()) {
        const n = tw.currentNode;
        out.push({ node: n, start: acc, len: n.data.length });
        acc += n.data.length;
    }
    return out;
}

function swMkOffset(texts, node, off) {
    for (const t of texts) if (t.node === node) return t.start + off;
    return null;
}

function swMkAt(texts, off) {
    for (const t of texts) {
        if (off <= t.start + t.len) return { node: t.node, off: off - t.start };
    }
    const last = texts[texts.length - 1];
    return last ? { node: last.node, off: last.len } : null;
}

function swMkRange(el, s, e) {
    const texts = swMkTexts(el);
    const a = swMkAt(texts, s), b = swMkAt(texts, e);
    if (!a || !b) return null;
    if (a.node === b.node && a.off === b.off) return null;
    const r = document.createRange();
    r.setStart(a.node, a.off);
    r.setEnd(b.node, b.off);
    return r;
}

/** 当前选区 → { block, i, s, e }；失败时返回 { err } */
function swMkSelInfo() {
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed || !sel.rangeCount) return { err: 'none' };
    const r = sel.getRangeAt(0);
    const b1 = swMkBlockOf(r.startContainer), b2 = swMkBlockOf(r.endContainer);
    if (!b1 || !b2 || b1 !== b2) return { err: 'none' };
    const texts = swMkTexts(b1);
    const s = swMkOffset(texts, r.startContainer, r.startOffset);
    const e = swMkOffset(texts, r.endContainer, r.endOffset);
    if (s == null || e == null || e <= s) return { err: 'none' };
    return { block: b1, i: parseInt(b1.getAttribute('data-mk'), 10), s, e, range: r };
}

function swMkUnwrap(mk) {
    const f = document.createDocumentFragment();
    while (mk.firstChild) f.appendChild(mk.firstChild);
    if (mk.parentNode) mk.replaceWith(f);
}

/** 重建单个块内的高亮 */
function swMkPaint(block, i) {
    block.querySelectorAll('mark.note-hl').forEach(swMkUnwrap);
    swMarks.filter(m => m.c === i).sort((a, b) => a.s - b.s).forEach(m => {
        const r = swMkRange(block, m.s, m.e);
        if (!r) return;
        const mk = document.createElement('mark');
        mk.className = 'note-hl note-hl-' + m.k;
        mk.dataset.start = String(m.s);
        mk.dataset.color = m.k;
        mk.title = '点击可取消这处高亮';
        try { mk.appendChild(r.extractContents()); r.insertNode(mk); } catch (e) { /* 越界忽略 */ }
    });
}

/** 全页重建：高亮 + 批注（渲染后 / 载入时调用） */
function swRestoreAll() {
    document.querySelectorAll('mark.note-hl').forEach(swMkUnwrap);
    document.querySelectorAll('.wr-anno').forEach(x => x.remove());
    const blocks = swMkBlocks();
    const dirty = {};
    swMarks.forEach(m => { dirty[m.c] = 1; });
    blocks.forEach(b => {
        const i = parseInt(b.getAttribute('data-mk'), 10);
        if (dirty[i]) swMkPaint(b, i);
    });
    const byIdx = {};
    blocks.forEach(b => { byIdx[b.getAttribute('data-mk')] = b; });
    Object.keys(swAnnos).forEach(k => {
        if (swAnnos[k] && byIdx[k]) swAnnoRender(parseInt(k, 10), byIdx[k], swAnnos[k]);
    });
    swMkSave();
}

/* ---------- 上色 / 取消 ---------- */

function swHlApply(color) {
    const sr = swMkSelInfo();
    if (sr.err) { swHlBarHide(); return; }
    swMarks = swMarks.filter(m => !(m.c === sr.i && m.s < sr.e && sr.s < m.e));   // 重叠的先去掉
    swMarks.push({ c: sr.i, s: sr.s, e: sr.e, k: color });
    swRestoreAll();   // 同一句可能在多处渲染（按类型视图的共用卡），整页重绘保证一致
    swMkSave();
    swHideHlToolbar();
    const s = window.getSelection(); if (s) s.removeAllRanges();
}

/** 取消选区起点所在那处高亮 */
function swHlCancelAt(node) {
    const el = node && node.nodeType === 3 ? node.parentElement : node;
    const mk = (el && el.closest) ? el.closest('mark.note-hl') : null;
    if (!mk) return false;
    swHlRemoveMark(mk);
    return true;
}

function swHlRemoveMark(mk) {
    const block = mk.closest('[data-mk]');
    if (!block) return;
    const i = parseInt(block.getAttribute('data-mk'), 10);
    const s = parseInt(mk.dataset.start, 10);
    const k = mk.dataset.color;
    swMarks = swMarks.filter(m => !(m.c === i && m.s === s && m.k === k));
    swRestoreAll();   // 同上：整页重绘
    swMkSave();
}

async function swMkClearAll() {
    if (!swMarks.length) return;
    if (typeof confirmAsync === 'function' && !(await confirmAsync('清除本页全部划词高亮？', { danger: true }))) return;
    swMarks = [];
    try { localStorage.removeItem(swMkKey()); } catch (e) { /* ignore */ }
    document.querySelectorAll('mark.note-hl').forEach(swMkUnwrap);
    swMkSave();
}

/* ---------- 划词浮条（408 同款：4 色 + 📝批注 + ✕） ---------- */

function swHideHlToolbar() { if (swHlBar) { swHlBar.remove(); swHlBar = null; } }

/** 取选区位置：优先 Range 自带 rect，取不到（如 jsdom / 空选区）就退回起点元素 */
function swRectOf(range) {
    let rect = null;
    try { rect = range.getBoundingClientRect(); } catch (e) { rect = null; }
    if (!rect || (!rect.width && !rect.height)) {
        const n = range.startContainer;
        const el = n && n.nodeType === 1 ? n : (n && n.parentElement);
        if (el && el.getBoundingClientRect) rect = el.getBoundingClientRect();
    }
    return rect || { top: 0, bottom: 0, left: 0, width: 0, height: 0 };
}

/** 浮条定位：默认放选区上方，撞到导航栏/视口顶就翻到选区下方 */
function swHlBarPlace(bar, rect) {
    const bh = bar.offsetHeight, bw = bar.offsetWidth;
    const navH = swNavH();
    let top = window.scrollY + rect.top - bh - 8;
    if (rect.top - bh - 8 < navH + 6) top = window.scrollY + rect.bottom + 8;
    let left = window.scrollX + rect.left;
    const maxLeft = window.scrollX + document.documentElement.clientWidth - bw - 8;
    if (left > maxLeft) left = Math.max(window.scrollX + 8, maxLeft);
    bar.style.top = top + 'px';
    bar.style.left = left + 'px';
}

function swHlShowForSelection() {
    if (swHlBar && swHlBar.classList.contains('hl-cancel-only')) return;   // 别把「取消高亮」条顶掉
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed || !sel.rangeCount) { swHideHlToolbar(); return; }
    const r = sel.getRangeAt(0);
    if (swInAnno(r.startContainer) || swInAnno(r.endContainer)) { swHideHlToolbar(); return; }
    const sr = swMkSelInfo();
    if (sr.err) { swHideHlToolbar(); return; }
    swHideHlToolbar();
    const bar = document.createElement('div');
    bar.className = 'hl-toolbar';
    bar.innerHTML = SW_HL_COLORS.map(c =>
        '<span class="hl-dot hl-dot-' + c + '" data-color="' + c + '" title="' + SW_HL_CN[c] + '高亮"></span>').join('') +
        '<span class="hl-anno-btn" title="为这一行写批注">📝批注</span>' +
        '<span class="hl-cancel" title="取消这处高亮">✕</span>';
    document.body.appendChild(bar);
    swHlBar = bar;
    swHlBarPlace(bar, swRectOf(r));
    bar.addEventListener('mousedown', e => e.preventDefault());   // 按住不丢选区
    bar.querySelectorAll('.hl-dot').forEach(dot =>
        dot.addEventListener('click', () => swHlApply(dot.dataset.color)));
    bar.querySelector('.hl-anno-btn').addEventListener('click', () => swAnnoOpenFrom(r));
    bar.querySelector('.hl-cancel').addEventListener('click', () => {
        swHlCancelAt(r.startContainer);
        swHideHlToolbar();
    });
}

/** 点已有高亮 → 只显示「✕ 取消高亮」 */
function swHlShowCancelFor(mk) {
    clearTimeout(swHlTimer);
    swHideHlToolbar();
    const bar = document.createElement('div');
    bar.className = 'hl-toolbar hl-cancel-only';
    bar.innerHTML = '<span class="hl-cancel" title="取消高亮">✕ 取消高亮</span>';
    document.body.appendChild(bar);
    swHlBar = bar;
    swHlBarPlace(bar, mk.getBoundingClientRect());
    bar.addEventListener('mousedown', e => e.preventDefault());
    bar.querySelector('.hl-cancel').addEventListener('click', () => {
        swHlRemoveMark(mk);
        swHideHlToolbar();
    });
}

function swHlBind() {
    document.addEventListener('mouseup', () => {
        clearTimeout(swHlTimer);
        swHlTimer = setTimeout(swHlShowForSelection, 0);
    });
    document.addEventListener('mousedown', e => {
        if (swHlBar && !swHlBar.contains(e.target)) swHideHlToolbar();
    });
    document.addEventListener('click', e => {
        if (swInAnno(e.target)) return;
        const mk = e.target.closest ? e.target.closest('mark.note-hl') : null;
        if (mk) { e.stopPropagation(); swHlShowCancelFor(mk); }
    });
    window.addEventListener('scroll', () => { if (swHlBar) swHideHlToolbar(); }, { passive: true });
}

/* ---------- 行批注（点 📝批注：在该行正下方开编辑框，自动保存） ---------- */

/** 批注框挂到"行级"元素之后（避免插进 flex 行/表格单元格里破坏布局） */
function swAnnoAnchor(block) {
    return block;
}

function swAnnoRender(i, block, text) {
    const box = document.createElement('div');
    box.className = 'wr-anno';
    box.dataset.anno = String(i);
    box.innerHTML = '<div class="wr-anno-head">📝 我的批注<span class="wr-anno-hint">自动保存</span></div>' +
        '<textarea class="wr-anno-input" rows="2" placeholder="写给这一行的批注…（留空即删除）"></textarea>' +
        '<div class="wr-anno-ops"><button type="button" class="wr-anno-del">删除批注</button></div>';
    const ta = box.querySelector('textarea');
    ta.value = text || '';
    let timer = null;
    const commit = () => {
        const v = ta.value.trim();
        if (v) swAnnos[i] = v; else delete swAnnos[i];
        swAnnoSave();
    };
    ta.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(commit, 600); });
    ta.addEventListener('blur', () => { clearTimeout(timer); commit(); });
    box.querySelector('.wr-anno-del').addEventListener('click', () => {
        delete swAnnos[i];
        swAnnoSave();
        box.remove();
    });
    swAnnoAnchor(block).insertAdjacentElement('afterend', box);
    return box;
}

function swAnnoOpenFrom(range) {
    const block = swMkBlockOf(range.startContainer);
    const sel = window.getSelection(); if (sel) sel.removeAllRanges();
    swHideHlToolbar();
    if (!block) return;
    const i = parseInt(block.getAttribute('data-mk'), 10);
    let box = document.querySelector('.wr-anno[data-anno="' + i + '"]');
    if (!box) box = swAnnoRender(i, block, swAnnos[i] || '');
    if (box.scrollIntoView) box.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    const ta = box.querySelector('textarea');
    if (ta) ta.focus();
}


function swNavH() {
    const n = document.querySelector('.navbar');
    if (n && n.dataset.collapsed === '1') return 0;   // 顶栏收起后吸顶条贴顶，不留白带
    return n ? n.getBoundingClientRect().height : 56;
}

/** 顶栏实测高度写进 --nav-h（吸顶的视图切换条用它做 top） */
function swNavHVar() {
    const h = swNavH();
    document.documentElement.style.setProperty('--nav-h', (h < 20 ? 56 : h) + 'px');
}

if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', swInit);
else swInit();

