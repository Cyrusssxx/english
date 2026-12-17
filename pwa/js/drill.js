/* 带练页：大作文 data/big_drill.json / 小作文 data/small_drill.json，左上角切换。
   顶部切年份，一篇五步。第三、五步句子按本站模板骨架重写。 */
(function () {
    'use strict';

    const $ = id => document.getElementById(id);
    let D = null;
    let cur = 0;
    let mode = 'small'; // big | small
    const DATA_FILE = { big: 'data/big_drill.json', small: 'data/small_drill.json' };
    const YEAR_KEY = { big: 'sd_year_big', small: 'sd_year_small' };
    const STEP_LABEL = ['审题', '选句', '默写', '辐射', '升级'];

    function esc(s) {
        return String(s == null ? '' : s).replace(/[&<>"']/g, c => ({
            '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
        })[c]);
    }

    /* 数据里只允许 <b> 强调，其余标签一律转义 */
    function rich(s) {
        return esc(s).replace(/&lt;b&gt;/g, '<b>').replace(/&lt;\/b&gt;/g, '</b>');
    }

    function nl(s) {
        return esc(s).replace(/\n/g, '<br>');
    }

    function say(msg) {
        if (typeof toast === 'function') toast(msg);
    }

    /* [[模板骨架]] 高亮，其余是按题目填的内容 */
    function skeletonHtml(en) {
        const s = String(en);
        if (s.indexOf('[[') < 0) return esc(s);
        const parts = s.split(/\[\[|\]\]/);
        return parts.map((p, i) => p ? '<span class="' + (i % 2 ? 'sd-skel' : 'sd-fill') + '">' + esc(p) + '</span>' : '').join('');
    }

    function plain(en) {
        return String(en).replace(/\[\[|\]\]/g, '');
    }

    function loadCur() {
        try {
            const y = Number(localStorage.getItem(YEAR_KEY[mode]));
            const i = D.papers.findIndex(p => p.year === y);
            return i >= 0 ? i : 0;
        } catch (e) { return 0; }
    }

    function saveCur() {
        try { localStorage.setItem(YEAR_KEY[mode], String(D.papers[cur].year)); } catch (e) { /* 无痕模式忽略 */ }
    }

    function buildYearbar() {
        $('sdYearbar').innerHTML = D.papers.map((p, i) =>
            '<button type="button" class="sd-year' + (i === cur ? ' on' : '') + '" data-sd-year="' + i + '" role="tab" aria-selected="' + (i === cur) + '">' +
            '<b>' + p.year + '</b><span>' + esc(p.type) + '</span><i>' + p.level + '</i></button>'
        ).join('');
    }

    function buildStepbar() {
        $('sdStepbar').innerHTML = STEP_LABEL.map((label, i) =>
            '<a class="sd-step-link" href="#sd-step-' + (i + 1) + '" data-sd-step="' + (i + 1) + '">' +
            '<em>' + (i + 1) + '</em>' + label + '</a>'
        ).join('');
    }

    function renderPrompt(p) {
        $('sdPromptTag').textContent = p.prompt.tag;
        /* 大作文题目带原图；小作文无图则跳过 */
        const fig = p.prompt.img
            ? '<figure class="sd-prompt-fig">' +
                '<a href="' + esc(p.prompt.img) + '" target="_blank" rel="noopener">' +
                    '<img src="' + esc(p.prompt.img) + '" loading="lazy" alt="' + esc(p.year) + ' 年英语二大作文图表">' +
                '</a>' +
                (p.prompt.caption ? '<figcaption>' + esc(p.prompt.caption) + '</figcaption>' : '') +
              '</figure>'
            : '';
        $('sdPrompt').innerHTML =
            '<p class="sd-prompt-en">' + nl(p.prompt.en) + '</p>' +
            '<p class="sd-prompt-cn">' + esc(p.prompt.cn) + '</p>' + fig;
    }

    function renderStep1(s) {
        return '<section class="sd-block sw-block" id="sd-step-1">' +
            '<h2 class="sw-h2"><span class="sd-step-no">1</span> ' + esc(s.title) + '</h2>' +
            '<div class="sd-cards">' +
                '<div class="sd-card"><h3>审题分析</h3><p>' + rich(s.analysis) + '</p></div>' +
                '<div class="sd-card"><h3>写作思路</h3><p>' + rich(s.thinking) + '</p>' +
                    (s.thinking2 ? '<p class="sd-think"><b>第二段</b>' + esc(s.thinking2) + '</p>' : '') +
                    (s.thinking3 ? '<p class="sd-think"><b>第三段</b>' + esc(s.thinking3) + '</p>' : '') +
                '</div>' +
            '</div></section>';
    }

    function rowsTable(rows, head, cls) {
        return '<div class="sd-table-wrap"><table class="sd-table ' + (cls || '') + '"><thead><tr>' +
            head.map(h => '<th>' + h + '</th>').join('') + '</tr></thead><tbody>' + rows + '</tbody></table></div>';
    }

    function renderStep2(s) {
        const rows = s.rows.map(r =>
            '<tr>' +
            '<td data-l="功能">' + esc(r.func) + '</td>' +
            '<td data-l="讲义原句">' + esc(r.pdf) + '</td>' +
            '<td data-l="序号">' + esc(r.no) + '</td>' +
            '<td data-l="我的模板"><span class="sd-en">' + skeletonHtml(r.tpl) + '</span><span class="sd-cn">' + esc(r.tplCn) + '</span></td>' +
            '</tr>'
        ).join('');
        return '<section class="sd-block sw-block" id="sd-step-2">' +
            '<h2 class="sw-h2"><span class="sd-step-no">2</span> ' + esc(s.title) + '</h2>' +
            '<p class="sd-note">' + esc(s.note) + '</p>' +
            rowsTable(rows, ['功能', '讲义原句', '序号', '我的模板（背这个）']) + '</section>';
    }

    function renderStep3(s, wc) {
        const paras = s.paras.map(p => {
            const sents = p.sents.map(x =>
                '<button type="button" class="sd-sent" data-sd-sent>' +
                    '<span class="sd-sent-en">' + skeletonHtml(x.en) + '</span>' +
                    '<span class="sd-sent-src">' + esc(x.src) + '</span>' +
                    '<span class="sd-sent-cn">' + esc(x.cn) + '</span>' +
                '</button>'
            ).join('');
            return '<div class="sd-para">' +
                '<div class="sd-para-head"><span class="sd-para-label">第 ' + p.no + ' 段</span>' +
                '<button type="button" class="sd-para-cn-btn" data-sd-para-cn>📖 本段译文</button></div>' +
                '<div class="sd-para-body">' + sents + '</div>' +
                '<div class="sd-para-cn" hidden>' + esc(p.cn) + '</div>' +
                '</div>';
        }).join('');

        const tips = s.tips.map(t => '<li>' + rich(t) + '</li>').join('');

        return '<section class="sd-block sw-block" id="sd-step-3">' +
            '<h2 class="sw-h2"><span class="sd-step-no">3</span> ' + esc(s.title) + '</h2>' +
            '<div class="sd-step3-bar">' +
                '<span class="sd-wc">正文 ' + wc + ' 词</span>' +
                '<button type="button" class="sd-copy" data-sd-copy>复制模板替换版</button>' +
            '</div>' +
            '<p class="sd-note">' + esc(s.instruction) + '</p>' +
            '<details class="sd-ref"><summary>讲义原稿 · 默写后再展开对照</summary>' +
                '<div class="sd-ref-grid"><div><h4>英文</h4><pre>' + esc(s.pdfEn) + '</pre></div>' +
                '<div><h4>译文</h4><pre class="sd-ref-cn">' + esc(s.pdfCn) + '</pre></div></div>' +
            '</details>' +
            '<div class="sd-legend">蓝色 = 模板骨架照抄；黄色 = 按题目填的内容。点句子看中文。</div>' +
            '<div class="sd-letter">' +
                (s.salutation ? '<div class="sd-sal">' + esc(s.salutation) + '</div>' : '') + paras +
                (s.close ? '<div class="sd-sig">' + nl(s.close) + '</div>' : '') +
            '</div>' +
            '<ul class="sd-tips">' + tips + '</ul>' +
            '</section>';
    }

    function renderStep4(s) {
        const rows = s.rows.map(r =>
            '<tr><td data-l="年份">' + esc(r.year) + '</td><td data-l="题型">' + esc(r.type) + '</td><td data-l="难度">' + esc(r.level) + '</td></tr>'
        ).join('');
        return '<section class="sd-block sw-block" id="sd-step-4">' +
            '<h2 class="sw-h2"><span class="sd-step-no">4</span> ' + esc(s.title) + '</h2>' +
            rowsTable(rows, ['年份', '题型', '难度'], 'sd-table-sm') +
            '<p class="sd-note">' + rich(s.note) + '</p></section>';
    }

    function renderStep5(s) {
        const rows = s.rows.map(r =>
            '<tr>' +
            '<td data-l="讲义原句"><span class="sd-en">' + esc(r.pdf) + '</span><span class="sd-cn">' + esc(r.cn) + '</span></td>' +
            '<td data-l="用在哪">' + esc(r.where) + '</td>' +
            '<td data-l="我的模板"><span class="sd-en">' + skeletonHtml(r.tpl) + '</span><span class="sd-cn">' + esc(r.tplCn) + '</span>' +
            '<span class="sd-src">' + esc(r.src) + '</span></td></tr>'
        ).join('');
        return '<section class="sd-block sw-block" id="sd-step-5">' +
            '<h2 class="sw-h2"><span class="sd-step-no">5</span> ' + esc(s.title) + '</h2>' +
            '<p class="sd-note">' + esc(s.note) + '</p>' +
            rowsTable(rows, ['讲义原句（仅对照）', '用在哪', '我的模板替换（背这个）']) + '</section>';
    }

    function copyLetter() {
        const s = D.papers[cur].steps[2];
        const lines = [];
        if (s.salutation) lines.push(s.salutation, '');
        s.paras.forEach(p => {
            p.sents.forEach(x => lines.push(plain(x.en)));
            lines.push('');
        });
        if (s.close) lines.push(s.close);
        const text = lines.join('\n').trim();
        if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(text).then(() => say('已复制模板替换版'), () => fallbackCopy(text));
        } else fallbackCopy(text);
    }

    function fallbackCopy(text) {
        const ta = document.createElement('textarea');
        ta.value = text;
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        try { document.execCommand('copy'); say('已复制模板替换版'); } catch (e) { say('复制失败，请手动选择'); }
        document.body.removeChild(ta);
    }

    function renderPaper() {
        const p = D.papers[cur];
        buildYearbar();
        buildStepbar();
        renderPrompt(p);
        $('sdSteps').innerHTML = p.steps.map(s => {
            if (s.no === 1) return renderStep1(s);
            if (s.no === 2) return renderStep2(s);
            if (s.no === 3) return renderStep3(s, p.wordCount);
            if (s.no === 4) return renderStep4(s);
            return renderStep5(s);
        }).join('');
        stepSpy();
    }

    function stepSpy() {
        const links = document.querySelectorAll('[data-sd-step]');
        if (!links.length) return;
        let active = '1';
        links.forEach(a => {
            const sec = document.getElementById('sd-step-' + a.dataset.sdStep);
            if (sec && sec.getBoundingClientRect().top <= 140) active = a.dataset.sdStep;
        });
        links.forEach(a => a.classList.toggle('on', a.dataset.sdStep === active));
    }

    function buildModebar() {
        document.querySelectorAll('[data-sd-mode]').forEach(b => {
            b.classList.toggle('on', b.dataset.sdMode === mode);
            b.setAttribute('aria-selected', String(b.dataset.sdMode === mode));
        });
    }

    function bind() {
        $('sdYearbar').addEventListener('click', e => {
            const b = e.target.closest('[data-sd-year]');
            if (!b) return;
            cur = Number(b.dataset.sdYear);
            saveCur();
            renderPaper();
            window.scrollTo(0, 0);
        });
        document.addEventListener('click', e => {
            const mb = e.target.closest('[data-sd-mode]');
            if (mb) {
                const m = mb.dataset.sdMode;
                if (m !== mode) {
                    mode = m;
                    try { localStorage.setItem('sd_mode', m); } catch (e) { /* 无痕模式忽略 */ }
                    loadData();
                }
                return;
            }
            const sent = e.target.closest('[data-sd-sent]');
            if (sent) { sent.classList.toggle('open'); return; }
            const pc = e.target.closest('[data-sd-para-cn]');
            if (pc) {
                const para = pc.closest('.sd-para');
                const box = para && para.querySelector('.sd-para-cn');
                if (box) {
                    box.hidden = !box.hidden;
                    pc.textContent = box.hidden ? '📖 本段译文' : '🙈 收起译文';
                }
                return;
            }
            if (e.target.closest('[data-sd-copy]')) copyLetter();
        });
        window.addEventListener('scroll', stepSpy, { passive: true });
    }

    function render() {
        $('sdKicker').textContent = D.meta.kicker;
        $('sdTitle').textContent = '✍️ ' + D.meta.title;
        $('sdDesc').textContent = D.meta.desc;
        $('sdSource').textContent = '来源：' + D.meta.sourceNote;
        buildModebar();
        cur = loadCur();
        renderPaper();
    }

    function loadData() {
        fetch(DATA_FILE[mode], { cache: 'no-cache' })
            .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
            .then(d => { D = d; render(); })
            .catch(err => {
                $('sdPrompt').innerHTML = '<p class="sd-err">带练数据加载失败：' + esc(err.message) + '</p>';
            });
    }

    try { if (localStorage.getItem('sd_mode') === 'big') mode = 'big'; } catch (e) { /* 无痕模式忽略 */ }
    bind();
    loadData();
})();
