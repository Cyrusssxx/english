/* 词句练习页：静态数据驱动，主题词库 + 句子仿写；收藏与回写草稿存 localStorage */
(function () {
    'use strict';

    const FAV_KEY = 'ex_fav_v1';
    const DRAFT_PREFIX = 'ex_pr_v1:';
    const SOURCES = [
        { id: 'site', label: '原站词句' },
        { id: 'big_tpl', label: '大作文模板' },
        { id: 'small_tpl', label: '小作文模板' },
        { id: 'yati', label: '押题范文' },
        { id: 'added', label: '后续新增' },
    ];
    let EX = null;
    let favs = new Set();
    let prList = [];
    let prIdx = 0;

    const $ = id => document.getElementById(id);

    function esc(s) {
        return String(s == null ? '' : s).replace(/[&<>"']/g, c => ({
            '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
        })[c]);
    }

    function loadArr(key) {
        try {
            const v = JSON.parse(localStorage.getItem(key) || '[]');
            return Array.isArray(v) ? v : [];
        } catch (e) { return []; }
    }

    function say(msg) {
        if (typeof toast === 'function') toast(msg);
    }

    function favKey(entry) {
        return entry.en + '|' + entry.zh;
    }

    function topicById(id) {
        return (EX.topics || []).find(t => t.id === String(id));
    }

    function sourceOf(e) {
        if (e.source) return e.source;
        const r = String(e.role || '');
        if (r.indexOf('大作文模板') === 0) return 'big_tpl';
        if (r.indexOf('小作文模板') === 0) return 'small_tpl';
        if (r.indexOf('押题范文') === 0) return 'yati';
        if (r.indexOf('功能句') === 0) return 'added';
        return 'site';
    }

    function fillSelect(sel, list, allLabel) {
        if (!sel) return;
        sel.innerHTML = '<option value="">' + esc(allLabel) + '</option>' + list.map(x =>
            '<option value="' + esc(x.value) + '">' + esc(x.label) + '</option>').join('');
    }

    // ── 主题词库 ─────────────────────────────────────────
    function exRenderLibrary() {
        const list = $('exList');
        if (!list || !EX) return;
        const topic = $('exTopic').value;
        const source = $('exSource') ? $('exSource').value : '';
        const q = $('exSearch').value.trim().toLowerCase();
        const onlyFav = $('exFavOnly').checked;
        const rows = [];
        (EX.topics || []).forEach(t => {
            if (topic && t.id !== topic) return;
            t.entries.forEach(e => {
                if (source && sourceOf(e) !== source) return;
                if (onlyFav && !favs.has(favKey(e))) return;
                const hay = [e.en, e.zh, e.example || '', e.exampleZh || '', e.role].join(' ').toLowerCase();
                if (q && hay.indexOf(q) < 0) return;
                rows.push({ t: t, e: e });
            });
        });
        $('exCount').textContent = '共 ' + rows.length + ' 条' + (topic ? ' · ' + (topicById(topic) || {}).title : '');
        list.innerHTML = rows.map(({ t, e }) => {
            const key = favKey(e);
            const star = favs.has(key) ? '★' : '☆';
            const eg = String(e.example || '').trim();
            const egZh = String(e.exampleZh || '').trim();
            return '<li class="ex-item" data-en="' + esc(e.en) + '" data-source="' + esc(sourceOf(e)) + '" data-fav="' + esc(key) + '">' +
                '<div class="ex-main"><div class="ex-en"><b>' + esc(e.en) + '</b>' +
                '<span class="ex-role">' + esc(e.role) + '</span></div>' +
                '<div class="ex-zh">' + esc(e.zh) + '</div></div>' +
                '<div class="ex-eg-wrap"><p class="ex-eg" lang="en">' + esc(eg) + '</p>' +
                (egZh ? '<p class="ex-eg-zh">' + esc(egZh) + '</p>' : '') + '</div>' +
                '<div class="ex-acts">' +
                '<button type="button" class="ex-icon" data-act="copy" title="复制 ' + esc(e.en) + '">⧉</button>' +
                '<button type="button" class="ex-icon' + (favs.has(key) ? ' on' : '') + '" data-act="fav" title="收藏">' + star + '</button>' +
                '</div></li>';
        }).join('') || '<li class="ex-empty">没有匹配的词语。</li>';
    }

    function exCopy(text) {
        if (!text) return;
        try {
            if (navigator.clipboard && navigator.clipboard.writeText) {
                navigator.clipboard.writeText(text).then(() => say('已复制'), () => fallbackCopy(text));
            } else fallbackCopy(text);
        } catch (e) { fallbackCopy(text); }
    }

    function fallbackCopy(text) {
        try {
            const ta = document.createElement('textarea');
            ta.value = text;
            ta.style.position = 'fixed';
            ta.style.left = '-9999px';
            document.body.appendChild(ta);
            ta.select();
            if (document.execCommand) document.execCommand('copy');
            document.body.removeChild(ta);
            say('已复制');
        } catch (e) { say('复制失败，请选中文字手动复制。'); }
    }

    function exToggleFav(key) {
        if (!key) return;
        if (favs.has(key)) { favs.delete(key); say('已取消收藏'); }
        else { favs.add(key); say('已收藏'); }
        try { localStorage.setItem(FAV_KEY, JSON.stringify([...favs])); } catch (e) { /* 隐私模式忽略 */ }
        exRenderLibrary();
    }

    /* 换设备迁移：导出成 en|zh 键数组；导入去重合并，绝不覆盖已有收藏 */
    function normalizeFavList(text) {
        const v = JSON.parse(String(text).trim());
        if (!Array.isArray(v)) throw new Error('不是收藏列表');
        // 容错：若粘进来的是整份备份 JSON，取其中的 expressions_fav
        const list = v.length === 1 && v[0] && typeof v[0] === 'object' && v[0].version
            ? (v[0].expressions_fav || []) : v;
        if (!Array.isArray(list)) throw new Error('没有收藏字段');
        return list.filter(x => typeof x === 'string' && x.indexOf('|') > 0);
    }

    function exExportFav() {
        const box = $('exFavExportBox');
        const out = $('exFavOut');
        if (!box || !out) return;
        out.value = JSON.stringify([...favs]);
        $('exFavExportN').textContent = String(favs.size);
        box.hidden = false;
        out.focus();
        out.select();
        try { if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(out.value); } catch (e) { /* 手动全选兜底 */ }
        if (box.scrollIntoView) box.scrollIntoView({ block: 'nearest' });
    }

    function exImportFav() {
        const box = $('exFavImportBox');
        if (!box) return;
        box.hidden = false;
        $('exFavIn').focus();
        if (box.scrollIntoView) box.scrollIntoView({ block: 'nearest' });
    }

    function exConfirmImportFav() {
        const inp = $('exFavIn');
        let incoming;
        try { incoming = normalizeFavList(inp.value); }
        catch (e) { say('格式不对，请粘导出框里的原文'); return; }
        if (!incoming.length) { say('没有可导入的收藏'); return; }
        const before = favs.size;
        incoming.forEach(k => favs.add(k));
        try { localStorage.setItem(FAV_KEY, JSON.stringify([...favs])); } catch (e) { /* 隐私模式忽略 */ }
        $('exFavImportBox').hidden = true;
        inp.value = '';
        exRenderLibrary();
        say('导入 ' + incoming.length + ' 条，新增 ' + (favs.size - before) + ' 条');
    }

    // ── 句子仿写 ─────────────────────────────────────────
    function prFiltered() {
        const topic = $('prTopic').value;
        const level = $('prLevel').value;
        return (EX.exercises || []).filter(x =>
            (!topic || x.topicId === topic) && (!level || x.level === level));
    }

    function prSaveDraft() {
        const ta = $('prAnswer');
        if (!ta || !prList[prIdx]) return;
        try { localStorage.setItem(DRAFT_PREFIX + prList[prIdx].id, ta.value); } catch (e) { /* 忽略 */ }
    }

    function exRenderPractice() {
        if (!EX || !$('prCard')) return;
        prList = prFiltered();
        if (prIdx >= prList.length) prIdx = 0;
        $('prCount').textContent = '共 ' + prList.length + ' 道';
        $('prPos').textContent = prList.length ? (prIdx + 1) + ' / ' + prList.length : '0 / 0';
        const box = $('prCard');
        if (!prList.length) {
            box.innerHTML = '<p class="ex-empty">当前主题还没有仿写题。</p>';
            return;
        }
        const x = prList[prIdx];
        let draft = '';
        try { draft = localStorage.getItem(DRAFT_PREFIX + x.id) || ''; } catch (e) { /* 忽略 */ }
        const t = topicById(x.topicId);
        box.innerHTML = '<article class="ex-pr" data-id="' + esc(x.id) + '">' +
            '<div class="ex-pr-head"><span class="ex-pr-level">' + esc(x.level) + '</span>' +
            '<h3>' + esc(x.title) + '</h3><span class="ex-pr-topic">' + esc(t ? t.title : '') + '</span></div>' +
            '<p class="ex-pr-task"><b>仿写任务：</b>' + esc(x.task) + '</p>' +
            '<p class="ex-pr-pattern"><b>句式：</b>' + esc(x.pattern) + '</p>' +
            '<label class="ex-pr-label" for="prAnswer">我的回写</label>' +
            '<textarea id="prAnswer" class="ex-pr-input" rows="5" maxlength="1000" lang="en" placeholder="按中文提示写一句英文…">' + esc(draft) + '</textarea>' +
            '<details class="ex-ref"><summary>查看参考写法与自查清单</summary>' +
            '<p class="ex-ref-row"><b>范句：</b><span lang="en">' + esc(x.model) + '</span></p>' +
            '<p class="ex-ref-row"><b>参考写法：</b><span lang="en">' + esc(x.reference) + '</span></p>' +
            '<ul class="ex-checks">' + (x.checks || []).map(c => '<li>' + esc(c) + '</li>').join('') + '</ul>' +
            '</details>' +
            '<div class="ex-pr-actions"><button type="button" class="ex-btn" data-act="copyref">复制范句</button>' +
            '<button type="button" class="ex-btn" data-act="copymine">复制我的仿写</button></div>' +
            '</article>';
    }

    function exMove(step) {
        if (!prList.length) return;
        prSaveDraft();
        prIdx = (prIdx + step + prList.length) % prList.length;
        exRenderPractice();
        const ta = $('prAnswer');
        if (ta) ta.focus();
    }

    function exSwitchTab(name) {
        const lib = name !== 'practice';
        $('exLibrary').hidden = !lib;
        $('exPractice').hidden = lib;
        document.querySelectorAll('.ex-tab').forEach(b => {
            const on = b.dataset.tab === (lib ? 'library' : 'practice');
            b.classList.toggle('active', on);
            b.setAttribute('aria-selected', on ? 'true' : 'false');
        });
        if (!lib) exRenderPractice();
    }

    // ── 事件 ─────────────────────────────────────────────
    function exBind() {
        document.addEventListener('click', e => {
            const tab = e.target.closest && e.target.closest('.ex-tab');
            if (tab) { exSwitchTab(tab.dataset.tab); return; }
            const btn = e.target.closest && e.target.closest('button[data-act]');
            if (!btn) return;
            const act = btn.dataset.act;
            if (act === 'copy' || act === 'copyref' || act === 'copymine') {
                const row = btn.closest('.ex-item');
                const card = btn.closest('.ex-pr');
                const text = act === 'copy' ? (row && row.dataset.en)
                    : act === 'copyref' ? (card && card.querySelector('.ex-ref-row span').textContent)
                        : ($('prAnswer') && $('prAnswer').value);
                exCopy(text);
            } else if (act === 'fav') {
                const row = btn.closest('.ex-item');
                if (row) exToggleFav(row.dataset.fav);
            }
        });
        document.addEventListener('input', e => {
            if (e.target && e.target.id === 'prAnswer') prSaveDraft();
        });
        ['exTopic', 'exSource', 'exSearch', 'exFavOnly'].forEach(id => {
            const el = $(id);
            if (!el) return;
            el.addEventListener(id === 'exSearch' ? 'input' : 'change', exRenderLibrary);
        });
        $('exClear').addEventListener('click', () => {
            $('exTopic').value = '';
            $('exSource').value = '';
            $('exSearch').value = '';
            $('exFavOnly').checked = false;
            exRenderLibrary();
        });
        if ($('exExportFav')) $('exExportFav').addEventListener('click', exExportFav);
        if ($('exImportFav')) $('exImportFav').addEventListener('click', exImportFav);
        if ($('exFavImportGo')) $('exFavImportGo').addEventListener('click', exConfirmImportFav);
        $('prTopic').addEventListener('change', () => { prIdx = 0; exRenderPractice(); });
        $('prLevel').addEventListener('change', () => { prIdx = 0; exRenderPractice(); });
        $('prPrev').addEventListener('click', () => exMove(-1));
        $('prNext').addEventListener('click', () => exMove(1));
    }

    async function exInit() {
        try {
            const res = await fetch('data/expressions.json', { cache: 'no-cache' });
            if (!res.ok) throw new Error('HTTP ' + res.status);
            EX = await res.json();
        } catch (e) {
            $('exList').innerHTML = '<li class="ex-empty">数据加载失败，请刷新重试</li>';
            return;
        }
        favs = new Set(loadArr(FAV_KEY));
        const m = EX.meta || {};
        const allEntries = (EX.topics || []).reduce((a, t) => a.concat(t.entries || []), []);
        if ($('exSubtitle')) {
            $('exSubtitle').textContent = (m.topics || EX.topics.length) + ' 个主题 · ' +
                (m.entries || 0) + ' 条词句' + (m.customEntries ? '（含自有 ' + m.customEntries + '）' : '') +
                (m.addedEntries ? '（新增 ' + m.addedEntries + '）' : '') +
                ' · ' + (m.exercises || 0) + ' 道仿写题，全部离线可用';
        }
        fillSelect($('exSource'), SOURCES.map(s => ({
            value: s.id,
            label: s.label + '（' + allEntries.filter(e => sourceOf(e) === s.id).length + '）',
        })), '全部来源');
        fillSelect($('exTopic'), EX.topics.map(t => ({ value: t.id, label: t.title })), '全部主题');
        fillSelect($('prTopic'), EX.topics.map(t => ({ value: t.id, label: t.title })), '全部主题');
        fillSelect($('prLevel'), [...new Set(EX.exercises.map(x => x.level))].map(x => ({ value: x, label: x })), '全部类型');
        exBind();
        exRenderLibrary();
        exRenderPractice();
    }

    window.EX_DATA = () => EX;
    window.exRenderLibrary = exRenderLibrary;
    window.exRenderPractice = exRenderPractice;
    window.exSwitchTab = exSwitchTab;
    window.exMove = exMove;
    window.exToggleFav = exToggleFav;
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', exInit);
    else exInit();
})();
