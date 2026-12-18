/* 英语二精翻 - 前端通用JS：夜间模式 + 页面停留计时器（改自 408 刷题 common.js） */

// ============ 夜间模式：尽早给 <html> 加 .dark，减少闪白 ============
function isDarkOn() {
    return localStorage.getItem('darkMode') === '1';
}

function applyDark() {
    document.documentElement.classList.toggle('dark', isDarkOn());
}

applyDark();

function renderDarkSwitch() {
    const btn = document.getElementById('darkSwitch');
    const state = document.getElementById('darkState');
    if (!btn || !state) return;
    const on = isDarkOn();
    btn.classList.toggle('on', on);
    state.textContent = on ? '开' : '关';
}

function toggleDark() {
    localStorage.setItem('darkMode', isDarkOn() ? '0' : '1');
    applyDark();
    renderDarkSwitch();
}

renderDarkSwitch();

// ============ 页面停留计时器（每次打开页面自动归零，存localStorage，页面不可见时暂停） ============
// 2026-11-09 起：每次进入/刷新页面即重置为 0 并重新开始计时，不再跨页累计「今日学习时长」。
// 支持手动「暂停/继续」与「重置」：按钮 id 为 timerPause / timerReset（各页可选），
// 暂停状态存 localStorage.studyTimerPaused（'1'=暂停），仅在当前页面内保持。
(function () {
    const el = document.getElementById('navTimer');
    if (!el) return; // 该页面没有计时器，直接跳过

    // 打开新页面（含刷新）：归零并开始计时
    localStorage.setItem('studyTimerSec', '0');
    localStorage.setItem('studyTimerPaused', '0');

    function isPaused() {
        return localStorage.getItem('studyTimerPaused') === '1';
    }

    function fmt(sec) {
        const h = String(Math.floor(sec / 3600)).padStart(2, '0');
        const m = String(Math.floor(sec % 3600 / 60)).padStart(2, '0');
        const s = String(sec % 60).padStart(2, '0');
        return `${h}:${m}:${s}`;
    }

    function renderPauseBtn() {
        const pb = document.getElementById('timerPause');
        if (!pb) return;
        const on = isPaused();
        pb.textContent = on ? '▶' : '⏸';
        pb.classList.toggle('on', on);
        pb.title = on ? '继续计时' : '暂停计时';
    }

    function render() {
        el.textContent = '⏱ ' + fmt(parseInt(localStorage.getItem('studyTimerSec') || '0', 10));
        el.classList.toggle('paused', isPaused());
        renderPauseBtn();
    }

    window.togglePauseTimer = function () {
        localStorage.setItem('studyTimerPaused', isPaused() ? '0' : '1');
        render();
    };

    window.resetTimer = async function () {
        const ok = await confirmAsync('确定重置当前页面计时为 0？此操作不可撤销。', { danger: true });
        if (!ok) return;
        localStorage.setItem('studyTimerSec', '0');
        localStorage.setItem('studyTimerPaused', '0');
        render();
    };

    render();
    setInterval(() => {
        if (document.hidden) return;            // 切走标签页/窗口时暂停
        if (isPaused()) return;                 // 手动暂停
        const sec = parseInt(localStorage.getItem('studyTimerSec') || '0', 10) + 1;
        localStorage.setItem('studyTimerSec', String(sec));
        render();
    }, 1000);
})();

