/* 英语二精翻 - 精读页：逐句渲染 + 词组优先下划线 + 释义弹卡 + 句子收藏 + 做题面板 */

const AID = new URLSearchParams(location.search).get('id') || '';
let article = null;
let vocabSet = new Set();      // 已在生词本的词
let favSet = new Set();        // 已收藏句子
let answerMap = {};            // {question_id: {user_answer, is_correct}}
let popEl = null;              // 当前释义弹卡

// ============ 正文文章标题：默认隐藏（防剧透），点击标题处才显示 ============
function toggleReadTitle() {
    const t = document.querySelector('.read-title');
    if (!t) return;
    showReadTitle(t.hidden);
}

/** 显示/隐藏正文文章标题（force=true 展开，false 收起） */
function showReadTitle(show) {
    const t = document.querySelector('.read-title');
    const ph = document.querySelector('.read-title-placeholder');
    if (!t) return;
    t.hidden = !show;
    if (ph) ph.style.display = show ? 'none' : '';
}

/** 作文范文中英切换 */
function toggleWritingDirCn(el) {
    const box = el.closest('.writing-directions');
    const cn = box && box.querySelector('.writing-directions-cn');
    if (!cn) return;
    cn.hidden = !cn.hidden;
    el.classList.toggle('open', !cn.hidden);
}

function toggleWritingCn(btn) {
    // 兼容两种容器：范文（.writing-sample）与全文参考译文（.translation-ref）
    const box = btn.closest('.writing-sample') || btn.closest('.translation-ref');
    if (!box) return;
    const cn = box.querySelector('.writing-sample-cn') || box.querySelector('.translation-ref-cn');
    if (!cn) return;
    const isRef = box.classList.contains('translation-ref');
    const show = cn.hidden;
    cn.hidden = !show;
    btn.textContent = (show ? '隐藏' : '显示') + (isRef ? '全文参考译文' : '中文译文');
}

/** 作文储备板块折叠切换 */
function toggleReserve(btn) {
    const body = btn.closest('.writing-reserve-sec').querySelector('.writing-reserve-body');
    const collapsed = body.classList.toggle('collapsed');
    btn.textContent = collapsed ? '展开' : '收起';
}

/** 模板套用示范（置于参考范文上方）：示范文 → 建议 → 关键句型 */
function applyHtml(ap, year, sid, type) {
    if (!ap || !ap.apply_en) return '';
    const mk = (typeof marksFor === 'function') ? marksFor(type, year) : null;
    const ann = t => annotatePhrases(t, sid || '');
    const bodyHtml = renderApplyBody(mk, ann) || `<div class="apply-en">${typeof wrWrapUpgrades === 'function' ? wrWrapUpgrades(ann(ap.apply_en)) : ann(ap.apply_en)}</div>`;
    const tips = (ap.tips || []).map(t => `<li>${esc(t)}</li>`).join('');

    return `<div class="writing-apply">
        <div class="wr-apply-head">
            <span class="rs-label">模板套用示范</span>
            <button class="writing-toggle" onclick="toggleApplyCn(this)">显示中文译文</button>
        </div>
        <div class="ap-note">用「作文模板」的句型套写本篇真题：<mark class="ap-slot">槽位词</mark>按题替换，<mark class="ap-own">自写处</mark>自己组织</div>
        <div class="apply-en">${bodyHtml}</div>
        <div class="apply-cn" hidden>${renderApplyCn(mk, ap.apply_cn)}</div>
        ${renderApplyMarks(mk)}
        ${tips ? `<div class="ap-sub">📝 套用建议</div><ul class="apply-tips">${tips}</ul>` : ''}
        ${renderSlotPhrases((mk && mk.slot_phrases) || ap.slot_phrases)}
        ${renderKeyPhrases((mk && mk.key_phrases) || ap.key_phrases)}
    </div>`;
}

/** 套用示范中文切换 */
function toggleApplyCn(btn) {
    const box = btn.closest('.writing-apply');
    const cn = box.querySelector('.apply-cn');
    const show = cn.hidden;
    cn.hidden = !show;
    btn.textContent = show ? '隐藏中文译文' : '显示中文译文';
}

/** 渲染作文储备板块（亮点词汇/必备表达/话题词汇等） */
function analysisHtml(r) {
    if (!r) return '';
    let html = '<div class="writing-analysis"><div class="rs-label">官方解析 · 审题与模板</div>';
    if (r.prompt) {
        html += reserveSec('解读要点', `<div class="reserve-text">${esc(r.prompt)}</div>`);
    }
    if (r.framework) {
        html += reserveSec('思路框架', `<div class="reserve-text">${esc(r.framework)}</div>`);
    }
    if (r.template) {
        html += reserveSec('应用模板', `<div class="reserve-text reserve-template">${esc(r.template)}</div>`);
    }
    html += '</div>';
    return html;
}

function reserveHtml(r) {
    if (!r || !Object.keys(r).length) return '';
    let html = '<div class="writing-reserve"><div class="rs-label">词汇储备</div>';
    if (r.highlights) {
        if (r.highlights.words && r.highlights.words.length) {
            html += reserveSec('亮点词汇', '<div class="reserve-grid">' + r.highlights.words.map(w =>
                `<span class="reserve-item"><span class="reserve-en">${esc(w[0])}</span><span class="reserve-cn">${esc(w[1])}</span></span>`).join('') + '</div>');
        }
        if (r.highlights.collocations && r.highlights.collocations.length) {
            html += reserveSec('必备搭配', '<div class="reserve-grid">' + r.highlights.collocations.map(w =>
                `<span class="reserve-item"><span class="reserve-en">${esc(w[0])}</span><span class="reserve-cn">${esc(w[1])}</span></span>`).join('') + '</div>');
        }
    }
    if (r.expressions && r.expressions.length) {
        html += reserveSec('必备表达', '<div class="reserve-grid">' + r.expressions.map(w =>
            `<span class="reserve-item"><span class="reserve-en">${esc(w[0])}</span><span class="reserve-cn">${esc(w[1])}</span></span>`).join('') + '</div>');
    }
    if (r.topic_notes) {
        html += reserveSec('话题表述补充', `<div class="reserve-text">${esc(r.topic_notes)}</div>`);
    }
    if (r.topic_vocab && r.topic_vocab.length) {
        html += reserveSec('话题词汇', '<div class="reserve-grid">' + r.topic_vocab.map(w =>
            `<span class="reserve-item"><span class="reserve-en">${esc(w[0])}</span><span class="reserve-cn">${esc(w[1])}</span></span>`).join('') + '</div>');
    }
    if (r.materials && r.materials.length) {
        html += reserveSec('写作素材积累', r.materials.map(m =>
            `<div class="reserve-material"><div class="reserve-en">${esc(m[0])}</div><div class="reserve-cn">${esc(m[1])}</div></div>`).join(''));
    }
    html += '</div>';
    return html;
}

/** 单个储备板块（带折叠标题栏） */
function reserveSec(title, inner) {
    return `<div class="writing-reserve-sec"><button class="writing-reserve-toggle" onclick="toggleReserve(this)">${title}<span class="reserve-caret">收起</span></button><div class="writing-reserve-body">${inner}</div></div>`;
}

// ============ 模式开关：精读 / 做题（存 localStorage） ============
function isQuizMode() {
    return localStorage.getItem('readMode') === 'quiz';
}

function renderModeSwitch() {
    const on = isQuizMode();
    document.body.classList.toggle('mode-read', !on);
    const btn = document.getElementById('modeSwitch');
    btn.classList.toggle('on', on);
    document.getElementById('modeState').textContent = on ? '开' : '关';
}

function toggleMode() {
    localStorage.setItem('readMode', isQuizMode() ? 'read' : 'quiz');
    renderModeSwitch();
}

// ============ 高亮难词开关（存 localStorage） ============
function isShowHard() {
    return localStorage.getItem('showHard') === '1';
}

function renderHardSwitch() {
    const on = isShowHard();
    document.body.classList.toggle('show-hard', on);
    const btn = document.getElementById('hardSwitch');
    if (btn) {
        btn.classList.toggle('on', on);
        document.getElementById('hardState').textContent = on ? '开' : '关';
    }
}

function toggleHard() {
    localStorage.setItem('showHard', isShowHard() ? '0' : '1');
    renderHardSwitch();
}

// ============ 信号染色：转折/因果/引导词/指代/插入语（规则层）+ 主干（struct 数据层） ============
const SIG_KEY_ON = 'sigColors';
const SIG_KEY_LAYERS = 'sigLayers';
const SIG_LAYERS_DEFAULT = { trunk: true, trans: true, caus: true, lead: true, ref: true, mod: true };
const TRUNK_ROLES = ['主语', '谓语', '宾语', '表语'];

function sigOn() {
    return localStorage.getItem(SIG_KEY_ON) !== '0';   // 默认全开
}
function sigLayers() {
    try { return { ...SIG_LAYERS_DEFAULT, ...(JSON.parse(localStorage.getItem(SIG_KEY_LAYERS) || '{}')) }; }
    catch (e) { return { ...SIG_LAYERS_DEFAULT }; }
}
function renderSigSwitch() {
    const st = document.getElementById('sigState');
    if (st) st.textContent = sigOn() ? '开' : '关';
}
function toggleSig() {
    localStorage.setItem(SIG_KEY_ON, sigOn() ? '0' : '1');
    renderSigSwitch();
    renderArticle();
    restoreCnAll();
}
function toggleSigLayer(k) {
    const L = sigLayers(); L[k] = !L[k];
    localStorage.setItem(SIG_KEY_LAYERS, JSON.stringify(L));
    renderArtSettings();
    renderArticle();
    restoreCnAll();
}

// 规则表：cls = 信号层；while 仅句首/标点后算让步；such 让位给 such as
const SIG_RULES = [
    { cls: 'mod', re: /\b(?:such as|including|for example|for instance)\b|,\s*says\s+[A-Z][A-Za-z.]+|,\s*said\s+[A-Z][A-Za-z.]+/gi },
    { cls: 'trans', re: /\b(?:however|but|yet|although|though|whereas|nevertheless|nonetheless|instead|rather than|even though|even if|in contrast|by contrast|while)\b/gi },
    { cls: 'caus', re: /\b(?:because|therefore|thus|hence|due to|owing to|thanks to|in order to|so as to|so that|as a result|lead to|leads to|led to|result in|results in|resulted in|contribute to|contributes to|contributed to)\b/gi },
    { cls: 'lead', re: /\b(?:which|who|whom|whose|where|when|how)\b/gi },
    { cls: 'ref', re: /\b(?:this|these|those|such)\b/gi },
];

/** 单词级信号映射：词 span 的文本精确命中即叠加信号类（点词查词保留） */
const SIG_WORD_MAP = {
    'but': 'trans', 'however': 'trans', 'yet': 'trans', 'although': 'trans', 'though': 'trans',
    'while': 'trans', 'whereas': 'trans', 'nevertheless': 'trans', 'nonetheless': 'trans',
    'instead': 'trans', 'rather than': 'trans', 'even though': 'trans', 'even if': 'trans',
    'in contrast': 'trans', 'by contrast': 'trans', 'on the contrary': 'trans',
    'because': 'caus', 'therefore': 'caus', 'thus': 'caus', 'hence': 'caus', 'due to': 'caus',
    'owing to': 'caus', 'thanks to': 'caus', 'in order to': 'caus', 'so as to': 'caus',
    'so that': 'caus', 'as a result': 'caus', 'lead to': 'caus', 'leads to': 'caus',
    'led to': 'caus', 'result in': 'caus', 'results in': 'caus', 'resulted in': 'caus',
    'contribute to': 'caus', 'contributes to': 'caus', 'contributed to': 'caus',
    'which': 'lead', 'who': 'lead', 'whom': 'lead', 'whose': 'lead',
    'where': 'lead', 'when': 'lead', 'how': 'lead',
    'this': 'ref', 'these': 'ref', 'those': 'ref', 'such': 'ref',
    'such as': 'mod', 'including': 'mod', 'for example': 'mod', 'for instance': 'mod',
};

/** struct 主干在原文中的区间（顶部 主/谓/宾/表 节点 t 的 [start,end) 偏移） */
function trunkRanges(s) {
    if (!s.struct || !s.struct.nodes) return null;
    const L = sigLayers();
    if (!L.trunk) return null;
    const en = s.en || '';
    const ranges = [];
    let cur = 0;
    for (const n of s.struct.nodes) {
        if (!TRUNK_ROLES.includes(n.r)) continue;
        const idx = en.indexOf(n.t, cur);
        if (idx < 0) continue;
        ranges.push([idx, idx + n.t.length]);
        cur = idx + n.t.length;
    }
    return ranges.length ? ranges : null;
}

/** 对 annotate 的分段做信号词标注：
 *  纯文本段 → 正则切分；词 span/词典 span → 文本命中信号词时叠加 sig 类（点词查词保留）
 *  struct 句额外做主干黄色高亮：ranges 内的文本标 sig-trunk（词 span 直接叠加类）
 *  每个 seg 附 _s（原文起始偏移），切分时子段继承父段偏移——不维护全局游标，避免错位 */
