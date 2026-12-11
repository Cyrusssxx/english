/* 小作文带练页：data/small_drill.json 驱动。
   五步内容来自讲义 PDF 第 32–33 页；第三、五步的成句已按本站小作文模板骨架替换。 */
(function () {
    'use strict';

    const $ = id => document.getElementById(id);
    const NARROW = 1180;
    let D = null;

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
        const parts = String(en).split(/\[\[|\]\]/);
        return parts.map((p, i) => p ? '<span class="' + (i % 2 ? 'sd-skel' : 'sd-fill') + '">' + esc(p) + '</span>' : '').join('');
    }

    function plain(en) {
        return String(en).replace(/\[\[|\]\]/g, '');
    }

    function loadToc() {
        try { return localStorage.getItem('sd_toc_folded') === '1'; } catch (e) { return false; }
    }

    function saveToc(folded) {
        try { localStorage.setItem('sd_toc_folded', folded ? '1' : '0'); } catch (e) { /* 无痕模式忽略 */ }
    }

    function applyFold(folded) {
        document.body.classList.toggle('wr-toc-folded', folded);
        if (folded) closeToc();
        saveToc(folded);
        const b = $('sdTocFold');
        if (b) b.textContent = folded ? '› 展开' : '‹ 收起';
    }

    function openToc() {
        document.body.classList.add('wr-toc-open');
        const m = $('sdTocMask');
        if (m) m.hidden = false;
    }

    function closeToc() {
        document.body.classList.remove('wr-toc-open');
        const m = $('sdTocMask');
        if (m) m.hidden = true;
    }

    function bindToc() {
        const fold = $('sdTocFold'), tab = $('sdTocTab'), mask = $('sdTocMask');
        if (fold) fold.addEventListener('click', () => applyFold(!document.body.classList.contains('wr-toc-folded')));
        if (tab) tab.addEventListener('click', () => {
            if (window.innerWidth <= NARROW) openToc(); else applyFold(false);
        });
        if (mask) mask.addEventListener('click', closeToc);
        applyFold(loadToc());
        if ($('sdTocList')) {
            $('sdTocList').addEventListener('click', e => {
                const a = e.target.closest('a');
                if (!a) return;
                if (window.innerWidth <= NARROW) closeToc();
            });
        }
    }

    function buildToc() {
        const box = $('sdTocList');
        if (!box || !D) return;
        box.innerHTML = D.steps.map(s =>
            '<a class="lv1" href="#sd-step-' + s.no + '" data-sd-step="' + s.no + '">' + esc(s.title.replace(/（[^）]*）/g, '')) + '</a>'
        ).join('');
    }

    function tocSpy() {
        const links = document.querySelectorAll('[data-sd-step]');
        if (!links.length) return;
        let active = '1';
        links.forEach(a => {
            const sec = document.getElementById('sd-step-' + a.dataset.sdStep);
            if (sec && sec.getBoundingClientRect().top <= 130) active = a.dataset.sdStep;
        });
        links.forEach(a => a.classList.toggle('on', a.dataset.sdStep === active));
    }

    function renderPrompt() {
        const p = D.prompt;
        $('sdPrompt').innerHTML =
            '<div class="sd-prompt-tag">' + esc(p.tag) + '</div>' +
            '<p class="sd-prompt-en">' + nl(p.en) + '</p>' +
            '<p class="sd-prompt-cn">' + esc(p.cn) + '</p>';
    }

    function renderStep1(s) {
        return '<section class="sd-block sw-block" id="sd-step-1">' +
            '<h2 class="sw-h2">第一步 · ' + esc(s.title) + '</h2>' +
            '<div class="sd-cards">' +
                '<div class="sd-card"><h3>审题分析</h3><p>' + rich(s.analysis) + '</p></div>' +
                '<div class="sd-card"><h3>写作思路</h3><p>' + rich(s.thinking) + '</p></div>' +
            '</div></section>';
    }

    function renderStep2(s) {
        const rows = s.rows.map(r =>
            '<tr><td class="sd-t-func">' + esc(r.func) + '</td>' +
            '<td class="sd-t-pdf">' + esc(r.pdf) + '</td>' +
            '<td class="sd-t-no">' + esc(r.no) + '</td>' +
            '<td class="sd-t-tpl"><span class="sd-en">' + esc(r.tpl) + '</span><span class="sd-cn">' + esc(r.tplCn) + '</span></td></tr>'
        ).join('');
        return '<section class="sd-block sw-block" id="sd-step-2">' +
            '<h2 class="sw-h2">第二步 · ' + esc(s.title) + '</h2>' +
            '<p class="sd-note">' + rich(s.note) + '</p>' +
            '<div class="sd-table-wrap"><table class="sd-table"><thead><tr>' +
            '<th>功能</th><th>讲义原句</th><th>序号</th><th>我的模板对应（背这个）</th>' +
            '</tr></thead><tbody>' + rows + '</tbody></table></div></section>';
    }

    function renderStep3(s) {
        const paras = s.paras.map(p => {
            const sents = p.sents.map(x =>
                '<button type="button" class="sd-sent" data-sd-sent>' +
                    '<span class="sd-sent-en">' + skeletonHtml(x.en) + '</span>' +
                    '<span class="sd-sent-src">' + esc(x.src) + '</span>' +
                    '<span class="sd-sent-cn">' + esc(x.cn) + '</span>' +
                '</button>'
            ).join('');
            return '<div class="sd-para">' +
                '<div class="sd-para-label">第 ' + p.no + ' 段</div>' +
                '<div class="sd-para-body">' + sents + '</div>' +
                '<button type="button" class="sd-para-cn-btn" data-sd-para-cn>📖 本段译文</button>' +
                '<div class="sd-para-cn" hidden>' + esc(p.cn) + '</div>' +
                '</div>';
        }).join('');

        const tips = s.tips.map(t => '<li>' + rich(t) + '</li>').join('');

        return '<section class="sd-block sw-block" id="sd-step-3">' +
            '<h2 class="sw-h2">第三步 · ' + esc(s.title) + '</h2>' +
            '<p class="sd-note">' + esc(s.instruction) + '　<span class="sd-wc">' + s.wordCount + ' 词</span>' +
            '<button type="button" class="sd-copy" data-sd-copy>复制模板替换版</button></p>' +
            '<details class="sd-ref"><summary>讲义原稿 · 默写后再展开对照</summary>' +
                '<div class="sd-ref-grid"><div><h4>英文</h4><pre>' + esc(s.pdfEn) + '</pre></div>' +
                '<div><h4>译文</h4><pre class="sd-ref-cn">' + esc(s.pdfCn) + '</pre></div></div>' +
            '</details>' +
            '<div class="sd-legend">蓝色 = 模板骨架照抄；黄色 = 按题目填的内容。点句子看中文。</div>' +
            '<div class="sd-letter">' +
                '<div class="sd-sal">' + esc(s.salutation) + '</div>' + paras +
                '<div class="sd-sig">' + nl(s.close) + '</div>' +
            '</div>' +
            '<ul class="sd-tips">' + tips + '</ul>' +
            '</section>';
    }

    function renderStep4(s) {
        const rows = s.rows.map(r =>
            '<tr><td>' + esc(r.year) + '</td><td>' + esc(r.type) + '</td><td>' + esc(r.level) + '</td></tr>'
        ).join('');
        return '<section class="sd-block sw-block" id="sd-step-4">' +
            '<h2 class="sw-h2">第四步 · ' + esc(s.title) + '</h2>' +
            '<div class="sd-table-wrap"><table class="sd-table sd-table-sm"><thead><tr>' +
            '<th>年份</th><th>题型</th><th>难度</th></tr></thead><tbody>' + rows + '</tbody></table></div>' +
            '<p class="sd-note">' + rich(s.note) + '</p></section>';
    }

    function renderStep5(s) {
        const rows = s.rows.map(r =>
            '<tr><td class="sd-t-pdf"><span class="sd-en">' + esc(r.pdf) + '</span><span class="sd-cn">' + esc(r.cn) + '</span></td>' +
            '<td class="sd-t-where">' + esc(r.where) + '</td>' +
            '<td class="sd-t-tpl"><span class="sd-en"><b>' + esc(r.tpl) + '</b></span><span class="sd-cn">' + esc(r.tplCn) + '</span>' +
            '<span class="sd-src">' + esc(r.src) + '</span></td></tr>'
        ).join('');
        return '<section class="sd-block sw-block" id="sd-step-5">' +
            '<h2 class="sw-h2">第五步 · ' + esc(s.title) + '</h2>' +
            '<p class="sd-note">' + rich(s.note) + '</p>' +
            '<div class="sd-table-wrap"><table class="sd-table"><thead><tr>' +
            '<th>讲义原句（仅对照）</th><th>用在哪</th><th>我的模板替换（背这个）</th>' +
            '</tr></thead><tbody>' + rows + '</tbody></table></div></section>';
    }

    function copyLetter() {
        const s = D.steps[2];
        const lines = [s.salutation, ''];
        s.paras.forEach(p => {
            p.sents.forEach(x => lines.push(plain(x.en)));
            lines.push('');
        });
        lines.push(s.close.replace(/\n/g, '\n'));
        const text = lines.join('\n');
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

    function bindContent() {
        document.addEventListener('click', e => {
            const sent = e.target.closest('[data-sd-sent]');
            if (sent) { sent.classList.toggle('open'); return; }
            const pc = e.target.closest('[data-sd-para-cn]');
            if (pc) {
                const box = pc.nextElementSibling;
                if (box) {
                    box.hidden = !box.hidden;
                    pc.textContent = box.hidden ? '📖 本段译文' : '🙈 收起本段译文';
                }
                return;
            }
            if (e.target.closest('[data-sd-copy]')) copyLetter();
        });
    }

    function render() {
        $('sdKicker').textContent = D.meta.kicker;
        $('sdTitle').textContent = '✍️ ' + D.meta.title;
        $('sdDesc').textContent = D.meta.desc;
        $('sdSource').textContent = '来源：' + D.meta.sourceNote;
        renderPrompt();
        const html = D.steps.map(s => {
            if (s.no === 1) return renderStep1(s);
            if (s.no === 2) return renderStep2(s);
            if (s.no === 3) return renderStep3(s);
            if (s.no === 4) return renderStep4(s);
            return renderStep5(s);
        }).join('');
        $('sdSteps').innerHTML = html;
        buildToc();
        bindToc();
        bindContent();
        window.addEventListener('scroll', tocSpy, { passive: true });
        tocSpy();
    }

    fetch('data/small_drill.json', { cache: 'no-cache' })
        .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
        .then(d => { D = d; render(); })
        .catch(err => {
            $('sdPrompt').innerHTML = '<p class="sd-err">带练数据加载失败：' + esc(err.message) + '</p>';
        });
})();