// ============ HTML 转义（各页面共用） ============
function esc(s) {
    return String(s == null ? '' : s)
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

// ============ 非阻塞弹层：替换原生 confirm/alert/prompt（根治 PWA 独立窗口弹到后台的"冻结感"） ============
// 原生 confirm()/alert() 是同步阻塞弹窗，在 PWA 独立窗口里常被弹出到后台，导致页面"假死"。
// 这里用统一的非阻塞组件替代，所有弹窗都落在当前页面 DOM 上。
function _uiModalRoot() {
    let el = document.getElementById('uiModalRoot');
    if (!el) {
        el = document.createElement('div');
        el.id = 'uiModalRoot';
        document.body.appendChild(el);
    }
    return el;
}

/** 轻提示（非阻塞，默认 2.2s 自动消失） */
function toast(msg, ms = 2200) {
    const root = _uiModalRoot();
    const t = document.createElement('div');
    t.className = 'ui-toast';
    t.textContent = msg;
    root.appendChild(t);
    requestAnimationFrame(() => t.classList.add('show'));
    setTimeout(() => {
        t.classList.remove('show');
        setTimeout(() => t.remove(), 250);
    }, ms);
}

/** 确认弹层（Promise<boolean>）。opts: {title, okText, cancelText, danger} */
function confirmAsync(message, opts = {}) {
    return new Promise(resolve => {
        const root = _uiModalRoot();
        const { title = '请确认', okText = '确定', cancelText = '取消', danger = false } = opts;
        const wrap = document.createElement('div');
        wrap.className = 'ui-overlay';
        wrap.innerHTML = `
            <div class="ui-dialog${danger ? ' danger' : ''}">
                <div class="ui-dialog-title">${esc(title)}</div>
                <div class="ui-dialog-body">${esc(message)}</div>
                <div class="ui-dialog-actions">
                    <button class="ui-btn ui-cancel" data-act="cancel">${esc(cancelText)}</button>
                    <button class="ui-btn ui-ok${danger ? ' danger' : ''}" data-act="ok">${esc(okText)}</button>
                </div>
            </div>`;
        root.appendChild(wrap);
        const close = (val) => { wrap.classList.remove('show'); setTimeout(() => wrap.remove(), 180); resolve(val); };
        wrap.addEventListener('click', (e) => {
            const b = e.target.closest('[data-act]');
            if (b) close(b.dataset.act === 'ok');
            else if (e.target === wrap) close(false);   // 点遮罩取消
        });
        requestAnimationFrame(() => { wrap.classList.add('show'); wrap.querySelector('.ui-cancel').focus(); });
    });
}

/** 提示弹层（Promise，点确定或遮罩关闭）。用于原 alert 场景 */
function alertAsync(message, opts = {}) {
    return new Promise(resolve => {
        const root = _uiModalRoot();
        const { title = '提示', okText = '知道了' } = opts;
        const wrap = document.createElement('div');
        wrap.className = 'ui-overlay';
        wrap.innerHTML = `
            <div class="ui-dialog">
                <div class="ui-dialog-title">${esc(title)}</div>
                <div class="ui-dialog-body">${esc(message)}</div>
                <div class="ui-dialog-actions">
                    <button class="ui-btn ui-ok" data-act="ok">${esc(okText)}</button>
                </div>
            </div>`;
        root.appendChild(wrap);
        const close = () => { wrap.classList.remove('show'); setTimeout(() => wrap.remove(), 180); resolve(); };
        wrap.addEventListener('click', (e) => { if (e.target.closest('[data-act]') || e.target === wrap) close(); });
        requestAnimationFrame(() => { wrap.classList.add('show'); wrap.querySelector('.ui-ok').focus(); });
    });
}

/** 输入弹层（Promise<string|null>）。用于原 prompt 场景 */
function promptAsync(message, defaultValue = '', opts = {}) {
    return new Promise(resolve => {
        const root = _uiModalRoot();
        const { title = '请输入', okText = '确定', cancelText = '取消' } = opts;
        const wrap = document.createElement('div');
        wrap.className = 'ui-overlay';
        wrap.innerHTML = `
            <div class="ui-dialog">
                <div class="ui-dialog-title">${esc(title)}</div>
                <div class="ui-dialog-body">
                    <div class="ui-prompt-msg">${esc(message)}</div>
                    <input class="ui-input" type="text" value="${esc(defaultValue)}">
                </div>
                <div class="ui-dialog-actions">
                    <button class="ui-btn ui-cancel" data-act="cancel">${esc(cancelText)}</button>
                    <button class="ui-btn ui-ok" data-act="ok">${esc(okText)}</button>
                </div>
            </div>`;
        root.appendChild(wrap);
        const input = wrap.querySelector('.ui-input');
        requestAnimationFrame(() => { wrap.classList.add('show'); input.focus(); input.select(); });
        const close = (val) => { wrap.classList.remove('show'); setTimeout(() => wrap.remove(), 180); resolve(val); };
        wrap.addEventListener('click', (e) => {
            const b = e.target.closest ? e.target.closest('[data-act]') : null;
            if (b) close(b.dataset.act === 'ok' ? input.value.trim() : null);
            else if (e.target === wrap) close(null);
        });
        wrap.addEventListener('keydown', (e) => {
            if (e.code === 'Enter') { e.preventDefault(); close(input.value.trim()); }
            else if (e.code === 'Escape') { e.preventDefault(); close(null); }
        });
    });
}

// ============ 顶栏收起/展开（右上角单按钮，固定最右，全局生效） ============
// 单一固定按钮：▲收起 / ▼展开 同一位置；状态存 localStorage.navCollapsed。
(function () {
    const KEY = 'navCollapsed';
    const navbar = document.querySelector('.navbar');
    if (!navbar) return;

    const btn = document.createElement('button');
    btn.className = 'nav-toggle-btn';
    btn.type = 'button';
    btn.addEventListener('click', () => apply(navbar.dataset.collapsed !== '1', true));
    document.body.appendChild(btn);
    document.body.classList.add('nav-toggle-on'); // 让 .nav-tools 预留按钮位，避免窄屏遮挡

    function apply(collapsed, animate) {
        if (animate) navbar.classList.add('nav-anim');
        if (collapsed) {
            // JS 量高：负 margin 抵消布局占位 + 上移隐藏，动画同时进行
            navbar.style.marginTop = -navbar.offsetHeight + 'px';
            navbar.style.transform = 'translateY(-100%)';
            navbar.dataset.collapsed = '1';
        } else {
            navbar.style.marginTop = '';
            navbar.style.transform = '';
            navbar.dataset.collapsed = '';
        }
        btn.textContent = collapsed ? '▼' : '▲';
        btn.title = collapsed ? '展开顶栏' : '收起顶栏';
        localStorage.setItem(KEY, collapsed ? '1' : '0');
        // 供 CSS 用：收起后吸顶条贴顶，右侧要给居中的 ▼ 按钮让位
        if (collapsed) document.documentElement.dataset.navCollapsed = '1';
        else delete document.documentElement.dataset.navCollapsed;
        // 通知各页：顶栏高度变了（吸顶目录/视图条用它算 top，收起后要归 0）
        try { window.dispatchEvent(new Event('navheightchange')); } catch (e) { /* ignore */ }
    }

    // 初始恢复（不加动画类，避免刷新闪动）
    apply(localStorage.getItem(KEY) === '1', false);

    // 视口变化时重算收起态的负 margin（顶栏可能在窄屏换行变高）
    window.addEventListener('resize', () => {
        if (navbar.dataset.collapsed === '1') {
            navbar.classList.remove('nav-anim');
            navbar.style.marginTop = -navbar.offsetHeight + 'px';
            requestAnimationFrame(() => navbar.classList.add('nav-anim'));
        }
        try { window.dispatchEvent(new Event('navheightchange')); } catch (e) { /* ignore */ }
    });

    // 供各页查询：顶栏当前是否收起（吸顶元素据此把 top 归 0）
    window.isNavCollapsed = () => navbar.dataset.collapsed === '1';
})();

/* ===== 作文「套用示范」标注：逐句来源 / 可替换词 / 非模板词 / 词数 =====
   数据：pwa/data/writing_apply_marks.json（tools/annotate_writing_apply.py 生成）
   · spans 里 t=模板固定（不高亮）、s=模板槽位（可替换）、o=模板外自写     */
let APPLY_MARKS = null;

async function loadApplyMarks() {
    if (APPLY_MARKS) return APPLY_MARKS;
    try {
        const res = await fetch('data/writing_apply_marks.json', { cache: 'no-cache' });
        if (res.ok) APPLY_MARKS = await res.json();
    } catch (e) { /* 离线或缺失时退化为纯文本 */ }
    return APPLY_MARKS;
}

/** 小作文（应用文）的逐句标注：与大作文分开文件，避免同一年份互相覆盖 */
let SMALL_MARKS = null;

async function loadSmallApplyMarks() {
    if (SMALL_MARKS) return SMALL_MARKS;
    try {
        const res = await fetch('data/small_apply_marks.json', { cache: 'no-cache' });
        if (res.ok) SMALL_MARKS = await res.json();
    } catch (e) { /* 离线或缺失时退化为纯文本 */ }
    return SMALL_MARKS;
}

/** 按文章类型取对应的逐句标注（同一年份大小作文都有示范） */
function marksFor(type, year) {
    const m = (type === 'writing_a') ? SMALL_MARKS : APPLY_MARKS;
    return (m && m[year]) || null;
}

function apEsc(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
}

/* 替换气泡专用富文本：转义 + {{占位符}} 蓝色斜体 chip（与正文 wrHl 同一套）+ 走势方向词高亮。
   方向词只标替换句（alts），不标「当前表达」——骨架默认句里本来就可能出现 fall/dip，
   标了反而误导。词表只收「与默认涨势相反/有转折」的方向词，普通 rose/climbed 不标。 */
const WUP_TONE_RE = /\b(fell\s+from|dropped|declined|decreased|slipped|fluctuated|varied|dipped|dip|overtaken|regained\s+the\s+lead|lost\s+the\s+lead|moved\s+up\s+and\s+down|ups\s+and\s+downs|fell)\b/gi;
function apSwapText(s, tone) {
    let h = apEsc(s);
    if (tone) h = h.replace(WUP_TONE_RE, '<span class="wup-tone">$1</span>');
    return h.replace(/\{\{(.+?)\}\}/g, '<span class="wr-ph">$1</span>');
}

/** 示范文正文：模板部分原样（可选划词标注 annotate），槽位词与自写部分分别高亮 */
function renderApplyBody(mk, annotate) {
    if (!mk || !mk.paras) return '';
    const sal = mk.salutation
        ? '<p class="ap-sal">' + (annotate ? annotate(mk.salutation) : apEsc(mk.salutation)) + '</p>' : '';
    const sign = mk.close
        ? '<p class="ap-sign">' + (annotate ? annotate(mk.close) : apEsc(mk.close)) + '</p>' : '';

    // 模板固定部分与「槽位词」都要能点词（槽位词正是学生最想查的题相关词）
    const put = (x, kind) => {
        let inner = annotate ? annotate(x) : apEsc(x);
        if (typeof wrWrapUpgrades === 'function') {
            inner = wrWrapUpgrades(inner);
        }
        return kind === 't' ? inner : `<mark class="${kind === 's' ? 'ap-slot' : 'ap-own'}">${inner}</mark>`;
    };
    const bodyHtml = mk.paras.map(p => '<p class="apply-para">' + p.sents.map(s =>
        (s.spans || []).map(sp => put(sp.x, sp.t)).join('')
    ).join(' ') + '</p>').join('');
    return sal + bodyHtml + sign;
}

/** 展开/收起逐句标注 */
function apToggleMarks(btn) {
    const box = btn.closest('.ap-marks');
    const list = box.querySelector('.ap-sent-list');
    const show = list.hidden;
    list.hidden = !show;
    btn.textContent = show ? '收起逐句标注 ▴' : '展开逐句标注 ▾';
}

/** 标注面板：词数 + 图例 + 逐句来源/可替换词/非模板词/功能句（默认收起） */
function renderApplyMarks(mk) {
    if (!mk || !mk.paras) return '';
    const req = mk.req || 150;                 // 小作文 100 词 / 大作文 150 词
    const ok = mk.wc >= req;
    const nSent = mk.paras.reduce((n, p) => n + p.sents.length, 0);
    let html = '<div class="ap-marks">';
    html += `<div class="ap-marks-head"><span class="ap-wc">📊 全文 <b>${mk.wc}</b> 词`
        + `<span class="ap-wc-req">要求 ≥${req}，${ok ? '达标' : '偏少'}</span>`
        + `<span class="ap-wc-seg">三段 ${mk.paras.map(p => p.wc).join(' / ')}</span></span>`
        + `<button class="ap-exp-btn2" onclick="apToggleMarks(this)">展开逐句标注 ▾</button></div>`;
    html += '<div class="ap-legend"><mark class="ap-slot">槽位词</mark>＝模板里留空处，按题替换　'
        + '<mark class="ap-own">自写/改写</mark>＝模板之外，需自己组织语言</div>';
    html += `<div class="ap-sent-list" hidden><div class="ap-list-cap">逐句来源与可替换词（共 ${nSent} 句）</div>`;
    mk.paras.forEach((p, pi) => {
        p.sents.forEach((s, si) => {
            const slots = [], own = [];
            (s.spans || []).forEach(sp => {
                const x = (sp.x || '').trim();
                if (!x) return;
                if (sp.t === 's') slots.push(x);
                else if (sp.t === 'o') own.push(x);
            });
            const head = s.kind === 'own'
                ? '<span class="ap-k ap-k-own">自写句</span><span class="ap-src">模板未覆盖</span>'
                : `<span class="ap-k ap-k-tpl">模板</span><span class="ap-src">${apEsc(s.src)}</span>`
                  + (s.cov ? `<span class="ap-cov">覆盖 ${Math.round(s.cov * 100)}%</span>` : '');
            html += `<div class="ap-sent-row"><div class="ap-sent-head"><span class="ap-no">P${pi + 1}.${si + 1}</span>${head}</div>`;
            if (s.cn) html += `<div class="ap-line ap-line-cn"><span class="ap-tag ap-tag-cn">中译</span><span>${apEsc(s.cn)}</span></div>`;
            if (slots.length) html += `<div class="ap-line"><span class="ap-tag ap-tag-s">可替换词</span><span>${apEsc(slots.join('　/　'))}</span></div>`;
            if (own.length) html += `<div class="ap-line"><span class="ap-tag ap-tag-o">非模板词</span><span>${apEsc(own.join('　/　'))}</span></div>`;
            if (s.keys && s.keys.length) html += `<div class="ap-line"><span class="ap-tag ap-tag-k">功能句</span><span>${s.keys.map(apEsc).join('；')}</span></div>`;
            html += '</div>';
        });
    });
    return html + '</div></div>';
}

/* ===== 套用示范：中文同步标注 + 「填槽表达 / 模板句型」两块 ===== */
const AP_PH_G = /\{\{(.+?)\}\}/g;

function apSlotSpans(s) {
    return (s.spans_cn && s.spans_cn.length) ? s.spans_cn : [{ t: 't', x: s.cn || '' }];
}

/** 中文译文：与英文同样标注（槽位词蓝底，其余为模板固定部分） */
function renderApplyCn(mk, fallbackText) {
    if (!mk || !mk.paras) return apEsc(fallbackText || '');
    const sal = mk.salutation ? '<p class="ap-sal">' + apEsc(mk.salutation) + '</p>' : '';
    const sign = mk.close ? '<p class="ap-sign">' + apEsc(mk.close) + '</p>' : '';
    return sal + mk.paras.map(p => '<p class="apply-para">' + p.sents.map(s =>
        apSlotSpans(s).map(sp => sp.t === 't'
            ? apEsc(sp.x)
            : '<mark class="ap-slot">' + apEsc(sp.x) + '</mark>').join('')
    ).join('') + '</p>').join('') + sign;
}

/** 填槽表达：本篇往 {{槽位}} 里填的词，按段落分组 */
function renderSlotPhrases(list) {
    if (!list || !list.length) return '';
    const by = {};
    list.forEach(s => { (by[s.para || '其他'] || (by[s.para || '其他'] = [])).push(s); });
    const inner = Object.keys(by).map(pk =>
        '<div class="ap-slot-para"><div class="ap-slot-para-t">' + apEsc(pk) + '</div>'
        + by[pk].map(s => '<div class="ap-slot-row">'
            + '<span class="ap-slot-name">' + apEsc(s.name) + '</span>'
            + '<span class="ap-slot-en">' + apEsc(s.en) + '</span>'
            + '<span class="ap-slot-cn">' + apEsc(s.cn || '') + '</span></div>').join('')
        + '</div>').join('');
    return '<details class="ap-fold"><summary class="ap-sub2">🧩 填槽表达'
        + '<span class="ap-sub2-tip">本篇填进模板槽位的题相关词——换题时替换这些即可</span></summary>'
        + '<div class="ap-slots">' + inner + '</div></details>';
}

/** 模板句型：本篇真正用到的模板句（{{ }} 槽位标蓝） */
function renderKeyPhrases(list) {
    if (!list || !list.length) return '';
    const rows = list.map(k => '<div class="ap-tpl-row">'
        + '<div class="ap-tpl-en">' + apEsc(k.en).replace(AP_PH_G, '<span class="ap-ph">{{$1}}</span>') + '</div>'
        + (k.cn ? '<div class="ap-tpl-cn">' + apEsc(k.cn).replace(AP_PH_G, '<span class="ap-ph">{{$1}}</span>') + '</div>' : '')
        + (k.src ? '<div class="ap-tpl-src">' + apEsc(k.src) + '</div>' : '')
        + '</div>').join('');
    return '<details class="ap-fold"><summary class="ap-sub2">🔑 模板句型'
        + '<span class="ap-sub2-tip">本篇真正用到的模板句（{{ }} 是留给题目的槽位）'
        + '<a class="ap-xref" href="nearmap.html">近义词·短语</a></span></summary>'
        + '<div class="ap-tpls">' + rows + '</div></details>';
}

/* ==================== 考研大作文高分替换词（悬浮气泡数据与交互） ==================== */
const WR_UPGRADES = [
    {
        phrase: 'optional extra',
        tag: '避重提示',
        tips: '后文若已使用 extra，此处建议换用，避免重复撞车',
        alts: [
            { en: 'minor addition', cn: '次要补充 / 附加内容' },
            { en: 'secondary consideration', cn: '次要考量' },
            { en: 'incidental task', cn: '临时额外任务' }
        ]
    },
    {
        phrase: 'daily routines',
        tag: '防重替换',
        tips: '同篇多次提及日常安排时可交替使用',
        alts: [
            { en: 'regular schedules', cn: '常规日程安排' },
            { en: 'everyday practices', cn: '日常实践' }
        ]
    },
    {
        phrase: 'clearly illustrates',
        tag: '开篇动词',
        tips: '图表开篇动词，自然地道，避免千篇一律',
        alts: [
            { en: 'reveals', cn: '揭示出 / 显示出（简洁有力）' },
            { en: 'presents a clear picture of', cn: '清晰呈现出……的全貌' },
            { en: 'provides a breakdown of', cn: '提供了……的具体构成/分布' }
        ]
    },
    {
        phrase: 'can be attributed to',
        tag: '第二段引入',
        tips: '原因引入万能替换：短小好背 / 经典倒装',
        alts: [
            { en: 'Several factors account for this notable trend', cn: '几种因素共同促成了这一显著趋势（短小好背）' },
            { en: 'Behind this trend lie several major reasons', cn: '在这一趋势背后存在着几大主因（经典倒装）' },
            { en: 'stems largely from', cn: '在很大程度上源于……' }
        ]
    },
    {
        phrase: 'takes the lead',
        tag: '排位描述',
        tips: '描述第一名/占比最大项',
        alts: [
            { en: 'ranks first', cn: '位居第一位' },
            { en: 'occupies the top spot', cn: '占据头把交椅' },
            { en: 'claims the largest share', cn: '占据最大份额' }
        ]
    },
    {
        phrase: 'comes last',
        tag: '排位描述',
        tips: '描述末尾项',
        alts: [
            { en: 'ranks lowest', cn: '排名垫底' },
            { en: 'sits at the bottom', cn: '位居最后' },
            { en: 'accounts for the smallest share', cn: '占比最低' }
        ]
    },
    {
        phrase: 'rose sharply',
        tag: '趋势上升',
        tips: '急剧上升替换，避免只有 sharply',
        alts: [
            { en: 'grew rapidly', cn: '迅速增长' },
            { en: 'climbed dramatically', cn: '大幅攀升' },
            { en: 'saw a marked rise', cn: '迎来显著增长' }
        ]
    },
    {
        phrase: 'rose steadily',
        tag: '趋势上升',
        tips: '平稳上升替换',
        alts: [
            { en: 'increased steadily', cn: '平稳增长' },
            { en: 'kept an upward path', cn: '保持上扬态势' }
        ]
    },
    {
        phrase: 'saw a steady decline',
        tag: '趋势下降',
        tips: '稳步下降替换',
        alts: [
            { en: 'dropped steadily', cn: '平稳下降' },
            { en: 'experienced a downward trend', cn: '呈现下滑趋势' }
        ]
    },
    {
        phrase: 'moved from a luxury to an everyday necessity',
        tag: '消费升级',
        tips: '生活水平提升句型替换',
        alts: [
            { en: 'shifted from an occasional treat to a daily essential', cn: '从偶尔的消遣变成日常刚需' },
            { en: 'become part and parcel of everyday life', cn: '成为日常生活中不可或缺的一部分' }
        ]
    },
    {
        phrase: 'a positive trend worth welcoming',
        tag: '第三段立场',
        tips: '正面立场句的高分替换',
        alts: [
            { en: 'an encouraging development', cn: '一种令人振奋的发展' },
            { en: 'a welcome shift', cn: '一次值得欣喜的转变' }
        ]
    },
    {
        phrase: 'every reason to believe that it will continue',
        tag: '收尾展望',
        tips: '预测收尾的替代表达',
        alts: [
            { en: 'it is widely expected that this trend will carry forward', cn: '普遍预期此趋势将在未来得以延续' },
            { en: 'this pattern is likely to persist in the coming years', cn: '该格局在未来几年很可能继续保持' }
        ]
    }
];

/** 将文本或 HTML 片段中命中的升级短语包裹为 .wr-upg 标签 */
function wrWrapUpgrades(text) {
    if (!text) return '';
    let res = text;
    WR_UPGRADES.forEach((u, idx) => {
        const p = u.phrase;
        if (!res.includes(p)) return;
        // 避开已在标签属性内的匹配
        const re = new RegExp('(?<!<[^>]*)' + p.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '(?![^<]*>)', 'g');
        res = res.replace(re, '<span class="wr-upg" data-upg-idx="' + idx + '" title="悬停或点击查看替换推荐">' + p + '</span>');
    });
    return res;
}

let _wrUpgPop = null;
let _wrUpgTimer = null;

function wrCloseUpgPop() {
    if (_wrUpgTimer) { clearTimeout(_wrUpgTimer); _wrUpgTimer = null; }
    if (_wrUpgPop) { _wrUpgPop.remove(); _wrUpgPop = null; }
    document.querySelectorAll('.wr-upg.active').forEach(el => el.classList.remove('active'));
}

function wrShowUpgPop(targetEl, idx) {
    wrCloseUpgPop();
    wrCloseWordPops();
    const data = WR_UPGRADES[idx];
    if (!data) return;
    targetEl.classList.add('active');

    const pop = document.createElement('div');
    pop.className = 'wr-upg-pop';
    const altsHtml = (data.alts || []).map(a =>
        '<li class="wup-item"><div class="wup-en">' + apEsc(a.en) + '</div><div class="wup-cn">' + apEsc(a.cn) + '</div></li>'
    ).join('');

    pop.innerHTML = '<div class="wup-head">'
        + '<span class="wup-tag">' + apEsc(data.tag || '替换推荐') + '</span>'
        + '<span class="wup-tips">' + apEsc(data.tips || '考场可替换表达') + '</span>'
        + '</div>'
        + '<div class="wup-orig">当前表达：<b>' + apEsc(data.phrase) + '</b></div>'
        + '<ul class="wup-list">' + altsHtml + '</ul>'
        + '<div class="wup-foot">💡 默认版本最好背，考场想出彩可任选其一换用</div>';

    document.body.appendChild(pop);
    _wrUpgPop = pop;

    // 智能定位
    wrPopPlace(pop, targetEl);

    // 鼠标移入气泡时保持展开
    pop.addEventListener('mouseenter', () => {
        if (_wrUpgTimer) { clearTimeout(_wrUpgTimer); _wrUpgTimer = null; }
    });
    pop.addEventListener('mouseleave', () => {
        _wrUpgTimer = setTimeout(wrCloseUpgPop, 200);
    });
}

/**
 * 气泡水平定位（升级词 / 整句替换 / topic 共用）
 * 2026-11-25 改为【视口顶部固定浮层】：top 由 CSS .wr-upg-pop 的 top:calc(--nav-h+8px) 决定，
 * 不再跟随触发元素上下算位置 → 正文中间永远不被压；水平方向仍尽量贴着触发词、不出视口右沿。
 * fixed 定位用视口坐标，不加 scrollX（加了会随滚动跑偏）。
 */
function wrPopPlace(pop, targetEl) {
    const r = targetEl.getBoundingClientRect();
    const vw = document.documentElement.clientWidth;
    const pw = pop.offsetWidth;
    const G = 12;
    let left = r.left;
    if (left + pw > vw - G) left = vw - pw - G;
    if (left < G) left = G;
    pop.style.left = Math.round(left) + 'px';
}

/**
 * 点词卡统一贴词定位（查词 / 重点词 / 押题词 / 速记词共用，2026-11-27）
 * absolute + 文档坐标（跟 .word-pop 基类一致）：卡片紧贴被点的词，页面滚动时跟着词走，
 * 不会像 fixed 那样悬空错位。优先词下方 7px；下方放不下弹上方；两边都放不下选空间大的一侧，
 * 最后夹在视口内。卡片各自限高（.kw-pop max-height + overflow-y），不会铺满屏。
 */
function popNear(targetEl, pop, gap) {
    const G = (gap == null) ? 7 : gap;
    const r = targetEl.getBoundingClientRect();
    const vw = document.documentElement.clientWidth;
    const vh = document.documentElement.clientHeight;
    const pw = pop.offsetWidth, ph = pop.offsetHeight;
    let left = r.left + window.scrollX;
    if (left + pw > window.scrollX + vw - 12) left = window.scrollX + vw - pw - 12;
    if (left < window.scrollX + 8) left = window.scrollX + 8;
    const below = vh - r.bottom - G;      // 词下方视口可用高
    const above = r.top - G;              // 词上方视口可用高
    let vtop;
    if (below >= ph) vtop = r.bottom + G;                          // 下方放得下 → 紧贴词下
    else if (above >= ph) vtop = r.top - ph - G;                    // 上方放得下 → 弹上方
    else vtop = (above > below) ? (r.top - ph - G) : (r.bottom + G); // 都不够 → 空间大的一侧
    const maxTop = Math.max(8, vh - ph - 8);
    vtop = Math.max(8, Math.min(vtop, maxTop));
    pop.style.left = Math.round(left) + 'px';
    pop.style.top = Math.round(vtop + window.scrollY) + 'px';
}

/** 关掉所有「点词释义卡」（写作 / 押题 / 速记各一套），顶部替换卡弹出时互斥用 */
function wrCloseWordPops() {
    ['kwClose', 'ytWClose', 'wrCloseWordPop', 'rcClosePop'].forEach(fn => {
        if (typeof window[fn] === 'function') { try { window[fn](); } catch (e) { } }
    });
}

/** 取消三类悬浮卡的待弹计时器：点词查译时先调用，避免鼠标还停在替换句上时 timer 到点又弹卡把词卡顶掉（2026-11-28） */
function wrCancelPopTimers() {
    if (_wrSwTimer) { clearTimeout(_wrSwTimer); _wrSwTimer = null; }
    if (_wrUpgTimer) { clearTimeout(_wrUpgTimer); _wrUpgTimer = null; }
    if (_wrTopicTimer) { clearTimeout(_wrTopicTimer); _wrTopicTimer = null; }
    if (typeof wrSwClearIntent === 'function') wrSwClearIntent();
}

/* ==================== 整句可替换气泡（押题范文 / 模板骨架共用，2026-11-21） ====================
   用法：元素带 class="wr-swap" 且 data-swap = JSON({tag,tips,alts:[{en,cn}]})。
   默认正文仍是原句（好背、能直接套），悬停才列出「更贴这道题」的整句替换。
   与 .wr-upg 的分工：.wr-upg 是短语级同义升级（点击/悬停即出）；
   .wr-swap 是句子级替换，鼠标停留 320ms 才弹（2026-11-28 从 140ms 调大：太灵敏，想先点词查译时气泡抢弹出）；
   点词卡入口会先调 wrCancelPopTimers 撤掉待弹计时，保证点词优先。 */
let _wrSwPop = null, _wrSwTimer = null, _wrSwEl = null;
// 来源锁：气泡固定视口顶部，鼠标从下方绿框移向气泡必经上方绿框。
// 途经绿框的 mouseover 不得抢走气泡内容，否则看到的始终是「上面那句」的替换（2026-12-15）。
let _wrSwHoverEl = null, _wrSwIntentTimer = null, _wrSwPopHover = false;
const _WR_SW_GRACE = 800;   // 离开来源后的宽限：够鼠标走到顶部气泡，气泡 mouseenter 会清掉计时
const _WR_SW_INTENT = 700;  // 气泡开着时停到另一句多久才算「真想看这句」（途经远小于此值）

function wrSwClearIntent() {
    if (_wrSwIntentTimer) { clearTimeout(_wrSwIntentTimer); _wrSwIntentTimer = null; }
}

function wrSwClose() {
    wrSwClearIntent();
    if (_wrSwTimer) { clearTimeout(_wrSwTimer); _wrSwTimer = null; }
    if (_wrSwPop) { _wrSwPop.remove(); _wrSwPop = null; }
    if (_wrSwEl) { _wrSwEl.classList.remove('active'); _wrSwEl = null; }
    _wrSwHoverEl = null;
    _wrSwPopHover = false;
}

function wrSwShow(el) {
    let d = null;
    try { d = JSON.parse(el.getAttribute('data-swap') || ''); } catch (e) { return; }
    if (!d || !(d.alts || []).length) return;
    wrSwClose();
    if (typeof wrTopicClose === 'function') wrTopicClose();   // 顶部只留一张卡，不与 topic 卡叠
    wrCloseWordPops();                                        // 顶部卡与点词卡互斥，不叠两层
    el.classList.add('active');
    _wrSwEl = el;
    _wrSwHoverEl = el;

    const pop = document.createElement('div');
    pop.className = 'wr-upg-pop wr-swap-pop';
    // 优先用 data-swap 里的 orig（含 {{topic}} 等占位符），退回落 DOM 文本
    const orig = (d.orig || el.textContent || '').replace(/\s+/g, ' ').trim();
    const altsHtml = d.alts.map(a =>
        '<li class="wup-item"><div class="wup-en">' + apSwapText(a.en, true) + '</div><div class="wup-cn">' + apSwapText(a.cn, false) + '</div></li>'
    ).join('');
    // 本句译文：跟着「当前表达」一起显示，省得读者再点一次「译」
    const cn = (d.cn || '').replace(/\s+/g, ' ').trim();
    pop.innerHTML = '<div class="wup-head">'
        + '<span class="wup-tag">' + apEsc(d.tag || '可替换') + '</span>'
        + '<span class="wup-tips">' + apEsc(d.tips || '') + '</span>'
        + '</div>'
        + '<div class="wup-orig">当前表达：<b>' + apSwapText(orig, false) + '</b></div>'
        + (cn ? '<div class="wup-orig-cn">' + apSwapText(cn, false) + '</div>' : '')
        + '<ul class="wup-list">' + altsHtml + '</ul>';

    document.body.appendChild(pop);
    _wrSwPop = pop;
    wrPopPlace(pop, el);

    pop.addEventListener('mouseenter', () => {
        _wrSwPopHover = true;
        wrSwClearIntent();                 // 鼠标已进气泡＝确认看的是这一句，取消待切换
        if (_wrSwTimer) { clearTimeout(_wrSwTimer); _wrSwTimer = null; }
    });
    pop.addEventListener('mouseleave', () => {
        _wrSwPopHover = false;
        _wrSwTimer = setTimeout(wrSwClose, 200);
    });
}

/** 全局监听升级提示的 hover 与 click */
if (typeof document !== 'undefined') {
    document.addEventListener('mouseover', e => {
        if (!e.target.closest) return;
        const el = e.target.closest('.wr-upg');
        if (el && el.dataset.upgIdx != null) {
            if (_wrUpgTimer) { clearTimeout(_wrUpgTimer); _wrUpgTimer = null; }
            if (_wrSwPop) wrSwClose();
            wrShowUpgPop(el, Number(el.dataset.upgIdx));
            return;
        }
        const sw = e.target.closest('.wr-swap, .yt-swap');
        if (sw && sw.getAttribute('data-swap')) {
            // 气泡已开：途经其它绿框不切换内容（尤其鼠标正从下方句子移向顶部气泡时，
            // 会穿过上方绿框）。只有停稳 _WR_SW_INTENT ms 且没进气泡，才算真想看那句。
            if (_wrSwPop) {
                if (_wrSwEl === sw || _wrSwPopHover) { wrSwClearIntent(); return; }
                if (_wrSwIntentTimer && _wrSwHoverEl === sw) return;   // 同一句已排定，别重置计时
                wrSwClearIntent();
                _wrSwHoverEl = sw;
                _wrSwIntentTimer = setTimeout(() => {
                    _wrSwIntentTimer = null;
                    if (_wrSwPop && !_wrSwPopHover && _wrSwHoverEl === sw) wrSwShow(sw);
                }, _WR_SW_INTENT);
                return;
            }
            if (_wrSwTimer) { clearTimeout(_wrSwTimer); _wrSwTimer = null; }
            if (_wrUpgPop) wrCloseUpgPop();
            _wrSwTimer = setTimeout(() => wrSwShow(sw), 320);
        }
    });

    document.addEventListener('mouseout', e => {
        if (!e.target.closest) return;
        const el = e.target.closest('.wr-upg');
        if (el) {
            _wrUpgTimer = setTimeout(wrCloseUpgPop, 240);
        }
        const sw = e.target.closest('.wr-swap, .yt-swap');
        if (sw && !(e.relatedTarget && sw.contains(e.relatedTarget))) {
            if (_wrSwPop) wrSwClearIntent();              // 离开途经句＝放弃「看这句」的意图
            if (_wrSwTimer) { clearTimeout(_wrSwTimer); _wrSwTimer = null; }
            // 气泡开着且鼠标去往另一绿框/顶部气泡：给足行程宽限，途中 mouseover 气泡会清计时。
            // 真离开到正文/空白处仍按 220ms 收起，保证「移开即消失」的老行为不变。
            const rt = e.relatedTarget;
            const heading = !!_wrSwPop && !!rt && !!rt.closest
                && !!(rt.closest('.wr-swap, .yt-swap, .wr-upg-pop'));
            _wrSwTimer = setTimeout(wrSwClose, heading ? _WR_SW_GRACE : 220);
        }
    });

    document.addEventListener('click', e => {
        if (!e.target.closest) return;
        const el = e.target.closest('.wr-upg');
        if (el && el.dataset.upgIdx != null) {
            e.stopPropagation();
            if (_wrSwPop) wrSwClose();
            wrShowUpgPop(el, Number(el.dataset.upgIdx));
            return;
        }
        // 点句子也能开（手机上没 hover）；点词查释义时不抢事件
        const sw = e.target.closest('.wr-swap, .yt-swap');
        if (sw && sw.getAttribute('data-swap') && !e.target.closest('.yt-w, .kw')) {
            if (_wrSwPop && _wrSwEl === sw) wrSwClose(); else wrSwShow(sw);
            return;
        }
        if (_wrUpgPop && !e.target.closest('.wr-upg-pop')) wrCloseUpgPop();
        if (_wrSwPop && !e.target.closest('.wr-upg-pop')) wrSwClose();
    });

    // 页面滚动收起气泡；但气泡【内部滚动】不能关（否则拖 topic/替换卡的滚动条一拖就消失）
    document.addEventListener('scroll', e => {
        if (e.target && e.target.closest && e.target.closest('.wr-upg-pop')) return;
        wrSwClose();
        wrCloseUpgPop();   // 顶部固定卡随页面滚动收起，不挡新滚上来的正文
    }, { capture: true, passive: true });
    window.addEventListener('resize', () => { wrSwClose(); wrCloseUpgPop(); }, { passive: true });
}

/* ==================== {{topic}} 话题词气泡（2026-11-25） ====================
   {{topic}} 正文里是静态 chip；悬停弹「主题词·押题高频」候选（63 条，来自 writing_words.json）。
   点选只在气泡内预览整句替换效果，不改正文 / 不改数据。 */
let _wrTopicPop = null, _wrTopicTimer = null, _wrTopicEl = null, _wrTopicWords = null;

function wrTopicClose() {
    if (_wrTopicTimer) { clearTimeout(_wrTopicTimer); _wrTopicTimer = null; }
    if (_wrTopicPop) { _wrTopicPop.remove(); _wrTopicPop = null; }
    if (_wrTopicEl) { _wrTopicEl.classList.remove('active'); _wrTopicEl = null; }
}

function wrTopicLoad() {
    if (_wrTopicWords) return Promise.resolve(_wrTopicWords);
    return fetch('data/writing_words.json').then(r => r.json()).then(d => {
        const g = (d.groups || []).find(x => x.id === 'topic');
        _wrTopicWords = ((g && g.items) || []).map(x => ({ en: String(x.en || ''), cn: String(x.cn || ''), sub: String(x.sub || ''), tag: String(x.tag || '') }));
        return _wrTopicWords;
    }).catch(() => { _wrTopicWords = []; return _wrTopicWords; });
}

function wrTopicShow(el) {
    if (_wrTopicEl === el && _wrTopicPop) return;
    wrSwClose();
    if (typeof wrCloseUpgPop === 'function') wrCloseUpgPop();
    wrTopicClose();
    wrCloseWordPops();
    el.classList.add('active');
    _wrTopicEl = el;
    const sentence = el.closest('.wr-line, .wr-sent-en, .wr-frame-en') || el.parentElement;
    const orig = (sentence ? sentence.textContent : '').replace(/\s+/g, ' ').trim();

    const pop = document.createElement('div');
    pop.className = 'wr-upg-pop wr-topic-pop';
    pop.innerHTML = '<div class="wup-head"><span class="wup-tag">可替换话题词</span><span class="wup-tips">点选预览 · 不改正文</span></div>'
        + '<div class="wup-orig">原句：<b>' + apEsc(orig) + '</b></div>'
        + '<div class="wtp-list"><span class="wtp-loading">加载中…</span></div>';
    document.body.appendChild(pop);
    _wrTopicPop = pop;
    wrPopPlace(pop, el);

    wrTopicLoad().then(words => {
        if (_wrTopicPop !== pop) return;
        const list = pop.querySelector('.wtp-list');
        if (!words.length) { list.innerHTML = '<span class="wtp-loading">暂无话题词</span>'; wrPopPlace(pop, el); return; }
        const groups = {};
        words.forEach(w => { (groups[w.sub || '其他'] = groups[w.sub || '其他'] || []).push(w); });
        list.innerHTML = Object.keys(groups).map(k =>
            '<div class="wtp-grp"><div class="wtp-grp-n">' + apEsc(k) + '</div>'
            + groups[k].map((w, i) => '<button type="button" class="wtp-item" data-en="' + apEsc(w.en) + '" data-cn="' + apEsc(w.cn) + '">'
                + '<span class="wtp-en">' + apEsc(w.en) + '</span><span class="wtp-cn">' + apEsc(w.cn) + '</span></button>').join('')
            + '</div>').join('');
        wrPopPlace(pop, el);
    });
    pop.addEventListener('mouseenter', () => { if (_wrTopicTimer) { clearTimeout(_wrTopicTimer); _wrTopicTimer = null; } });
    pop.addEventListener('mouseleave', () => { _wrTopicTimer = setTimeout(wrTopicClose, 200); });
    pop.addEventListener('click', e => {
        const it = e.target.closest('.wtp-item');
        if (!it) return;
        e.stopPropagation();
        const prev = pop.querySelector('.wtp-preview');
        if (prev) prev.remove();
        const box = document.createElement('div');
        box.className = 'wtp-preview';
        box.innerHTML = '<b>预览：</b>' + apEsc(orig.replace(/topic/g, it.dataset.en))
            + '<span class="wtp-preview-cn">' + apEsc(it.dataset.cn || '') + '</span>';
        pop.appendChild(box);
        wrPopPlace(pop, el);
    });
}

if (typeof document !== 'undefined') {
    document.addEventListener('mouseover', e => {
        if (!e.target.closest) return;
        const t = e.target.closest('.wr-ph-topic');
        if (!t) return;
        if (_wrTopicEl === t && _wrTopicPop) return;
        if (_wrTopicTimer) { clearTimeout(_wrTopicTimer); _wrTopicTimer = null; }
        if (_wrSwTimer) { clearTimeout(_wrSwTimer); _wrSwTimer = null; }
        _wrTopicTimer = setTimeout(() => wrTopicShow(t), 260);
    });
    document.addEventListener('mouseout', e => {
        const t = e.target.closest && e.target.closest('.wr-ph-topic');
        if (t && !(e.relatedTarget && (t.contains(e.relatedTarget) || (_wrTopicPop && _wrTopicPop.contains(e.relatedTarget))))) {
            _wrTopicTimer = setTimeout(wrTopicClose, 220);
        }
    });
    document.addEventListener('click', e => {
        if (!e.target.closest) return;
        const t = e.target.closest('.wr-ph-topic');
        if (t && !e.target.closest('.wr-topic-pop')) {
            if (_wrTopicEl === t && _wrTopicPop) wrTopicClose(); else wrTopicShow(t);
            return;
        }
        if (_wrTopicPop && !e.target.closest('.wr-topic-pop')) wrTopicClose();
    }, true);
    document.addEventListener('scroll', e => {
        if (e.target && e.target.closest && e.target.closest('.wr-topic-pop')) return;
        wrTopicClose();
    }, { capture: true, passive: true });
    window.addEventListener('resize', wrTopicClose, { passive: true });
}

if (typeof window !== 'undefined') {
    window.wrShowUpgPop = wrShowUpgPop;
    window.wrCloseUpgPop = wrCloseUpgPop;
    window.wrSwClose = wrSwClose;
    window.wrTopicClose = wrTopicClose;
    window.popNear = popNear;
    window.wrCloseWordPops = wrCloseWordPops;
    window.wrCancelPopTimers = wrCancelPopTimers;
    window.WR_UPGRADES = WR_UPGRADES;
}

// 窄屏导航：12 项横向滚动时把当前页高亮项滚到可见中央（2026-12-05）
(function () {
    const links = document.querySelector('.nav-links');
    const active = links && links.querySelector('.nav-link.active');
    if (!links || !active || links.scrollWidth <= links.clientWidth) return;
    const lr = links.getBoundingClientRect();
    const ar = active.getBoundingClientRect();
    links.scrollLeft += (ar.left + ar.width / 2) - (lr.left + lr.width / 2);
})();

// ============ 顶栏 ⚙ 设置：字体大小 + 数据导出（2026-12-14） ============
// 字体档位全局生效（--ui-root-font），默认 17px（比浏览器默认大一档）；
// 导出走 storage.js 的 backupExport / exportWrong，未加载存储层的页面按需动态加载。
(function () {
    if (typeof window === 'undefined' || !document.body) return;
    const FONT_KEY = 'uiFontScale';
    const SIZES = [16, 17, 18, 19, 20];
    function fontIdx() {
        const v = parseInt(localStorage.getItem(FONT_KEY) || '1', 10);
        return Number.isFinite(v) && v >= 0 && v < SIZES.length ? v : 1;
    }
    function applyFont() {
        document.documentElement.style.setProperty('--ui-root-font', SIZES[fontIdx()] + 'px');
    }
    applyFont();

    window.uiFontStep = function (d) {
        const next = Math.max(0, Math.min(SIZES.length - 1, fontIdx() + d));
        localStorage.setItem(FONT_KEY, String(next));
        applyFont();
        document.querySelectorAll('.ui-font-val').forEach(el => { el.textContent = SIZES[next] + 'px'; });
        if (typeof window.renderArtSettings === 'function' && !document.getElementById('uiSettings')) renderArtSettings();
    };

    // 未加载 storage.js 的页面（押题/小作文/带练/词库等）按需加载后再导出
    function withStorage(fn) {
        if (typeof window.backupExport === 'function' && typeof window.exportWrong === 'function') { fn(); return; }
        if (window.__uiStorageLoading) { window.__uiStorageLoading.then(fn); return; }
        window.__uiStorageLoading = new Promise((resolve, reject) => {
            const s = document.createElement('script');
            s.src = 'js/storage.js';
            s.onload = resolve;
            s.onerror = () => reject(new Error('存储模块加载失败'));
            document.head.appendChild(s);
        });
        window.__uiStorageLoading.then(fn).catch(e => toast('加载存储模块失败：' + e.message));
    }
    window.uiExportBackup = function () { withStorage(() => window.backupExport()); };
    window.uiExportWrong = function () { withStorage(() => window.exportWrong()); };
    // 导入备份（含词句练习收藏 ex_fav_v1，合并去重不覆盖本机）
    window.uiImportBackup = function () {
        let inp = document.getElementById('bakImportUi');
        if (!inp) {
            inp = document.createElement('input');
            inp.type = 'file';
            inp.id = 'bakImportUi';
            inp.accept = '.json,application/json';
            inp.style.display = 'none';
            inp.addEventListener('change', () => withStorage(() => window.backupImport(inp)));
            document.body.appendChild(inp);
        }
        inp.value = '';
        inp.click();
    };

    // 精读页已有自己的 ⚙ 设置面板，在 article.js 内扩展，此处不重复注入
    if (document.getElementById('artSettingsBtn')) return;

    const tools = document.querySelector('.nav-tools');
    if (!tools) return;
    const btn = document.createElement('button');
    btn.className = 'nav-switch';
    btn.id = 'uiSettingsBtn';
    btn.title = '设置：字体大小、导出备份/错题';
    btn.setAttribute('onclick', 'event.stopPropagation();toggleUiSettings()');
    btn.textContent = '⚙ 设置';
    tools.appendChild(btn);

    const panel = document.createElement('div');
    panel.className = 'float-panel';
    panel.id = 'uiSettings';
    panel.hidden = true;
    panel.innerHTML = `
        <div class="ss-title">字体大小 <span class="ss-tip ui-font-val">${SIZES[fontIdx()]}px</span></div>
        <div class="ss-row"><span class="ss-act">页面字号</span>
            <span class="ui-fs-btns"><button class="ss-key" onclick="uiFontStep(-1)">A−</button><button class="ss-key" onclick="uiFontStep(1)">A＋</button></span></div>
        <div class="ss-title">数据导出 / 导入</div>
        <div class="ss-row"><button class="ss-key wide" onclick="uiExportBackup()">导出备份（全部数据）</button></div>
        <div class="ss-row"><button class="ss-key wide" onclick="uiImportBackup()">导入备份（含词句收藏）</button></div>
        <div class="ss-row"><button class="ss-key wide" onclick="uiExportWrong()">导出错题 CSV</button></div>`;
    panel.addEventListener('click', e => e.stopPropagation());
    document.body.appendChild(panel);

    window.toggleUiSettings = function () {
        if (panel.hidden) panel.hidden = false;
        else panel.hidden = true;
    };
    window.hideUiSettings = function () { panel.hidden = true; };
    document.addEventListener('click', e => {
        if (panel.hidden) return;
        if (e.target.closest && (e.target.closest('#uiSettings') || e.target.closest('#uiSettingsBtn'))) return;
        panel.hidden = true;
    });
})();