function markSignals(segs, ranges) {
    if (!sigOn()) return;
    const L = sigLayers();
    let pos = 0;
    for (const s of segs) { s._s = pos; pos += s.text.length; }
    let prev = '';   // 已处理分段的拼接文本（while 让步上下文判断用）
    const inTrunk = (o, len) => !!ranges && ranges.some(r => o >= r[0] && o + len <= r[1]);
    let i = 0;
    while (i < segs.length) {
        const seg = segs[i];
        const isWord = seg.wi !== undefined || seg.dictFallback;
        const text = seg.text;
        if (!isWord && !seg.sig && L.trunk && ranges) {
            // 纯文本段与主干区间重叠 → 按区间切出黄色主干块
            let overlapped = false;
            for (const r of ranges) if (r[0] < seg._s + text.length && r[1] > seg._s) { overlapped = true; break; }
            if (overlapped) {
                const subs = [];
                let p = 0;
                for (const r of ranges) {
                    const s = Math.max(r[0] - seg._s, 0), e = Math.min(r[1] - seg._s, text.length);
                    if (e <= p) continue;
                    if (s > p) subs.push({ text: text.slice(p, s), _s: seg._s + p });
                    subs.push({ text: text.slice(s, e), sig: 'trunk', _s: seg._s + s });
                    p = e;
                }
                if (p < text.length) subs.push({ text: text.slice(p), _s: seg._s + p });
                prev += text;
                segs.splice(i, 1, ...subs);
                continue;   // 留在 i，处理 subs[0]
            }
        }
        if (isWord) {
            if (L.trunk && inTrunk(seg._s, text.length)) {
                seg.sig = 'trunk';
            } else {
                const key = text.trim().toLowerCase();
                const cls = SIG_WORD_MAP[key];
                if (cls && L[cls]) {
                    if (key === 'while') {
                        if (prev.trim() !== '' && !/[.,;:]\s*$/.test(prev)) { prev += text; i++; continue; }
                    }
                    if (key === 'such' && /^\s*as\b/i.test((segs[i + 1] || {}).text || '')) {
                        prev += text; i++; continue;
                    }
                    seg.sig = cls;
                }
            }
            prev += text;
            i++;
            continue;
        }
        if (seg.sig) { prev += text; i++; continue; }
        const hits = [];
        for (const rule of SIG_RULES) {
            if (!L[rule.cls]) continue;
            const re = new RegExp(rule.re.source, 'gi');
            let m;
            while ((m = re.exec(text)) !== null) {
                if (rule.cls === 'trans' && /^while$/i.test(m[0])) {
                    const before = (prev + text.slice(0, m.index));
                    if (before.trim() !== '' && !/[.,;:]\s*$/.test(before)) continue;  // 时间 while 不标
                }
                if (rule.cls === 'ref' && /^such$/i.test(m[0])) {
                    if (/^\s+as\b/i.test(text.slice(m.index + m[0].length))) continue; // such as 走 mod
                }
                hits.push({ s: m.index, e: m.index + m[0].length, cls: rule.cls });
            }
        }
        if (!hits.length) { prev += text; i++; continue; }
        hits.sort((a, b) => a.s - b.s || (b.e - b.s) - (a.e - a.s));
        const picked = [];
        let lastEnd = -1;
        for (const h of hits) { if (h.s >= lastEnd) { picked.push(h); lastEnd = h.e; } }
        const repl = [];
        let p2 = 0;
        for (const h of picked) {
            if (h.s > p2) repl.push({ text: text.slice(p2, h.s), _s: seg._s + p2 });
            repl.push({ text: text.slice(h.s, h.e), sig: h.cls, _s: seg._s + h.s });
            p2 = h.e;
        }
        if (p2 < text.length) repl.push({ text: text.slice(p2), _s: seg._s + p2 });
        prev += text;
        segs.splice(i, 1, ...repl);
        continue;   // 留在 i，处理 repl[0]
    }
}

/** struct 数据 → 句下缩进结构树（r 白名单见生成契约；t 含引导词原文） */
function structTreeHtml(nodes, depth) {
    return nodes.map(n => {
        const pillCls = TRUNK_ROLES.includes(n.r) ? 'st-t' : (/从句$/.test(n.r) ? 'st-c' : 'st-m');
        let body = esc(n.t || '');
        if (n.lead) {
            // t 可能以引号/括号开头（如 "While...），允许跳过少量非字母字符后高亮 lead
            const idx = body.toLowerCase().indexOf(String(n.lead).toLowerCase());
            if (idx > -1 && idx <= 12) {
                const lead = String(n.lead);
                body = body.slice(0, idx) + '<span class="sig-lead">' + body.slice(idx, idx + lead.length) + '</span>' + body.slice(idx + lead.length);
            }
        }
        const kids = n.nodes && n.nodes.length ? structTreeHtml(n.nodes, depth + 1) : '';
        return `<div class="st-row" style="padding-left:${depth * 18}px">` +
            `<span class="st-pill ${pillCls}">${esc(n.r)}</span><span>${body}</span>` +
            (n.mod ? `<span class="st-mod">→ 修饰 ${esc(n.mod)}</span>` : '') + `</div>` + kids;
    }).join('');
}
function toggleStructTree(id) {
    const el = document.getElementById('st-' + id);
    if (el) el.hidden = !el.hidden;
}
renderSigSwitch();

// ============ 题目面板收缩（存 localStorage） ============
function isQuizCollapsed() {
    return localStorage.getItem('quizCollapsed') === '1';
}

function renderQuizCollapse() {
    document.body.classList.toggle('quiz-collapsed', isQuizCollapsed());
}

function toggleQuizPane() {
    localStorage.setItem('quizCollapsed', isQuizCollapsed() ? '0' : '1');
    renderQuizCollapse();
}

// ============ 全文翻译开关（仅本页会话，不持久化） ============
let cnAll = false;

/** 全文翻译模式下重渲染后恢复状态（toggleSig/toggleSigLayer/enrichRender/resetQuiz 调用） */
function restoreCnAll() {
    if (!cnAll) return;
    document.querySelectorAll('.sent-cn').forEach(el => el.classList.add('open'));
    document.querySelectorAll('.trans-btn').forEach(b => b.classList.add('on'));
    document.body.classList.add('show-quiz-cn');
    showReadTitle(true);
    // 写作模块中文区恢复（与 toggleCnAll 同步，按钮文案一并复原）
    document.querySelectorAll('.writing-directions-cn, .writing-sample-cn, .translation-ref-cn').forEach(el => { el.hidden = false; });
    document.querySelectorAll('.writing-toggle').forEach(b => { b.textContent = '隐藏中文译文'; });
    syncPhraseZone(true);
    syncExplFold(true);
}

/** 精读模式联动：展开/收起已作答题目的折叠解析（默认收起，精读时展开） */
function syncExplFold(open) {
    document.querySelectorAll('.expl-body').forEach(body => {
        body.hidden = !open;
    });
    document.querySelectorAll('.expl-fold').forEach(btn => {
        btn.textContent = open ? '收起解析 ▴' : '展开解析 ▾';
    });
}

function toggleCnAll() {
    cnAll = !cnAll;
    const btn = document.getElementById('cnAllSwitch');
    btn.classList.toggle('on', cnAll);
    document.getElementById('cnAllState').textContent = cnAll ? '开' : '关';
    document.querySelectorAll('.sent-cn').forEach(el => el.classList.toggle('open', cnAll));
    document.querySelectorAll('.trans-btn').forEach(b => b.classList.toggle('on', cnAll));
    // 同步控制题目区（题干/选项）译文显示
    document.body.classList.toggle('show-quiz-cn', cnAll);
    // 展开全部译文时自动显示标题
    if (cnAll) showReadTitle(true);
    // 写作模块：题目要求中文 / 范文中译 / 翻译模块全文译文 随精读开关联动（按钮文案同步）
    document.querySelectorAll('.writing-directions-cn').forEach(el => { el.hidden = !cnAll; });
    document.querySelectorAll('.writing-sample-cn').forEach(el => { el.hidden = !cnAll; });
    document.querySelectorAll('.translation-ref-cn').forEach(el => { el.hidden = !cnAll; });
    document.querySelectorAll('.writing-toggle').forEach(b => { b.textContent = cnAll ? '隐藏中文译文' : '显示中文译文'; });
    // 精读模式：底部本篇词组区随开关显示/隐藏
    syncPhraseZone(cnAll);
    // 精读模式：已答题目的详细解析随精读默认展开/收起
    syncExplFold(cnAll);
    // 打开精读不自动定位高亮（用户要求，所有题型一致）——高亮定位仅手动点「定位原文依据」；
    // 关闭精读时清掉遗留的手动高亮，避免译文收起后高亮悬空。
    if (!cnAll) clearRelated();
}
if (typeof window !== 'undefined') { window.toggleCnAll = toggleCnAll; }

// ============ 初始化 ============
// 后台数据加载的 Promise：记录生词等操作可 await 它，确保 vocabSet 已就绪
let _dataPromise = null;

async function init() {
    if (!AID) {
        document.getElementById('readPane').innerHTML = '<div class="error">缺少文章参数</div>';
        return;
    }
    try {
        article = await getArticle(AID);
    } catch (e) {
        document.getElementById('readPane').innerHTML =
            `<div class="error">加载失败: ${esc(e.message)}<br>请用 start.bat 启动后访问 http://localhost:8410</div>`;
        return;
    }
    if (!article) {
        document.getElementById('readPane').innerHTML = '<div class="error">文章不存在</div>';
        return;
    }
    const year = AID.slice(0, 4);
    document.title = `${year} ${TYPE_NAMES[article.type] || article.type} - 英语二精翻`;
    document.getElementById('navTitle').textContent = `${year} ${TYPE_NAMES[article.type] || article.type}`;
    localStorage.setItem('lastArticle', AID);
    refreshArtNote();               // 顶栏「备注」小块：载入本篇已有备注
    if (article.apply) {
        // 套用示范的逐句标注（很小，命中 SW 缓存）：大小作文各一份，按类型取
        if (article.type === 'writing_a') await loadSmallApplyMarks();
        else await loadApplyMarks();
    }

    // —— 先渲染正文（仅依赖 s.words 预标注，无需词典/生词本数据），打开文章不再整页卡 ——
    renderModeSwitch();
    renderHardSwitch();
    renderQuizCollapse();
    renderArticle();
    if (window.Annot) Annot.apply(AID);
    renderQuiz();
    await restoreScroll();
    watchScroll();

    // —— 用户数据 + 离线词典：后台异步补齐，完成后刷新可点词与收藏/生词态（保持不变的视图） ——
    // 拆两段跑：① 本地用户数据（IndexedDB，毫秒级）读完立刻重渲染题目面板——做题记录不再被
    // 词典/词组等大 JSON（合计约 3.5MB）拖到链尾，慢网下也不会「记录迟迟不出」；② 词典/词组/
    // 考频/难词只影响高亮与可点词，单独 try/catch，失败各自降级，与做题记录彻底解耦。
    // （改之前两段串在同一 try 里：答题记录虽在链前段已入库内存，但只要后段任一步抛错，
    //  enrichRender() 就永远执行不到，做题面板停在「未作答」——主页直查库所以看不出问题。）
    _dataPromise = (async () => {
        // ① 本地用户数据：生词本 / 收藏 / 做题记录
        try {
            await migrateVocabDecks();
            vocabSet = new Set((await vocabByDeck(getVocabTarget())).map(v => v.word));
            favSet = new Set((await dbAll('fav_sentences')).map(f => f.sentence_id));
            for (const a of await dbAll('quiz_answers')) if (a.article_id === AID) answerMap[a.question_id] = a;
            renderQuiz();   // 做题记录立即恢复显示，不等词典/词组等大文件
        } catch (e) {
            console.warn('本地用户数据读取失败（生词/收藏/作答降级）', e);
            // 读不到本地库时作答恢复不出来、做题也不落库，必须让用户看见
            if (typeof toast === 'function') {
                toast('本地数据读取失败，作答可能显示不出来：' + (e && e.message ? e.message : e), 6000);
            }
        }
        // ② 离线资源：均静默降级，失败不影响做题记录
        try {
            // 离线词典：失败静默降级为仅预标注词可点
            await loadDict();
            // 词组词典：失败静默降级为无词组高亮
            await loadPhrases();
            // 真题考频：失败静默降级为不显示徽标
            if (typeof loadFreq === 'function') { try { await loadFreq(); } catch (e) { /* 徽标降级 */ } }
            // 精选难词集合：失败静默降级为不额外高亮
            if (typeof loadHardwords === 'function') { try { await loadHardwords(); } catch (e) { /* 精选降级 */ } }
            enrichRender();
        } catch (e) {
            console.warn('词典等资源加载失败（已降级为仅预标注词可点）', e);
        }
    })();
}

/** 数据就绪后重渲染：补齐词典难词/词组高亮、收藏星标、生词态，并尽量保持用户当前视图（展开的译文、滚动位置） */
function enrichRender() {
    // 记录当前展开的译文句与已收藏星标、滚动位置
    const openCn = [];
    document.querySelectorAll('.sent-cn.open').forEach(el => {
        const s = el.closest('.sent'); if (s) openCn.push(s.dataset.sid);
    });
    const favOn = [];
    document.querySelectorAll('.fav-btn.on').forEach(b => {
        const s = b.closest('.sent'); if (s) favOn.push(s.dataset.sid);
    });
    const y = window.scrollY;
    renderArticle();
    renderQuiz();
    if (window.Annot) Annot.apply(AID);
    // 恢复展开译文（含全文翻译模式）
    restoreCnAll();
    // 精读模式：本篇词组区（词典就绪后 _phraseIndex 可用，正文下方）
    renderPhraseZone();
    openCn.forEach(id => {
        const cn = document.querySelector('#s-' + id + ' .sent-cn');
        if (cn) cn.classList.add('open');
    });
    // 恢复收藏星标
    favOn.forEach(id => {
        const b = document.querySelector('#s-' + id + ' .fav-btn');
        if (b) { b.classList.add('on'); b.textContent = '★'; }
    });
    window.scrollTo(0, y);
}

// ============ 正文渲染 ============
function renderArticle() {
    // 作文模块：无逐句正文，渲染范文（中英对照可切换）
    if (article.type === 'writing_a' || article.type === 'writing_b') {
        document.getElementById('readPane').innerHTML = `
            <div class="read-title" onclick="toggleReadTitle()" title="点击显示/隐藏文章标题" hidden>${esc(article.title || '')}</div>
            <div class="read-title-placeholder" onclick="toggleReadTitle()" title="点击显示文章标题">…</div>
            <div class="read-source">${esc(article.source || '')} · 写作练习：先自行构思，再对照官方范文</div>
            ${article.directions ? `<div class="writing-directions">
                <span class="rs-label">题目要求</span>
                <div class="writing-directions-text" onclick="toggleWritingDirCn(this)" title="点题目要求显示/隐藏中文翻译">${esc(article.directions)}</div>
                ${article.directions_cn ? `<div class="writing-directions-cn" hidden>${esc(article.directions_cn)}</div>` : ''}
            </div>` : ''}
            ${article.chart_img ? `<div class="writing-chart"><img src="${esc(article.chart_img)}" alt="图表" loading="lazy"></div>` : ''}
            ${applyHtml(article.apply, article.id.slice(0, 4), article.id, article.type)}
            <div class="writing-sample">
                <div class="rs-label">参考范文</div>
                <button class="writing-toggle" onclick="toggleWritingCn(this)">显示中文译文</button>
                <div class="writing-sample-en">${esc(article.sample_en || '')}</div>
                <div class="writing-sample-cn" hidden>${esc(article.sample_cn || '')}</div>
            </div>
            ${analysisHtml(article.writing_analysis)}
            ${reserveHtml(article.reserve)}`;
        return;
    }
    // 翻译模块：正文下方提供官方全文译文（可展开）
    if (article.type === 'translation') {
        document.getElementById('readPane').innerHTML = `
            <div class="read-title" onclick="toggleReadTitle()" title="点击显示/隐藏文章标题" hidden>${esc(article.title || '')}</div>
            <div class="read-title-placeholder" onclick="toggleReadTitle()" title="点击显示文章标题">…</div>
            <div class="read-source">${esc(article.source || '')} · 点句下占位条显示译文，点下划线词查释义</div>
            ${article.topic ? `<div class="read-summary"><span class="rs-label">本文概要</span>${esc(article.topic)}</div>` : ''}
            <div class="para para-compact"><div class="para-tag">P1</div>
            <div class="sent-list">${article.sentences.map(s => sentenceHtml(s)).join('')}</div></div>
            ${article.ref_cn ? `<div class="translation-ref">
                <button class="writing-toggle" onclick="toggleWritingCn(this)">显示全文参考译文</button>
                <div class="translation-ref-cn" hidden>${esc(article.ref_cn)}</div>
            </div>` : ''}`;
        // 翻译页同样挂本篇词组 + 长难句（与阅读精翻同款）：此分支提前 return 会绕过下方统一挂载点，
        // 原先只能靠 enrichRender() 补挂——补挂链一旦变化翻译页就静默丢失词组区，这里补齐对齐。
        renderPhraseZone();
        return;
    }
    const paras = [];   // [[sent,...], ...] 按 para 分组（缺省视为一段）
    for (const s of article.sentences) {
        const p = (s.para || 1) - 1;
        (paras[p] || (paras[p] = [])).push(s);
    }
    // 完形/新题型/翻译：正文按「连续篇章」竖排——挖空文章与连续短文不宜并排打断行文
    const isCompact = article.type === 'cloze' || article.type === 'newtype' || article.type === 'translation';
    let html = `<div class="read-title" onclick="toggleReadTitle()" title="点击显示/隐藏文章标题" hidden>${esc(article.title || '')}</div>`;
    html += `<div class="read-title-placeholder" onclick="toggleReadTitle()" title="点击显示文章标题">…</div>`;
    html += `<div class="read-source">${esc(article.source || '')} · 点句下占位条显示译文，点下划线词查释义</div>`;
    if (article.topic) {
        html += `<div class="read-summary"><span class="rs-label">本文概要</span>${esc(article.topic)}</div>`;
    }
    // 新题型空位映射：小标题题 → para_no 段首空位卡
    // （匹配题不再注入人名徽标行——徽标会提示答案所在段落，剧透做题；2026-09-22 应用户要求移除）
    const ntQs = article.type === 'newtype' ? (article.questions || []) : [];
    const paraQMap = {};
    ntQs.forEach(q => { if (q.para_no) paraQMap[q.para_no] = q; });
    for (let pi = 0; pi < paras.length; pi++) {
        const sents = paras[pi];
        if (!sents || !sents.length) continue;   // 空段跳过（数据段号缺失时防渲染空 P 段/标签错位）
        html += `<div class="para${isCompact ? ' para-compact' : ''}"><div class="para-tag">P${pi + 1}</div>`;
        const slotQ = paraQMap[pi + 1];
        if (slotQ) html += ntSlotHtml(slotQ);
        for (const s of sents) html += sentenceHtml(s);
        html += '</div>';
    }
    // 全文参考译文（早期真题逐句译文缺失时，整篇译文仍有参考价值）
    if (article.ref_cn) {
        html += `<div class="translation-ref">
            <button class="writing-toggle" onclick="toggleWritingCn(this)">显示全文参考译文</button>
            <div class="translation-ref-cn" hidden>${esc(article.ref_cn)}</div>
        </div>`;
    }
    document.getElementById('readPane').innerHTML = html;
    // 精读模式：任何重渲染路径都重建本篇词组区（幂等，词典未就绪时留空待 enrichRender 补）
    renderPhraseZone();
}

function sentenceHtml(s) {
    const { html: enHtml, missed } = annotate(s);
    const favOn = favSet.has(s.id);
    const hasStruct = !!(s.struct && s.struct.nodes && sigOn());
    const structBtn = hasStruct
        ? `<button class="struct-btn" onclick="toggleStructTree('${s.id}')" title="展开/收起句子结构树">结构</button>` : '';
    const noCn = !(s.cn || '').trim();   // 早期真题（2007-2009）逐句译文缺失
    let out = `<div class="sent" id="s-${s.id}" data-sid="${s.id}">
        <div class="sent-en">${enHtml}
            <button class="fav-btn ${favOn ? 'on' : ''}" onclick="onFav(event,'${s.id}')" title="收藏句子">${favOn ? '★' : '☆'}</button>${structBtn}<button class="trans-btn" onclick="onCnClick(event,'${s.id}')" title="查看本句译文">译</button>
        </div>
        <div class="sent-cn${noCn ? ' no-cn' : ''}" onclick="onCnClick(event,'${s.id}')">
            <span class="cn-text">${esc(s.cn || (noCn ? '本句暂无逐句译文' : ''))}</span>
        </div>`;
    // struct 数据：句下折叠结构树
    if (hasStruct) out += `<div class="struct-tree" id="st-${s.id}" hidden>${structTreeHtml(s.struct.nodes, 0)}</div>`;
    // 匹配失败降级：句尾词汇列表
    if (missed.length) {
        out += `<div class="sent-words-fallback">${missed.map(w =>
            `<span class="word" onclick="onWordClick(event,'${s.id}',${w._i})">${esc(w.w)}</span> ${esc(w.meaning)}`).join('　')}</div>`;
    }
    return out + '</div>';
}

/** 词汇下划线标注：按 w 长度降序匹配（词组优先于单词命中），全词边界，首次出现 */
function annotate(s) {
    const words = (s.words || []).map((w, i) => ({ ...w, _i: i }));
    words.sort((a, b) => b.w.length - a.w.length);
    // 分段结构：{text} 为纯文本段，{text, wi} 为已命中的预标注词段，{text, dictFallback, word} 为词典兜底段
    let segs = [{ text: s.en }];
    const missed = [];
    for (const w of words) {
        let hit = false;
        for (let i = 0; i < segs.length; i++) {
            const seg = segs[i];
            if (seg.wi !== undefined || seg.dictFallback) continue;
            const pos = findWord(seg.text, w.w);
            if (pos < 0) continue;
            const before = seg.text.slice(0, pos);
            const after = seg.text.slice(pos + w.w.length);
            const mid = { text: seg.text.slice(pos, pos + w.w.length), wi: w._i };
            const repl = [];
            if (before) repl.push({ text: before });
            repl.push(mid);
            if (after) repl.push({ text: after });
            segs.splice(i, 1, ...repl);
            hit = true;
            break;
        }
        if (!hit) missed.push(w);
    }
    // 🔑 兜底：missed 词中词典命中的，在纯文本段中标为可点（dictFallback），并从 missed 移除
    for (const w of missed) {
        if (!dictLookup(w.w)) continue;
        for (let i = 0; i < segs.length; i++) {
            const seg = segs[i];
            if (seg.wi !== undefined || seg.dictFallback) continue;
            const pos = findWord(seg.text, w.w);
            if (pos < 0) continue;
            const before = seg.text.slice(0, pos);
            const after = seg.text.slice(pos + w.w.length);
            const mid = { text: seg.text.slice(pos, pos + w.w.length), dictFallback: true, word: w };
            const repl = [];
            if (before) repl.push({ text: before });
            repl.push(mid);
            if (after) repl.push({ text: after });
            segs.splice(i, 1, ...repl);
            missed.splice(missed.indexOf(w), 1);
            break;
        }
    }
    markSignals(segs, trunkRanges(s));   // 信号染色 + struct 主干黄色高亮（仅切纯文本段/叠词 span 类）
    const html = segs.map(seg => {
        const sigCls = seg.sig ? ' sig-' + seg.sig : '';
        if (seg.wi !== undefined) {
            const w = s.words[seg.wi];
            const hard = isHard(w.w) ? ' hard' : '';
            return `<span class="word${hard}${sigCls}" data-w="${esc(w.w)}" onclick="onWordClick(event,'${s.id}',${seg.wi})">${esc(seg.text)}</span>`;
        }
        if (seg.dictFallback) {
            const w = seg.word;
            const hard = isHard(w.w) ? ' hard' : '';
            return `<span class="word dict-hard${hard}${sigCls}" data-w="${esc(w.w)}" onclick="onDictWordClick(event,'${s.id}')">${esc(seg.text)}</span>`;
        }
        if (seg.sig) {
            return `<span class="sig-${seg.sig}">${annotatePhrases(seg.text, s.id)}</span>`;
        }
        // 纯文本段：先试词组扫描，其余回落难词/空格/转义
        return annotatePhrases(seg.text, s.id);
    }).join('');
    return { html, missed };
}

/** 标点与符号转义：破折号添加呼吸间隙 span，其余标准 HTML 转义 */
function escPunct(s) {
    if (!s) return '';
    return esc(s).replace(/—/g, '<span class="em-dash">—</span>');
}

/** 纯文本段渲染：词典命中的难词→可点 span；完形空格 [n]→blank；破折号与标点格式化；其余转义 */
function annotatePlain(text, sid) {
    const RE = /\[(\d+)\]|[A-Za-z][A-Za-z'\-]*/g;
    let out = '', last = 0, m;
    while ((m = RE.exec(text)) !== null) {
        out += escPunct(text.slice(last, m.index));
        if (m[1] !== undefined) {
            out += `<span class="blank" id="blank-${m[1]}" onclick="onBlankClick(event,${m[1]})">[${m[1]}]</span>`;
        } else {
            const tok = m[0];
            // 词典命中→可点难词（有离线释义）；未命中即简单词→纯文本、不可点
            if (dictLookup(tok)) {
                const hard = isHard(tok) ? ' hard' : '';
                out += `<span class="word dict-hard${hard}" data-w="${esc(tok)}" onclick="onDictWordClick(event,'${sid}')">${esc(tok)}</span>`;
            } else {
                out += esc(tok);
            }
        }
        last = m.index + m[0].length;
    }
    out += escPunct(text.slice(last));
    return out;
}

/** 词组扫描：左→右逐 token，首词查 _phraseIndex 最长优先匹配连续词组；
    命中区间包成可点 span，命中前/剩余文本回落 annotatePlain。与人工预标注、单词天然无重叠。 */
function annotatePhrases(text, sid) {
    if (maxPhraseWords() < 2) return annotatePlain(text, sid);   // 词典未加载/为空时直接回落
    const TOK = /[A-Za-z][A-Za-z'\-]*/g;
    const toks = [];
    let m;
    while ((m = TOK.exec(text)) !== null) {
        toks.push({ s: m.index, e: m.index + m[0].length, low: m[0].toLowerCase() });
    }
    let out = '', last = 0, i = 0;
    while (i < toks.length) {
        const cands = phraseCandidates(toks[i].low);
        let matched = null;
        if (cands) {
            for (const c of cands) {                 // 候选已按 token 数降序→最长优先
                const n = c.tokens.length;
                if (i + n > toks.length) continue;
                let ok = true;
                for (let k = 1; k < n; k++) {
                    if (!phraseTokenEq(toks[i + k], c.tokens[k])) { ok = false; break; }
                    // 两 token 之间只允许空白/连字符，否则不是连续词组
                    if (!/^[\s\-]*$/.test(text.slice(toks[i + k - 1].e, toks[i + k].s))) { ok = false; break; }
                }
                if (ok) { matched = c; break; }
            }
        }
        // 首词精确未命中 → 尝试词形还原匹配（draws out→draw out）
        if (!matched) {
            for (const stem of stemCandidates(toks[i].low)) {
                const c2s = phraseCandidates(stem);
                if (!c2s) continue;
                for (const c of c2s) {
                    const n = c.tokens.length;
                    if (i + n > toks.length) continue;
                    let ok = true;
                    for (let k = 1; k < n; k++) {
                        if (!phraseTokenEq(toks[i + k], c.tokens[k])) { ok = false; break; }
                        if (!/^[\s\-]*$/.test(text.slice(toks[i + k - 1].e, toks[i + k].s))) { ok = false; break; }
                    }
                    if (ok) { matched = c; break; }
                }
                if (matched) break;
            }
        }
        if (matched) {
            const n = matched.tokens.length;
            const segStart = toks[i].s, segEnd = toks[i + n - 1].e;
            out += annotatePlain(text.slice(last, segStart), sid);
            const hard = isHard(matched.key) ? ' hard' : '';
            out += `<span class="word phrase dict-hard${hard}" data-w="${esc(matched.key)}" onclick="onPhraseClick(event,'${sid}')">${esc(text.slice(segStart, segEnd))}</span>`;
            last = segEnd;
            i += n;
        } else {
            i++;
        }
    }
    out += annotatePlain(text.slice(last), sid);
    return out;
}

/** 词组 token 匹配：精确相等，或任意一方词形还原后相等（draws=draw、reported=report）。 */
function phraseTokenEq(tok, candWord) {
    if (tok.low === candWord) return true;
    if (typeof stemCandidates !== 'function') return false;
    const cands = stemCandidates(candWord);
    if (cands.includes(tok.low)) return true;
    const lows = stemCandidates(tok.low);
    return cands.some(c => lows.includes(c)) || cands.includes(tok.low) || lows.includes(candWord);
}

/** 全词匹配（大小写不敏感，前后均非字母才算命中），返回位置或 -1 */
function findWord(text, w) {
    const lowerText = text.toLowerCase();
    const lowerW = w.toLowerCase();
    let from = 0;
    while (true) {
        const pos = lowerText.indexOf(lowerW, from);
        if (pos < 0) return -1;
        const b = pos === 0 ? '' : text[pos - 1];
        const a = pos + w.length >= text.length ? '' : text[pos + w.length];
        if (!/[A-Za-z]/.test(b) && !/[A-Za-z]/.test(a)) return pos;
        from = pos + 1;
    }
}

// ============ 句子交互 ============
/** 点「译」按钮或译文块展开/收起本句译文 */
function onCnClick(e, sid) {
    if (e && e.stopPropagation) e.stopPropagation();
    closePop();
    const sentEl = document.getElementById('s-' + sid);
    if (!sentEl) return;
    const cn = sentEl.querySelector('.sent-cn');
    const btn = sentEl.querySelector('.trans-btn');
    if (!cn) return;
    if (cn.classList.contains('no-cn') && !cn.classList.contains('open')) {
        toast('本句暂无逐句译文');
        return;
    }
    const open = cn.classList.toggle('open');
    if (btn) btn.classList.toggle('on', open);
}

async function onFav(e, sid) {
    e.stopPropagation();
    const sent = article.sentences.find(x => x.id === sid);
    if (!sent) return;
    const on = await toggleFavSentence(sent, AID);
    if (on) favSet.add(sid); else favSet.delete(sid);
    const btn = e.target;
    btn.classList.toggle('on', on);
    btn.textContent = on ? '★' : '☆';
}

// ============ 释义弹卡 ============
/** 建卡 + 视口右/下缘防溢出定位（正文与题目词共用） */
function openPop(targetEl, innerHtml) {
    closePop();
    popEl = document.createElement('div');
    popEl.className = 'word-pop';
    popEl.innerHTML = innerHtml;
    document.body.appendChild(popEl);
    const r = targetEl.getBoundingClientRect();
    const pw = popEl.offsetWidth;
    const ph = popEl.offsetHeight;
    let left = r.left + window.scrollX;
    if (left + pw > window.scrollX + document.documentElement.clientWidth - 12) {
        left = window.scrollX + document.documentElement.clientWidth - pw - 12;
    }
    // 默认在词下方；若溢出视口底部则翻到词上方
    let top = r.bottom + window.scrollY + 6;
    if (top + ph > window.scrollY + document.documentElement.clientHeight - 12) {
        top = Math.max(window.scrollY + 6, r.top + window.scrollY - ph - 6);
    }
    popEl.style.left = left + 'px';
    popEl.style.top = top + 'px';
}

/** 预标注词：手写释义优先（wi>=0 原路径） */
function onWordClick(e, sid, wi) {
    e.stopPropagation();
    const _sel = getSelection(); if (_sel && !_sel.isCollapsed) return;  // 划词标注时不弹词卡
    const sent = article.sentences.find(x => x.id === sid);
    const w = sent && sent.words[wi];
    if (!w) return;
    const inV = vocabSet.has(w.w);
    openPop(e.target, `
        <span class="wp-word">${esc(w.w)}</span><span class="wp-phonetic">${esc(w.phonetic || '')}</span>
        <div class="wp-meaning">${esc(w.meaning || '')}</div>
        ${typeof freqBadge === 'function' ? freqBadge(w.w) : ''}
        <button class="${inV ? 'added' : ''}" onclick="onAddVocab(this,'${sid}',${wi})">${inV ? '移出生词本' : '+ 加入生词本'}</button>`);
}

/** 词典词卡（核心）：给定含 data-w 的元素，弹其释义卡；sid 用于例句解析（可空） */
function openDictCard(el, sid) {
    const word = el.getAttribute('data-w');
    const entry = dictLookup(word);
    const inV = vocabSet.has(word);
    openPop(el, `
        <span class="wp-word">${esc(word)}</span><span class="wp-phonetic">${esc(entry ? entry.p || '' : '')}</span>
        <div class="wp-meaning">${entry ? esc(entry.t || '') : '（无离线释义）'}</div>
        ${typeof freqBadge === 'function' ? freqBadge(word) : ''}
        <button class="${inV ? 'added' : ''}" data-w="${esc(word)}" data-sid="${esc(sid || '')}" onclick="onAddDictVocab(this)">${inV ? '移出生词本' : '+ 加入生词本'}</button>`);
}

/** 词典难词：未预标注词，词形取自 data-w，释义走 dictLookup（未命中显「无离线释义」，仍可加入生词本） */
function onDictWordClick(e, sid) {
    e.stopPropagation();
    const _sel = getSelection(); if (_sel && !_sel.isCollapsed) return;  // 划词标注时不弹词卡
    openDictCard(e.currentTarget, sid);
}

async function onAddVocab(btn, sid, wi) {
    const sent = article.sentences.find(x => x.id === sid);
    const w = sent.words[wi];
    if (vocabSet.has(w.w)) {
        await dbDelete('vocab', w.w);
        vocabSet.delete(w.w);
        btn.textContent = '+ 加入生词本';
        btn.classList.remove('added');
    } else {
        await addVocab(w.w, w.meaning, w.phonetic, sid, AID, sent.en, sent.cn, getVocabTarget());
        vocabSet.add(w.w);
        btn.textContent = '已加入 ✓';
        btn.classList.add('added');
    }
}

/** 词典难词加入/移出生词本（词形与释义来自 data-* + dictLookup，例句按 sid 作用域解析） */
async function onAddDictVocab(btn) {
    const word = btn.getAttribute('data-w');
    const sid = btn.getAttribute('data-sid');
    const entry = dictLookup(word);
    const ex = resolveExample(sid);
    if (vocabSet.has(word)) {
        await dbDelete('vocab', word);
        vocabSet.delete(word);
        btn.textContent = '+ 加入生词本';
        btn.classList.remove('added');
    } else {
        await addVocab(word, entry ? entry.t : '', entry ? entry.p : '', sid, AID, ex.en, ex.cn, getVocabTarget());
        vocabSet.add(word);
        btn.textContent = '已加入 ✓';
        btn.classList.add('added');
    }
}

/** 词组下划线点击：整组释义 → 弹卡（含每个组成词的释义，点组成词可在同一弹卡内查其完整卡） */
function onPhraseClick(e, sid) {
    e.stopPropagation();
    const _sel = getSelection(); if (_sel && !_sel.isCollapsed) return;  // 划词标注时不弹词卡
    const el = e.currentTarget;
    const key = el.getAttribute('data-w');
    const meaning = phraseLookup(key);
    if (!meaning) return;
    const inV = vocabSet.has(key);
    // 拆出每个组成词，显示各自释义；简单词（词典未收录）也列出但无释义
    const wordLines = key.split(/\s+/).map(w => {
        const entry = dictLookup(w);
        const m = entry ? entry.t : null;
        return `<div class="wpw"><span class="wpw-word" data-w="${esc(w)}" onclick="openDictCard(this, null)" title="点查该词">${esc(w)}</span>` +
            (m ? `<span class="wpw-mean">${esc(m)}</span>` : `<span class="wpw-mean wpw-none">（离线无释义）</span>`) +
            `</div>`;
    }).join('');
    openPop(el, `
        <span class="wp-word">${esc(key)}</span>
        <div class="wp-phrase-tag">词组</div>
        <div class="wp-meaning">${esc(meaning)}</div>
        ${typeof freqBadge === 'function' ? freqBadge(key) : ''}
        <div class="wp-phrase-words">${wordLines}</div>
        <button class="${inV ? 'added' : ''}" data-w="${esc(key)}" data-sid="${esc(sid)}" onclick="onAddPhraseVocab(this)">${inV ? '移出生词本' : '+ 加入生词本'}</button>`);
}

/** 词组加入/移出生词本（word=词组 key，meaning=phraseLookup，例句按 sid 作用域解析） */
async function onAddPhraseVocab(btn) {
    const key = btn.getAttribute('data-w');
    const sid = btn.getAttribute('data-sid');
    const meaning = phraseLookup(key) || '';
    const ex = resolveExample(sid);
    if (vocabSet.has(key)) {
        await dbDelete('vocab', key);
        vocabSet.delete(key);
        btn.textContent = '+ 加入生词本';
        btn.classList.remove('added');
    } else {
        await addVocab(key, meaning, '', sid, AID, ex.en, ex.cn, getVocabTarget());
        vocabSet.add(key);
        btn.textContent = '已加入 ✓';
        btn.classList.add('added');
    }
}

/** 一键记录：本篇词典命中且尚未收录的「精选难词」→ 批量加入当前词书
 *  （词典 v26 扩到 8525 词后含大量简单词，故按 hardwords 精选集合过滤；
 *    精选集合未加载成功时回退为旧逻辑——词典命中即记录，避免降级为空）。 */
async function recordArticleWords() {
    if (_dataPromise) { try { await _dataPromise; } catch (e) { /* 降级为仅预标注词可点 */ } }
    const seen = new Set();
    const items = [];
    const useHard = typeof isHard === 'function' && typeof isHardLoaded === 'function' && isHardLoaded();
    for (const s of article.sentences) {
        const RE = /[A-Za-z][A-Za-z'\-]*/g;
        let m;
        while ((m = RE.exec(s.en || '')) !== null) {
            const tok = m[0];
            const entry = dictLookup(tok);
            if (!entry) continue;
            if (useHard && !isHard(tok)) continue;   // 只收精选难词
            const base = normWord(tok);
            if (!base || seen.has(base)) continue;
            seen.add(base);
            if (vocabSet.has(tok) || vocabSet.has(base)) continue;
            items.push({
                word: tok, meaning: entry.t || '', phonetic: entry.p || '',
                sentence_id: s.id, article_id: AID, example_en: s.en, example_cn: s.cn || ''
            });
        }
    }
    if (!items.length) { toast('本篇没有可新增的难词（可能都已在生词本）'); return; }
    const dname = deckName(getVocabTarget());
    if (!await confirmAsync(`将本篇 ${items.length} 个较难词加入「${dname}」？`, { okText: '加入', title: '一键记录难词' })) return;
    const added = await addWordsBulk(items, getVocabTarget());
    for (const it of items) vocabSet.add(it.word);   // 不再整库重读（Fix#3：去掉调用方的第二次全量读）
    toast(`已加入「${dname}」${added} 个词`);
}

/** 词组区单条加入/移出生词本：复用词组弹卡落库逻辑，再同步本篇所有同词按钮 */
async function onPhraseZoneAdd(btn, e) {
    if (e) e.stopPropagation();
    await onAddPhraseVocab(btn);
    refreshPhraseZoneButtons();
}

/** 词组区按钮状态同步（加入/删除后同词按钮显示一致） */
function refreshPhraseZoneButtons() {
    document.querySelectorAll('#phraseZone .pz-add[data-w]').forEach(b => {
        const on = vocabSet.has(b.getAttribute('data-w'));
        b.classList.toggle('added', on);
        b.textContent = on ? '已收 ✓' : '+ 生词';
    });
}

/** 一键记录：本篇词组区全部词组 → 当前词书（词组不会被「记录生词」扫到，必须单独走这条） */
async function recordArticlePhrases() {
    if (_dataPromise) { try { await _dataPromise; } catch (e) { /* 降级 */ } }
    const rows = collectArticlePhrases();
    if (!rows.length) { toast('本篇没有可记录的词组（词典未就绪或本篇无收录词组）'); return; }
    const todo = rows.filter(x => !vocabSet.has(x.key));
    if (!todo.length) { toast('本篇词组都已在生词本'); return; }
    const dname = deckName(getVocabTarget());
    if (!await confirmAsync(`将本篇 ${todo.length} 个词组加入「${dname}」？`, { okText: '加入', title: '一键记录词组' })) return;
    const items = todo.map(x => ({
        word: x.key, meaning: x.meaning || '', phonetic: '',
        sentence_id: x.sid, article_id: AID, example_en: x.en, example_cn: x.cn
    }));
    const added = await addWordsBulk(items, getVocabTarget());
    for (const it of items) vocabSet.add(it.word);
    refreshPhraseZoneButtons();
    toast(`已加入「${dname}」${added} 个词组`);
}

function closePop() {
    if (popEl) { popEl.remove(); popEl = null; }
}

/** 中文查询：遍历释义含该中文的英文词/词组并弹卡列表；点击某条 → 转去查对应英文词。 */
let cnHits = [];   // 最近一次中文反查结果，供内联点击取词
function navCnLookup(q) {
    const inp = document.getElementById('navSearch');
    cnHits = (typeof cnLookup === 'function') ? cnLookup(q, 10) : [];
    if (!cnHits.length) {
        openPop(inp, `<span class="wp-word">${esc(q)}</span>
            <div class="wp-meaning">词典与词组库均未收录这个中文释义</div>`);
        return;
    }
    const rows = cnHits.map((h, i) =>
        `<div class="cn-row" onclick="cnPick(${i})"><b>${esc(h.isPhrase ? '<词组> ' : '')}${esc(h.en)}</b>
            <span class="cn-mean">${esc(h.meaning)}</span></div>`).join('');
    openPop(inp, `
        <span class="wp-word">「${esc(q)}」相关</span>
        <div class="cn-list">${rows}<div class="cn-tip">点击上方词条查看详情并可加入生词本</div></div>`);
    inp.select();
}

/** 中文反查结果点击：跳转去查对应英文词/词组详情。 */
function cnPick(i) {
    const h = cnHits[i];
    if (!h) return;
    const inp = document.getElementById('navSearch');
    closePop();
    navLookupWith(h.en);
}

/** 实际执行查词（供回车 / 历史 / 中文结果点击共用），并把查询写入历史。 */
function navLookupWith(q) {
    const inp = document.getElementById('navSearch');
    if (!inp) return;
    inp.value = q;
    if (q) pushSearchHist(q);
    if (/[\u4e00-\u9fff]/.test(q)) { navCnLookup(q); return; }   // 含中文 → 反查
    const entry = dictLookup(q);
    const phr = phraseLookup(q);
    if (!entry && !phr) {
        openPop(inp, `
            <span class="wp-word">${esc(q)}</span>
            <div class="wp-meaning">词典与词组库均未收录</div>`);
        return;
    }
    const word = phr || q;   // 词组命中用词组 key，否则用原文
    const inV = vocabSet.has(word);
    const btn = phr
        ? `<button class="${inV ? 'added' : ''}" data-w="${esc(word)}" data-sid="" onclick="onAddPhraseVocab(this)">${inV ? '移出生词本' : '+ 加入生词本'}</button>`
        : `<button class="${inV ? 'added' : ''}" data-w="${esc(word)}" data-sid="" onclick="onAddDictVocab(this)">${inV ? '移出生词本' : '+ 加入生词本'}</button>`;
    openPop(inp, `
        <span class="wp-word">${esc(word)}</span><span class="wp-phonetic">${esc(entry ? entry.p || '' : '')}</span>
        <div class="wp-meaning">${esc(entry ? entry.t || '' : phr)}</div>
        ${typeof freqBadge === 'function' ? freqBadge(word) : ''}
        ${btn}`);
    inp.select();
}

function navLookup() {
    const q = (document.getElementById('navSearch').value || '').trim();
    if (!q) return;
    navLookupWith(q);
}

/* ---- 查询历史（localStorage 持久化，最近优先，去重，上限 12 条） ---- */
function getSearchHist() {
    try { return JSON.parse(localStorage.getItem('en2_hist') || '[]'); }
    catch (e) { return []; }
}
function setSearchHist(h) { localStorage.setItem('en2_hist', JSON.stringify(h.slice(0, 12))); }
function pushSearchHist(q) {
    const h = getSearchHist().filter(x => x !== q);
    h.unshift(q);
    setSearchHist(h);
}
function showSearchHist() {
    const box = document.getElementById('navSearchHist');
    if (!box || !getSearchHist().length) return;
    box.innerHTML = getSearchHist().map(q =>
        `<div class="hist-item" data-q="${esc(q)}" onclick="histPick(this)">${esc(q)}</div>`).join('')
        + `<div class="hist-clear" onclick="clearSearchHist()">清空历史</div>`;
    box.hidden = false;
}
function hideSearchHist() {
    const box = document.getElementById('navSearchHist');
    if (box) box.hidden = true;
}
function histPick(el) { const q = el.getAttribute('data-q'); hideSearchHist(); navLookupWith(q); }
function clearSearchHist() { setSearchHist([]); hideSearchHist(); }

/** 解析例句作用域：sid 可能是句子 id（正文词）或题目 id（题目词）。
 *  句子直接取；题目取 related_sentences 首句，无则用题干/选项文本兜底。 */
function resolveExample(sid) {
    const sent = article.sentences.find(x => x.id === sid);
    if (sent) return { en: sent.en || '', cn: sent.cn || '' };
    const q = (article.questions || []).find(x => x.id === sid);
    if (q) {
        for (const rs of q.related_sentences || []) {
            const rsSent = article.sentences.find(x => x.id === rs);
            if (rsSent) return { en: rsSent.en || '', cn: rsSent.cn || '' };
        }
        return { en: q.stem || '', cn: q.stem_cn || '' };
    }
    return { en: '', cn: '' };
}

document.addEventListener('click', (e) => {
    if (popEl && !e.target.closest('.word-pop') && !e.target.closest('.word')) closePop();
});

// ============ 做题面板 ============
// 翻译/作文等无客观题模块：整块做题面板隐藏（题目区无意义）
const NO_QUIZ_TYPES = ['translation', 'writing_a', 'writing_b'];

function renderQuiz() {
    if (NO_QUIZ_TYPES.includes(article.type)) {
        const qp = document.getElementById('quizPane');
        if (qp) qp.style.display = 'none';
        document.querySelector('.quiz-expand-tab') && (document.querySelector('.quiz-expand-tab').style.display = 'none');
        document.body.classList.remove('quiz-collapsed');
        return;
    }
    const qs = article.questions || [];
    const scroll = document.getElementById('quizScroll');
    if (!qs.length) {
        scroll.innerHTML = '<div class="empty">本篇暂无题目</div>';
        return;
    }
    let html = '';
    // 新题型：选项池（A-G）只渲染一次，置顶可折叠（默认收起，展开为浮层不挤压内容）；题块内用胶囊作答
    if (article.type === 'newtype' && article.pool && Object.keys(article.pool).length) {
        html += `<div class="nt-pool" id="ntPool">
            <div class="nt-pool-head">
                <span class="nt-pool-title">选项池（${Object.keys(article.pool).length} 项）</span>
                <button class="expl-fold" id="ntPoolBtn" onclick="toggleNtPool()">展开 ▾</button>
            </div>
            <div class="nt-pool-body" id="ntPoolBody" hidden>
                ${Object.keys(article.pool).map(k => `
                    <div class="nt-pool-item" id="poolopt-${k}">
                        <span class="nt-pool-k">${k}</span>
                        <div class="nt-pool-txt">
                            <div class="opt-en">${esc(article.pool[k])}</div>
                            ${(article.pool_cn && article.pool_cn[k]) ? `<div class="opt-cn">${esc(article.pool_cn[k])}</div>` : ''}
                        </div>
                    </div>`).join('')}
            </div>
        </div>`;
    }
    for (const q of qs) html += questionHtml(q);
    scroll.innerHTML = html;
    document.getElementById('quizJumpbar').innerHTML = qs.map(q => {
        const a = answerMap[q.id];
        const cls = a ? (a.is_correct ? 'answered-right' : 'answered-wrong') : '';
        return `<button class="qj-btn ${cls}" id="qj-${q.id}" onclick="jumpQ('${q.id}')">Q${q.number}</button>`;
    }).join('');
    // 恢复历史作答显示
    for (const q of qs) if (answerMap[q.id]) showResult(q, answerMap[q.id].user_answer);
}

/** 清除本篇全部作答记录并复位面板 */
async function resetQuiz() {
    const qs = article.questions || [];
    if (!qs.length) return;
    if (!await confirmAsync('清除本篇全部作答记录？', { danger: true })) return;
    await clearAnswers(AID);
    answerMap = {};
    // 完形/新题型：blank 文本与小标题空位已填入正文，需整篇重绘还原为初始占位
    if (article.type === 'cloze' || article.type === 'newtype') { renderArticle(); if (window.Annot) Annot.apply(AID); restoreCnAll(); }
    renderQuiz();
}

const QTYPE_CN = { detail: '细节题', viewpoint: '观点题', inference: '推断题', main_idea: '主旨题',
    attitude: '态度题', vocabulary: '词义题', cloze: '完形', example: '例证题', opinion: '观点题',
    '推理题': '推断题', '细节题': '细节题', '词义题': '词义题', '主旨题': '主旨题', '态度题': '态度题', '句意题': '句意题', '判断': '判断' };
function qtypeCn(t) { return QTYPE_CN[t] || t; }

// ============ 新题型「空位」：小标题题段首空位卡 + 匹配题人名徽标 ============
function ntPool(q) {
    return (q.options && Object.keys(q.options).length) ? q.options : (article.pool || {});
}
function ntPoolCn(q) {
    return (q.options_cn && Object.keys(q.options_cn).length) ? q.options_cn : (article.pool_cn || {});
}
function ntFindQ(qid) { return (article.questions || []).find(q => q.id === qid); }

/** 小标题题：段落顶部的空位卡（[41] ▾ 选择本段小标题），点击展开候选池（做题隐藏翻译，精读显示） */
function ntSlotHtml(q) {
    const ans = answerMap[q.id];
    const pool = ntPool(q);
    const poolCn = ntPoolCn(q);
    let valHtml = '';
    if (ans) {
        const txt = pool[ans.user_answer] || '';
        const txtCn = poolCn[ans.user_answer] || '';
        valHtml = `<span class="nt-val-en">${esc(`${ans.user_answer}. ${txt}`)}</span>${txtCn ? `<span class="nt-val-cn">${esc('　' + txtCn)}</span>` : ''}`;
    } else {
        valHtml = '<span class="nt-val-en">选择本段小标题 ▾</span>';
    }
    return `<div class="nt-slot" id="ntslot-${q.id}">
        <span class="nt-no">[${q.number}]</span>
        <span class="nt-val" id="ntval-${q.id}" onclick="toggleNtOpts('${q.id}')">${valHtml}</span>
        <div class="nt-opts" id="ntopts-${q.id}" hidden>
            ${Object.keys(pool).map(k => `
                <button class="nt-opt" onclick="ntPick('${q.id}','${k}')">
                    <span class="nt-opt-en">${k}. ${esc(pool[k])}</span>
                    ${poolCn[k] ? `<span class="nt-opt-cn">${esc('　' + poolCn[k])}</span>` : ''}
                </button>`).join('')}
        </div>
    </div>`;
}
/** 新题型「选项不重复」同步：匹配型（多项对应）与小标题对应都是 7 选 5，
 *  每个选项只能用一次；判断正误（T/F，2 项）可重复，不参与占用。
 *  作用：① 已被别题选中的字母置灰禁用 ② 选项池标出「已被 Qn 选用」+ 进度（均在答题面板，不在正文剧透） */
function syncNtUsed() {
    if (!article || article.type !== 'newtype') return;
    const qs = article.questions || [];
    if (!qs.length) return;
    const qtype = (qs[0].qtype || '');
    const pool = article.pool || {};
    const poolKeys = Object.keys(pool);
    // 判断正误（pool 只有 T/F 两项）可重复选，不启用占用；7 选 5 类才启用
    const exclusive = qtype !== '判断' && poolKeys.length > qs.length;
    if (!exclusive) {
        for (const q of qs) for (const k of poolKeys) {
            const el = document.getElementById(`opt-${q.id}-${k}`);
            if (el) { el.classList.remove('nt-used'); el.disabled = false; el.title = pool[k] || ''; }
        }
        for (const k of poolKeys) {
            const pi = document.getElementById(`poolopt-${k}`);
            if (pi) { pi.classList.remove('nt-used'); pi.title = ''; }
        }
        return;
    }
    const used = {};                       // letter -> qid（哪个题占用了该选项）
    for (const q of qs) {
        const a = answerMap[q.id];
        if (a && a.user_answer) used[a.user_answer] = q.id;
    }
    for (const q of qs) {
        for (const k of poolKeys) {
            const el = document.getElementById(`opt-${q.id}-${k}`);
            if (!el) continue;
            const owner = used[k];
            if (owner && owner !== q.id) {
                const oq = qs.find(x => x.id === owner);
                el.classList.add('nt-used');
                el.disabled = true;
                el.title = `已被 Q${oq ? oq.number : ''} 选用（7 选 5：每个选项只用一次）`;
            } else {
                el.classList.remove('nt-used');
                el.disabled = false;
                el.title = pool[k] || '';
            }
        }
    }
    for (const k of poolKeys) {
        const pi = document.getElementById(`poolopt-${k}`);
        if (!pi) continue;
        const owner = used[k];
        if (owner) {
            const oq = qs.find(x => x.id === owner);
            pi.classList.add('nt-used');
            pi.title = `已被 Q${oq ? oq.number : ''} 选用`;
        } else {
            pi.classList.remove('nt-used');
            pi.title = '';
        }
    }
    const head = document.querySelector('#ntPool .nt-pool-title');
    if (head) {
        const n = Object.keys(used).length;
        head.textContent = `选项池（${poolKeys.length} 项 · 已选 ${n} / ${qs.length}）`;
    }
}

/** 空位卡选项展开/收起（force=true 强制收起） */
function toggleNtOpts(qid, force) {
    const el = document.getElementById('ntopts-' + qid);
    if (!el) return;
    el.hidden = force ? true : !el.hidden;
}
/** 空位卡选答案：同步答题状态（与题块 onPick 同一逻辑），题块解析区展开 */
async function ntPick(qid, key) {
    const q = ntFindQ(qid);
    if (!q) return;
    const val = document.getElementById('ntval-' + qid);
    if (val) {
        const pool = ntPool(q);
        const poolCn = ntPoolCn(q);
        const txt = pool[key] || '';
        const txtCn = poolCn[key] || '';
        val.innerHTML = `<span class="nt-val-en">${esc(`${key}. ${txt}`)}</span>${txtCn ? `<span class="nt-val-cn">${esc('　' + txtCn)}</span>` : ''}`;
    }
    toggleNtOpts(qid, true);
    await onPick(qid, key);
}
/** 完形/新题型做题流水线：首次作答后自动定位下一道未答题（正向优先，答完尾部回卷到前面的漏答），
 *  题块闪烁提示落点；完形同时闪烁正文里的下一个空格。全部答完则不跳。 */
function advanceNextQ(qid) {
    const qs = article.questions || [];
    const i = qs.findIndex(x => x.id === qid);
    if (i < 0) return;
    const next = qs.slice(i + 1).find(x => !answerMap[x.id]) || qs.slice(0, i).find(x => !answerMap[x.id]);
    if (!next) return;
    jumpQ(next.id);
    const el = document.getElementById('q-' + next.id);
    if (el) {
        el.classList.remove('nt-flash'); void el.offsetWidth; el.classList.add('nt-flash');
        setTimeout(() => el.classList.remove('nt-flash'), 1300);
    }
    if (article.type === 'cloze') {
        const blank = document.getElementById(`blank-${next.number}`);
        if (blank) {
            blank.classList.remove('nt-flash'); void blank.offsetWidth; blank.classList.add('nt-flash');
            setTimeout(() => blank.classList.remove('nt-flash'), 1300);
        }
    }
}

function questionHtml(q) {
    const opts = (q.options && Object.keys(q.options).length) ? q.options : (article.pool || {});
    const optsCn = (q.options_cn && Object.keys(q.options_cn).length) ? q.options_cn : (article.pool_cn || {});
    // 完形：题号与选项同一行卡，选项 2×2 单行（英+中同行），去掉重复徽标
    if (article.type === 'cloze') {
        const optRows = Object.keys(opts).map(k => `
            <div class="q-opt" id="opt-${q.id}-${k}" onclick="onPick('${q.id}','${k}')">
                <div class="opt-en">${k}. ${quizTextHtml(opts[k], q.id)}</div>
                ${optsCn[k] ? `<div class="opt-cn">${esc(optsCn[k])}</div>` : ''}
            </div>`).join('');
        return `<div class="qblock cloze-q" id="q-${q.id}">
        <div class="cloze-row">
            <span class="q-no">Q${q.number}</span>
            <div class="cloze-opts">${optRows}</div>
        </div>
        <div id="expl-${q.id}"></div>
    </div>`;
    }
    // 新题型：选项池只渲染一次（面板顶部），题块内用胶囊作答（短选项带文字，长选项仅字母+悬浮提示）
    if (article.type === 'newtype') {
        const letters = Object.keys(opts).map(k => {
            const txt = opts[k] || '';
            const short = txt.length <= 24;
            return `<button class="nt-letter${short ? ' nt-letter-txt' : ''}" id="opt-${q.id}-${k}" onclick="onPick('${q.id}','${k}')" title="${esc(txt)}">${short ? `${k}. ${esc(txt)}` : k}</button>`;
        }).join('');
        const stemTxt = (q.stem || '').replace(/^第\s*\d+\s*题[：:]\s*/, '');
        return `<div class="qblock nt-q" id="q-${q.id}">
        <div class="q-head"><span class="q-no">Q${q.number}</span>${stemTxt ? `<span class="nt-stem">${esc(stemTxt)}</span>` : ''}</div>
        <div class="nt-letters">${letters}</div>
        <div id="expl-${q.id}"></div>
    </div>`;
    }
    const optRows = Object.keys(opts).map(k => `
        <div class="q-opt" id="opt-${q.id}-${k}" onclick="onPick('${q.id}','${k}')">
            <div class="opt-en">${k}. ${quizTextHtml(opts[k], q.id)}</div>
            ${optsCn[k] ? `<div class="opt-cn">${esc(optsCn[k])}</div>` : ''}
        </div>`).join('');
    return `<div class="qblock" id="q-${q.id}">
        <div class="q-head"><span class="q-no">Q${q.number}</span>${q.qtype ? `<span class="q-type-badge">${esc(qtypeCn(q.qtype))}</span>` : ''}</div>
        <div class="q-stem">${quizTextHtml(q.stem || '', q.id)}</div>
        ${q.stem_cn ? `<div class="q-stem-cn">${esc(q.stem_cn)}</div>` : ''}
        ${optRows}
        <div id="expl-${q.id}"></div>
    </div>`;
}

/** 完形解析折叠：展开/收起详细解析 */
function toggleExplFold(qid) {
    const body = document.getElementById('explbody-' + qid);
    const btn = document.getElementById('explfold-' + qid);
    if (!body) return;
    body.hidden = !body.hidden;
    if (btn) btn.textContent = body.hidden ? '展开解析 ▾' : '收起解析 ▴';
}

/** 新题型选项池折叠 */
function toggleNtPool() {
    const body = document.getElementById('ntPoolBody');
    const btn = document.getElementById('ntPoolBtn');
    if (!body) return;
    body.hidden = !body.hidden;
    if (btn) btn.textContent = body.hidden ? '展开 ▾' : '收起 ▴';
}

/** 题目文本渲染：英文词/词组可点查释义（点词 stopPropagation 不触达答题，点空白/字母处仍选答案） */
function quizTextHtml(text, sid) {
    return annotatePhrases(text, sid);
}

async function onPick(qid, key) {
    const q = article.questions.find(x => x.id === qid);
    if (!q) return;
    const ok = key === q.answer;
    const firstPick = !answerMap[qid];      // 首次作答才自动跳下一题；改答案留在原地
    answerMap[qid] = { question_id: qid, user_answer: key, is_correct: ok ? 1 : 0 };
    await saveAnswer(qid, AID, key, ok);
    showResult(q, key);   // 一律不自动定位原文（用户要求：定位仅手动点「定位原文依据」）
    // 完形/新题型：答完自动流水线到下一道未答题（阅读题不跳，保持逐题做题的节奏）
    if (firstPick && (article.type === 'cloze' || article.type === 'newtype')) advanceNextQ(qid);
}

/** 显示某题的作答结果（restore=false 时也用于页面加载恢复） */
function showResult(q, userKey) {
    const ok = userKey === q.answer;
    const opts = (q.options && Object.keys(q.options).length) ? q.options : (article.pool || {});
    for (const k of Object.keys(opts)) {
        const el = document.getElementById(`opt-${q.id}-${k}`);
        if (!el) continue;
        el.classList.remove('picked', 'right', 'wrong');
        if (k === q.answer) el.classList.add('right');
        else if (k === userKey) el.classList.add('wrong');
    }
    // 新题型：同步「选项不重复」占用状态（7 选 5，判断正误除外）
    if (typeof syncNtUsed === 'function') syncNtUsed();
    const expl = document.getElementById(`expl-${q.id}`);
    if (expl) {
        if (article.type === 'cloze' || article.type === 'newtype') {
            // 完形/新题型：紧凑一行（答案+展开按钮），详细解析与技巧默认折叠收起；开启精读时默认展开
            const isFolded = !cnAll;
            expl.innerHTML = `<div class="q-expl">
            <span class="expl-tag">${ok ? '✔ 回答正确' : '✘ 回答错误'} · 答案 ${q.answer}</span>
            <button class="expl-fold" id="explfold-${q.id}" onclick="toggleExplFold('${q.id}')">${isFolded ? '展开解析 ▾' : '收起解析 ▴'}</button>
            <div class="expl-body" id="explbody-${q.id}" ${isFolded ? 'hidden' : ''}>${esc(q.explanation || '')}${q.tip ? `<div class="q-tip">💡 技巧　${esc(q.tip)}</div>` : ''}</div>
        </div>`;
        } else {
            expl.innerHTML = `${q.quick ? `<div class="q-quick">📌 考题速览　${esc(q.quick)}</div>` : ''}
        <div class="q-expl">
            <span class="expl-tag">${ok ? '✔ 回答正确' : '✘ 回答错误'} · 答案 ${q.answer}</span>
            <div>${esc(q.explanation || '')}</div>
            ${(q.related_sentences || []).length ? `<button class="q-locate" onclick="locateRelated('${q.id}')">↖ 定位原文依据</button>` : ''}
            ${q.tip ? `<div class="q-tip">💡 技巧　${esc(q.tip)}</div>` : ''}
        </div>`;
        }
    }
    const jb = document.getElementById(`qj-${q.id}`);
    if (jb) { jb.classList.remove('answered-right', 'answered-wrong'); jb.classList.add(ok ? 'answered-right' : 'answered-wrong'); }
    // 完形空格联动
    if (article.type === 'cloze') {
        const blank = document.getElementById(`blank-${q.number}`);
        if (blank) {
            blank.textContent = opts[userKey] || `[${q.number}]`;
            blank.classList.remove('filled-right', 'filled-wrong');
            blank.classList.add(ok ? 'filled-right' : 'filled-wrong');
        }
    }
    // 新题型：选项池里对应项闪一下，提示该答案的原文；正文空位卡联动显示已选小标题
    if (article.type === 'newtype') {
        const po = document.getElementById(`poolopt-${q.answer}`);
        if (po) { po.classList.remove('nt-flash'); void po.offsetWidth; po.classList.add('nt-flash'); }
        const valEl = document.getElementById('ntval-' + q.id);
        if (valEl) {
            const pool = ntPool(q);
            const poolCn = ntPoolCn(q);
            const txt = pool[userKey] || '';
            const txtCn = poolCn[userKey] || '';
            valEl.innerHTML = `<span class="nt-val-en">${esc(`${userKey}. ${txt}`)}</span>${txtCn ? `<span class="nt-val-cn">${esc('　' + txtCn)}</span>` : ''}`;
        }
    }
    // 一律不自动定位原文（用户要求：定位仅手动点「定位原文依据」按钮）
}

/** 高亮题目关联句并滚动定位；再次点击同题按钮则取消高亮 */
/* ============ 精读模式：本篇词组区（随全文翻译开关显示） ============ */

/** 词组区首词/组合过滤：滤掉 the last / one of / this time / new york 这类水词组合 */
const PZ_BANNED_HEAD = new Set(['the', 'a', 'an', 'one', 'of', 'this', 'that', 'it', 'its', 'his', 'her', 'their', 'our', 'your', 'my', 'new', 'some', 'any', 'each', 'every', 'no', 'not']);
const PZ_STOP = new Set(['the', 'a', 'an', 'one', 'of', 'this', 'that', 'it', 'its', 'his', 'her', 'their', 'our', 'your', 'my', 'new', 'last', 'first', 'then', 'when', 'which', 'who', 'what', 'and', 'or', 'but', 'for', 'to', 'in', 'on', 'at', 'by', 'with', 'from', 'as', 'into', 'out', 'up', 'down', 'over', 'under', 'there', 'here', 'not', 'no', 'so', 'if', 'than', 'also', 'only', 'just', 'very', 'more', 'most', 'many', 'much', 'some', 'any', 'all', 'both', 'each', 'every', 'few', 'little', 'such', 'own', 'other', 'another', 'same', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'year', 'years', 'time', 'day', 'days', 'people', 'way', 'ways']);

/** 全篇扫描匹配词组（复用正文同一套词典 _phraseIndex），去重 + 过滤水词 + 截取 15-25 条 */
function collectArticlePhrases() {
    if (!article || !(article.sentences || []).length) return [];
    if (typeof phraseCandidates !== 'function' || typeof maxPhraseWords !== 'function' || maxPhraseWords() < 1) return [];
    const out = [];          // {key, meaning, sid, en, cn}
    const seen = new Set();
    const TOK_RE = /[A-Za-z][A-Za-z'\-]*/g;
    for (const s of article.sentences) {
        const en = s.en || '';
        const toks = [];
        let m;
        while ((m = TOK_RE.exec(en)) !== null) toks.push({ s: m.index, e: m.index + m[0].length, low: m[0].toLowerCase(), raw: m[0] });
        let i = 0;
        while (i < toks.length) {
            let matched = null;
            const cands = phraseCandidates(toks[i].low);
            if (cands) {
                for (const c of cands) {
                    const n = c.tokens.length;
                    if (i + n > toks.length) continue;
                    let ok = true;
                    for (let k = 1; k < n; k++) {
                        if (!phraseTokenEq(toks[i + k], c.tokens[k])) { ok = false; break; }
                        if (!/^[\s\-]*$/.test(en.slice(toks[i + k - 1].e, toks[i + k].s))) { ok = false; break; }
                    }
                    if (ok) { matched = c; break; }
                }
            }
            if (matched) {
                if (!seen.has(matched.key)) {
                    seen.add(matched.key);
                    out.push({ key: matched.key, meaning: matched.meaning || '', sid: s.id, en, cn: s.cn || '' });
                }
                i += matched.tokens.length;
            } else {
                i++;
            }
        }
    }
    // 过滤：≥2 词 + 首词不是限定词/代词 + 组合里「信息词」（非功能词）≥2——
    // the last=0 / one of=0 / this time=0 / for sale=1 / wall street=1 出局；
    // on a dramatic note=2 / at its peak=1(its 功能词) / bull run=2 保留
    const clean = out.filter(x => {
        const ws = x.key.split(' ');
        if (ws.length < 2) return false;
        if (PZ_BANNED_HEAD.has(ws[0])) return false;
        return ws.filter(w => !PZ_STOP.has(w)).length >= 2;
    });
    let final = clean;
    // 严格过滤后 15-25 条直接取；不足 15 条放宽（信息词 ≥1，首词黑名单保持——补齐 at its peak 这类）
    if (final.length < 15) {
        final = out.filter(x => {
            const ws = x.key.split(' ');
            if (ws.length < 2) return false;
            if (PZ_BANNED_HEAD.has(ws[0])) return false;
            return ws.filter(w => !PZ_STOP.has(w)).length >= 1;
        });
    }
    if (final.length > 25) final = final.slice(0, 25);
    return final;
}

/** 长难句精选：真题定位句大幅优先 + 结构复杂度打分，取 ≤3 句（按原文顺序）。
 *  价值判断：① 被真题定位句考过的句子最值得精读（+60）② 长度 ≥26 词 ③ 从句引导词/逗号（插入语）加权。
 *  不足 3 句时长度门槛放宽到 20 词补位。 */
function collectLongSentences() {
    if (!article || !(article.sentences || []).length) return [];
    const rel = new Set();
    for (const q of (article.questions || [])) (q.related_sentences || []).forEach(sid => rel.add(sid));
    const CLAUSE = /\b(?:which|that|when|where|while|although|though|because|since|whether|what|how|after|before|until|than|who|whom|if|unless)\b/gi;
    const scored = (article.sentences || []).map(s => {
        const en = s.en || '';
        const words = (en.match(/[A-Za-z][A-Za-z'\-]*/g) || []).length;
        const commas = (en.match(/,/g) || []).length;
        const clauses = (en.match(CLAUSE) || []).length;
        return { s, words, score: words + commas * 1.5 + clauses * 5 + (rel.has(s.id) ? 60 : 0) };
    });
    const top = scored.filter(x => x.words >= 26).sort((a, b) => b.score - a.score).slice(0, 3);
    if (top.length < 3) {
        const picked = new Set(top.map(x => x.s.id));
        const more = scored.filter(x => x.words >= 20 && !picked.has(x.s.id)).sort((a, b) => b.score - a.score);
        top.push(...more.slice(0, 3 - top.length));
    }
    const order = new Map(article.sentences.map((s, i) => [s.id, i]));
    return top.map(x => x.s).sort((a, b) => order.get(a.id) - order.get(b.id));
}

/** 词组区 HTML：词组+释义单行紧凑、双栏排布（例句/中文例句已移除——占篇幅过长）；下方附长难句精选 */
function buildPhraseZoneHtml(rows) {
    if (!rows.length) return '';
    const ls = collectLongSentences();
    const lsHtml = !ls.length ? '' : `
        <div class="pz-head ls-head">🧩 长难句 <span class="pz-count">${ls.length} 句</span><span class="pz-tip">真题定位句优先 · 点句回原文</span></div>
        <div class="ls-list">${ls.map(s => {
            let en = '';
            if (typeof annotate === 'function') { try { en = annotate(s).html; } catch (e) { /* 降级纯文本 */ } }
            en = en || esc(s.en || '');
            return `<div class="ls-item" onclick="lsJump('${s.id}')" title="点击回到原句">
                <div class="ls-en">${en}</div>${s.cn ? `<div class="ls-cn">${esc(s.cn)}</div>` : ''}
            </div>`;
        }).join('')}</div>`;
    return `<div class="pz-head">📚 本篇词组 <span class="pz-count">${rows.length} 条</span><span class="pz-tip">精读模式 · 按出现顺序</span>
            <button class="pz-add-all" onclick="recordArticlePhrases()" title="把本篇词组全部加入当前词书">一键记录本篇词组</button></div>
        <div class="pz-list">${rows.map((x, i) => `
            <div class="pz-item"><span class="pz-idx">${i + 1}</span><b>${esc(x.key)}</b><span class="pz-meaning">${esc(x.meaning)}</span>
                <button class="pz-add ${vocabSet.has(x.key) ? 'added' : ''}" data-w="${esc(x.key)}" data-sid="${esc(x.sid)}" onclick="onPhraseZoneAdd(this,event)" title="加入/移出生词本">${vocabSet.has(x.key) ? '已收 ✓' : '+ 生词'}</button></div>`).join('')}
        </div>${lsHtml}`;
}

/** 点长难句 → 平滑滚回原句并闪烁 */
function lsJump(sid) {
    const el = document.getElementById('s-' + sid);
    if (!el) return;
    el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    el.classList.remove('nt-flash'); void el.offsetWidth; el.classList.add('nt-flash');
    setTimeout(() => el.classList.remove('nt-flash'), 1600);
}

let _phraseZoneHtml = null;   // 缓存（重渲染不重复扫描）

/** 渲染到正文下方（幂等；空结果不缓存——首帧词典未加载时不把空结果缓存死） */
function renderPhraseZone() {
    const pane = document.getElementById('readPane');
    if (!pane || document.getElementById('phraseZone')) return;
    // 写作模块（范文/套用）无逐句正文，不渲染词组区
    if (!article || article.type === 'writing_a' || article.type === 'writing_b') return;
    if (!(article.sentences && article.sentences.length)) return;
    if (!_phraseZoneHtml) _phraseZoneHtml = buildPhraseZoneHtml(collectArticlePhrases());
    if (!_phraseZoneHtml) return;   // 词典未就绪 → 留待数据就绪后重建
    pane.insertAdjacentHTML('beforeend', `<div id="phraseZone" class="phrase-zone">${_phraseZoneHtml}</div>`);
    syncPhraseZone(cnAll);
}

/** 随精读开关显隐（force 用于重渲染后恢复） */
function syncPhraseZone(show) {
    const zone = document.getElementById('phraseZone');
    if (!zone) return;
    zone.style.display = (show === undefined ? cnAll : show) ? '' : 'none';
}

let locatedQid = null;
let currentQid = null;   // 做题面板当前题（jumpQ/locateRelated 更新，精读开关自动定位用）

function clearRelated() {
    document.querySelectorAll('.sent.related').forEach(el => el.classList.remove('related'));
    document.querySelectorAll('.q-locate.active').forEach(b => {
        b.classList.remove('active');
        b.textContent = '↖ 定位原文依据';
    });
    locatedQid = null;
}

function locateRelated(qid) {
    const q = article.questions.find(x => x.id === qid);
    if (!q) return;
    currentQid = qid;   // 记忆当前题（精读开关自动定位用）
    // 再次点击同一题的定位按钮 → 取消黄色高亮
    if (locatedQid === qid) { clearRelated(); return; }
    clearRelated();
    let first = null;
    for (const sid of q.related_sentences || []) {
        const el = document.getElementById('s-' + sid);
        if (el) {
            el.classList.add('related');
            if (!first) first = el;
            // 顺带展开相关句译文——仅精读模式（cnAll）下；非精读只高亮定位，
            // 不显示翻译（用户要求：非精读做题一律不显示翻译）。紧凑竖排（完形/新题型）从不自动展开。
            const cn = el.querySelector('.sent-cn');
            if (cn && cnAll && article.type !== 'newtype' && article.type !== 'cloze') cn.classList.add('open');
        }
    }
    locatedQid = qid;
    const btn = document.querySelector('#expl-' + qid + ' .q-locate');
    if (btn) { btn.classList.add('active'); btn.textContent = '✕ 取消定位'; }
    if (first) first.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

/** 只在自己的滚动容器里滚，不动 window —— scrollIntoView 会连同 window 一起滚，左侧正文会被拽跑 */
function scrollOwn(el, box, gap) {
    if (!el || !box) return;
    const er = el.getBoundingClientRect(), br = box.getBoundingClientRect();
    if (er.top - br.top < gap || er.bottom - br.bottom > -gap) {
        box.scrollTop += er.top - br.top - (gap || 8);
    }
}

/** 题号联动高亮：右栏题号条按钮 + 题块，左栏正文空位；先清后加 */
function markActiveQ(qid) {
    document.querySelectorAll('.qj-btn.active-q').forEach(el => el.classList.remove('active-q'));
    document.querySelectorAll('.qblock.active-q').forEach(el => el.classList.remove('active-q'));
    document.querySelectorAll('.blank.active-q').forEach(el => el.classList.remove('active-q'));
    const q = (article.questions || []).find(x => x.id === qid);
    const btn = document.getElementById('qj-' + qid);
    const blk = document.getElementById('q-' + qid);
    const blank = q ? document.getElementById('blank-' + q.number) : null;
    if (btn) btn.classList.add('active-q');
    if (blk) blk.classList.add('active-q');
    if (blank) blank.classList.add('active-q');
}

/** 左栏正文空位滚进视野：正文随 window 滚，只调 window.scrollTo，不碰右栏 quizScroll */
function scrollBlankIntoView(n) {
    const blank = document.getElementById('blank-' + n);
    if (!blank) return;
    const r = blank.getBoundingClientRect();
    const navH = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--nav-h')) || 56;
    if (r.top < navH + 40 || r.top > window.innerHeight - 80) {
        window.scrollTo({ top: Math.max(0, window.scrollY + r.top - navH - 100), behavior: 'smooth' });
    }
}

/** 点题号条：右栏题块滚到位 + 左栏正文空位滚到位（两侧独立滚动，互不拽） */
function jumpQ(qid) {
    currentQid = qid;
    markActiveQ(qid);
    scrollOwn(document.getElementById('q-' + qid), document.getElementById('quizScroll'), 10);
    const q = (article.questions || []).find(x => x.id === qid);
    if (q) scrollBlankIntoView(q.number);
}

/** 点正文空位：只滚右栏题块；左栏正文保持原地（正文就在眼前，再滚等于乱跳） */
function onBlankClick(e, n) {
    e.stopPropagation();
    // 点完形空格：切到做题模式并跳到对应题
    if (!isQuizMode()) toggleMode();
    const q = (article.questions || []).find(x => x.number === n);
    if (!q) return;
    currentQid = q.id;
    markActiveQ(q.id);
    scrollOwn(document.getElementById('q-' + q.id), document.getElementById('quizScroll'), 10);
}

// ============ 学习进度：滚动节流记录 + 恢复 ============
async function restoreScroll() {
    // URL hash（生词本/收藏跳回）优先
    const hash = decodeURIComponent(location.hash.replace(/^#/, ''));
    let target = hash ? document.getElementById('s-' + hash) : null;
    if (!target) {
        const prog = await dbGet('article_progress', AID);
        if (prog && prog.last_sentence_id) target = document.getElementById('s-' + prog.last_sentence_id);
    }
    if (target) {
        // 仅续读滚动到上次位置，不做短暂高亮，避免每次点入文章闪现黄色
        target.scrollIntoView({ block: 'center' });
    }
}

function watchScroll() {
    let timer = null;
    window.addEventListener('scroll', () => {
        if (timer) return;
        timer = setTimeout(() => {
            timer = null;
            // 取视口上部 1/3 处最近的句子
            const sents = document.querySelectorAll('.sent');
            let cur = null;
            for (const el of sents) {
                if (el.getBoundingClientRect().top <= window.innerHeight / 3) cur = el;
                else break;
            }
            if (cur) saveProgress(AID, cur.dataset.sid);
        }, 500);
    }, { passive: true });
}

// ============ 悬浮设置面板（自定义查词快捷键 + 夜间 + 标注备份入口） ============
// 仿 study.js 的悬浮设置窗：localStorage 存自定义按键，绑定态独占一次按键输入。
let artBindAction = null;   // 正在等待按键绑定的动作

/** 查词快捷键动作（可自定义）。默认 Alt+C 聚焦查词框。 */
const ART_KEYS_DEFAULT = { navSearch: 'Alt+KeyC' };
const ART_KEY_ACTIONS = [['navSearch', '聚焦查词框']];

function getArtKeyMap() {
    try { return { ...ART_KEYS_DEFAULT, ...(JSON.parse(localStorage.getItem('en2_artkeys') || '{}')) }; }
    catch (e) { return { ...ART_KEYS_DEFAULT }; }
}
function setArtKeyMap(m) { localStorage.setItem('en2_artkeys', JSON.stringify(m)); }

/** 把 e.code 格式化为含修饰键的可读控件串：e.g. Alt+KeyC → 'Alt + C' */
function artKeyLabel(code) {
    const M = { Space: '空格', AltLeft: 'Alt', CtrlLeft: 'Ctrl', ShiftLeft: 'Shift', AltRight: 'Alt', CtrlRight: 'Ctrl', ShiftRight: 'Shift', Backspace: '⌫', Enter: '↵', Escape: 'Esc' };
    if (M[code]) return M[code];
    if (code && code.startsWith('Key')) return code.slice(3);
    if (code && code.startsWith('Digit')) return code.slice(5);
    if (code && code.startsWith('F') && /^F\d+$/.test(code)) return code;
    return code || '—';
}

/** 将事件转为规范 key 串（含修饰符前缀），用于绑定与匹配：e.g. Alt+KeyC。 */
function eventKeyStr(e) {
    const mods = [];
    if (e.altKey) mods.push('Alt');
    if (e.ctrlKey) mods.push('Ctrl');
    if (e.shiftKey) mods.push('Shift');
    return (mods.length ? mods.join('+') + '+' : '') + e.code;
}

/** 匹配：事件命中某动作绑定的快捷键（e.code 相同且修饰键组合一致）。 */
function artMatch(e, combo) {
    if (!combo) return false;
    return eventKeyStr(e) === combo;
}

function buildArtPanel() {
    if (document.getElementById('artSettings')) return;
    const p = document.createElement('div');
    p.id = 'artSettings';
    p.className = 'float-panel';
    p.hidden = true;
    p.addEventListener('click', e => e.stopPropagation());   // 面板内点击不冒泡触发外部关闭
    document.body.appendChild(p);
}

function toggleArtSettings() {
    buildArtPanel();
    const p = document.getElementById('artSettings');
    if (p.hidden) { renderArtSettings(); p.hidden = false; }
    else hideArtSettings();
}

function hideArtSettings() {
    const p = document.getElementById('artSettings');
    if (p && !p.hidden) { p.hidden = true; artBindAction = null; }
}

function renderArtSettings() {
    const p = document.getElementById('artSettings');
    if (!p) return;
    const km = getArtKeyMap();
    const rows = ART_KEY_ACTIONS.map(([act, label]) => {
        const binding = artBindAction === act;
        return `<div class="ss-row"><span class="ss-act">${label}</span>
            <button class="ss-key${binding ? ' binding' : ''}" onclick="startArtBind('${act}')">${binding ? '按键…' : esc(artKeyLabel(km[act]))}</button></div>`;
    }).join('');
    const darkOn = localStorage.getItem('darkMode') === '1';
    p.innerHTML = `
        <div class="ss-title">快捷键 <span class="ss-tip">点键位后按新键</span></div>
        ${rows}
        <button class="ss-reset" onclick="resetArtKeys()">恢复默认</button>
        <div class="ss-title">夜间模式</div>
        <div class="ss-row"><span class="ss-act">深色护眼</span>
            <button class="ss-toggle${darkOn ? ' on' : ''}" onclick="toggleArtDark()">${darkOn ? '开' : '关'}</button></div>
        <div class="ss-title">信号染色 <span class="ss-tip">层级开关</span></div>
        ${(() => {
            const L = sigLayers();
            return [['trunk', '主干（需 struct 数据）'], ['trans', '转折·让步'], ['caus', '因果·目的'],
                ['lead', '从句引导词'], ['ref', '指代'], ['mod', '插入语·举例']]
                .map(([k, label]) => `<div class="ss-row"><span class="ss-act">${label}</span>
                    <button class="ss-toggle${L[k] ? ' on' : ''}" onclick="toggleSigLayer('${k}')">${L[k] ? '开' : '关'}</button></div>`).join('');
        })()}
        <div class="ss-title">字体大小 <span class="ss-tip ui-font-val">${(() => { const S = [16,17,18,19,20]; return S[Math.min(S.length - 1, Math.max(0, parseInt(localStorage.getItem('uiFontScale') || '1', 10) || 1))] + 'px'; })()}</span></div>
        <div class="ss-row"><span class="ss-act">页面字号</span>
            <span class="ui-fs-btns"><button class="ss-key" onclick="uiFontStep(-1)">A−</button><button class="ss-key" onclick="uiFontStep(1)">A＋</button></span></div>
        <div class="ss-title">数据导出 / 导入</div>
        <div class="ss-row"><button class="ss-key wide" onclick="uiExportBackup()">导出备份（全部数据）</button></div>
        <div class="ss-row"><button class="ss-key wide" onclick="uiImportBackup()">导入备份（含词句收藏）</button></div>
        <div class="ss-row"><button class="ss-key wide" onclick="uiExportWrong()">导出错题 CSV</button></div>
        <div class="ss-title">标注备份</div>
        <div class="ss-row"><button class="ss-key" onclick="Annot.exportAnnot()">导出标注</button></div>
        <div class="ss-row"><button class="ss-key" onclick="document.getElementById('annImport').click()">导入标注</button></div>
        <div class="ss-title">查词历史</div>
        <div class="ss-row"><button class="ss-key" onclick="clearSearchHist()">清空历史</button></div>`;
}

function startArtBind(act) { artBindAction = act; renderArtSettings(); }
function resetArtKeys() { setArtKeyMap({ ...ART_KEYS_DEFAULT }); artBindAction = null; renderArtSettings(); }
function toggleArtDark() {
    const on = localStorage.getItem('darkMode') !== '1';
    localStorage.setItem('darkMode', on ? '1' : '0');
    applyDark();
    renderDarkSwitch();
    renderArtSettings();
    hideArtSettings();
}

// 查词快捷键：聚焦 / 点击历史弹出时也聚焦
function focusNavSearch() {
    const inp = document.getElementById('navSearch');
    if (inp) { inp.focus(); inp.select(); showSearchHist(); }
}

// 全局键盘：绑定态 → 写入快捷键；否则匹配查词快捷键聚焦
document.addEventListener('keydown', (e) => {
    if (artBindAction) {
        e.preventDefault();
        if (e.code === 'Escape') { artBindAction = null; renderArtSettings(); return; }
        const combo = eventKeyStr(e);
        // 忽略纯修饰键按下（如单独按 Alt/Ctrl/Shift），避免绑定失效
        if (e.code === 'AltLeft' || e.code === 'AltRight' || e.code === 'ControlLeft' ||
            e.code === 'ControlRight' || e.code === 'ShiftLeft' || e.code === 'ShiftRight' ||
            e.code === 'MetaLeft' || e.code === 'MetaRight') return;
        if (!combo) return;
        const dup = ART_KEY_ACTIONS.find(([a]) => a !== artBindAction && getArtKeyMap()[a] === combo);
        if (dup) { toast('「' + artKeyLabel(combo) + '」已绑定给「' + dup[1] + '」，请换一个键'); return; }
        const km2 = getArtKeyMap();
        km2[artBindAction] = combo;
        setArtKeyMap(km2);
        artBindAction = null;
        renderArtSettings();
        return;
    }
    // 输入框/下拉框内不拦截（查词框里 Alt+C 也要能触发，故单独豁免）
    const t = e.target;
    const inInput = t && /^(INPUT|SELECT|TEXTAREA)$/.test(t.tagName);
    if (e.code === 'Escape') { hideArtSettings(); hideArtNote(); hideSearchHist(); return; }
    const km = getArtKeyMap();
    if (artMatch(e, km.navSearch)) { e.preventDefault(); focusNavSearch(); return; }
    if (inInput && t) return;   // 其余输入框内不拦截快捷键
});

/* ==================== 本篇备注 ====================
 * 顶栏「备注」小块紧贴文章标题，点开浮窗写自由文本。
 * 存 IndexedDB 的 article_notes（keyPath=article_id），跟着备份导出/导入；
 * 英一（en1_ 前缀）与英二共用同一张表，同一个浮窗逻辑。
 */
let artNoteDirty = false;
let artNoteTimer = null;

function artNotePop() { return document.getElementById('artNotePop'); }

function setArtNoteMeta(s) {
    const m = document.getElementById('artNoteMeta');
    if (m) m.textContent = s;
}

function artNoteBadge(has) {
    const dot = document.getElementById('artNoteDot');
    const btn = document.getElementById('artNoteBtn');
    if (dot) dot.hidden = !has;
    if (btn) btn.classList.toggle('has-note', !!has);
}

/** 载入本篇已有备注（每篇文章进来都刷一次，切文章不会串） */
async function refreshArtNote() {
    const area = document.getElementById('artNoteArea');
    if (!area) return;
    const t = await getArtNote(AID);
    area.value = t || '';
    artNoteDirty = false;
    artNoteBadge(!!(t && t.trim()));
    setArtNoteMeta(t ? '已保存' : '自动保存');
}

/** 浮窗锚在「备注」小块正下方，贴左边但不越出视口 */
function positionArtNote() {
    const p = artNotePop(), b = document.getElementById('artNoteBtn');
    if (!p || !b) return;
    const r = b.getBoundingClientRect();
    p.style.top = (r.bottom + 6) + 'px';
    const w = p.offsetWidth || 320;
    p.style.left = Math.min(Math.max(8, r.left), Math.max(8, window.innerWidth - w - 8)) + 'px';
}

function toggleArtNote() {
    const p = artNotePop();
    if (!p) return;
    if (!p.hidden) { hideArtNote(); return; }
    p.hidden = false;
    positionArtNote();
    const area = document.getElementById('artNoteArea');
    if (area) {
        area.focus();
        try { area.setSelectionRange(area.value.length, area.value.length); } catch (e) { /* ignore */ }
    }
}

function hideArtNote() {
    const p = artNotePop();
    if (!p || p.hidden) return;
    flushArtNote();
    p.hidden = true;
}

/** 输入即防抖保存，不在面板上放"未保存"焦虑 */
function onArtNoteInput() {
    artNoteDirty = true;
    setArtNoteMeta('输入中…');
    clearTimeout(artNoteTimer);
    artNoteTimer = setTimeout(() => saveArtNoteNow(true), 700);
}

async function saveArtNoteNow(silent) {
    clearTimeout(artNoteTimer);
    const area = document.getElementById('artNoteArea');
    if (!area) return;
    const ok = await saveArtNote(AID, area.value);
    artNoteDirty = false;
    const has = !!area.value.trim();
    artNoteBadge(has);
    if (!ok) { setArtNoteMeta('保存失败'); return; }
    setArtNoteMeta(silent ? '已保存' : '已保存 ' +
        new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }));
    if (!silent) toast('备注已保存');
}

/** 关闭浮窗/离开页面前把没落盘的输入补写一次 */
function flushArtNote() {
    clearTimeout(artNoteTimer);
    if (artNoteDirty) saveArtNoteNow(true);
}

async function clearArtNote() {
    const area = document.getElementById('artNoteArea');
    if (!area) return;
    if (area.value && !confirm('清空本篇备注？此操作不可撤销。')) return;
    area.value = '';
    await saveArtNoteNow(true);
    area.focus();
}

function artNoteKey(e) {
    if (e.key === 'Escape') { e.preventDefault(); hideArtNote(); }
    else if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); saveArtNoteNow(); hideArtNote(); }
}

// 面板外点击收起；面板内与按钮自身都已 stopPropagation
document.addEventListener('click', (e) => {
    const p = artNotePop();
    if (p && !p.hidden && !p.contains(e.target)) hideArtNote();
});
window.addEventListener('resize', () => {
    const p = artNotePop();
    if (p && !p.hidden) positionArtNote();
});
// 关页面前补写，避免最后几个字丢掉
window.addEventListener('beforeunload', flushArtNote);

// 点击面板外或滚动时收起设置
document.addEventListener('click', () => hideArtSettings());
window.addEventListener('scroll', () => hideArtSettings(), { passive: true });

init();
