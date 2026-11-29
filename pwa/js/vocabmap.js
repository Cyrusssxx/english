/* 生词汇总（nearmap 第三个按钮）：读本机生词本，按出处文章主题分组。
 * 主题真源 data/topic_map.json（阅读 Text1-4 的 5 类）；新题型/完形/翻译/作文无主题标注 → 归「其他」。
 * 同一个词跨多篇文章只算一条（IndexedDB 按 word 唯一，另按 seq 保首次加入的那篇）。
 * 只展示，不改生词本数据；「仅精选难词」复用 data/hardwords.json 的 isHard。 */
(function () {
    'use strict';

    var CATS = ['政法', '商业经济', '科学科技', '教育文化历史', '社会生活', '其他'];
    var TOPIC = {};       // article_id -> {cat, ...}
    var SRC = {};         // norm(例句) -> {a: article_id, s: sentence_id}
    var ROWS = [];        // 去重后的生词记录
    var HARD_OK = false;
    var F = { exam: '', year: '', cat: '', kind: '', hard: true, q: '' };

    function esc(s) {
        return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
            return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
        });
    }
    function meta(v) {
        var id = String(v.article_id || '');
        var m = id.match(/^(?:en1_)?(\d{4})_/);
        return { exam: id.indexOf('en1_') === 0 ? '英语一' : (m ? '英语二' : ''), year: m ? m[1] : '', id: id };
    }
    function catOf(v) {
        var m = meta(v);
        return (TOPIC[m.id] && TOPIC[m.id].cat) || '其他';
    }
    function isPhrase(w) { return /\s/.test(String(w || '').trim()); }
    /* 与 tools/build_vocab_src_map.py 的 norm 规则一致 */
    function vmNorm(s) {
        return String(s || '').trim().toLowerCase().replace(/\s+/g, ' ')
            .replace(/[\u2018\u2019]/g, "'").replace(/[^a-z0-9' ]/g, '').trim();
    }
    /* 批量导入的词条常缺 article_id，但带真题例句；按例句反查补来源（只改内存，不写回生词本） */
    function fillSource(v) {
        if (v.article_id) return;
        var m = SRC[vmNorm(v.example_en)];
        if (m && m.a) {
            v.article_id = m.a;
            if (!v.sentence_id) v.sentence_id = m.s || '';
        }
    }

    function match(v) {
        var m = meta(v);
        if (F.exam && m.exam !== F.exam) return false;
        if (F.year && m.year !== F.year) return false;
        if (F.cat && catOf(v) !== F.cat) return false;
        if (F.kind === 'word' && isPhrase(v.word)) return false;
        if (F.kind === 'phrase' && !isPhrase(v.word)) return false;
        if (F.hard && HARD_OK && typeof isHard === 'function' && !isHard(v.word)) return false;
        if (F.q && (String(v.word || '') + ' ' + String(v.meaning || '')).toLowerCase().indexOf(F.q) < 0) return false;
        return true;
    }

    function rowHtml(v) {
        var m = meta(v);
        var link = m.id
            ? '<a href="article.html?id=' + encodeURIComponent(m.id) +
              (v.sentence_id ? '#' + encodeURIComponent(v.sentence_id) : '') + '">原句 →</a>'
            : '';
        var src = m.year ? (m.year + (m.exam === '英语一' ? ' 英一' : ' 英二')) : (m.id || '自建/导入');
        return '<div class="vm-item"><b>' + esc(v.word) + '</b><span>' + esc(v.meaning || '') + '</span>' +
            '<small>' + esc(src) + '</small>' + link + '</div>';
    }

    function render() {
        var rows = ROWS.filter(match);
        var words = rows.filter(function (v) { return !isPhrase(v.word); }).length;
        var cnt = document.getElementById('vmCount');
        if (cnt) {
            cnt.textContent = '共 ' + rows.length + ' 条（单词 ' + words + ' / 词组 ' + (rows.length - words) + '）' +
                (F.hard && HARD_OK ? ' · 仅精选难词' : '');
        }
        var html = '';
        CATS.forEach(function (cat) {
            var list = rows.filter(function (v) { return catOf(v) === cat; });
            if (!list.length) return;
            html += '<div class="ph-card"><h3>' + esc(cat) + '<span class="ph-n">' + list.length + '</span></h3>' +
                '<div class="vm-list">' + list.map(rowHtml).join('') + '</div></div>';
        });
        var box = document.getElementById('vmContent');
        if (box) box.innerHTML = html ? '<div class="ph-grid">' + html + '</div>'
            : '<p style="color:var(--text-light)">没有匹配的词。放宽筛选或取消「仅精选难词」试试。</p>';
    }

    function chip(f, v, label, on) {
        return '<button type="button" class="wn-chip' + (on ? ' on' : '') + '" data-f="' + f + '" data-v="' + esc(v) + '">' + esc(label) + '</button>';
    }

    function buildFilters() {
        var years = [];
        ROWS.forEach(function (v) { var y = meta(v).year; if (y && years.indexOf(y) < 0) years.push(y); });
        years.sort(function (a, b) { return b.localeCompare(a); });
        var html = '<span class="wn-chip-lb">科目</span>' +
            chip('exam', '', '全部', !F.exam) + chip('exam', '英语二', '英二', F.exam === '英语二') +
            chip('exam', '英语一', '英一', F.exam === '英语一') +
            '<span class="wn-chip-lb">主题</span>' +
            chip('cat', '', '全部', !F.cat) + CATS.map(function (c) { return chip('cat', c, c, F.cat === c); }).join('') +
            '<span class="wn-chip-lb">年份</span><select id="vmYear"><option value="">全部年份</option>' +
            years.map(function (y) { return '<option value="' + y + '">' + y + ' 年</option>'; }).join('') + '</select>' +
            '<select id="vmKind"><option value="">单词 / 词组</option><option value="word">仅单词</option><option value="phrase">仅词组</option></select>' +
            '<label class="vm-hard"><input type="checkbox" id="vmHard"' + (F.hard ? ' checked' : '') + '> 仅精选难词</label>';
        var bar = document.getElementById('vmFilters');
        if (bar) bar.innerHTML = html;
    }

    function bindFilters() {
        var bar = document.getElementById('vmFilters');
        if (bar) bar.addEventListener('click', function (e) {
            var b = e.target.closest ? e.target.closest('.wn-chip') : null;
            if (!b) return;
            var f = b.getAttribute('data-f'), v = b.getAttribute('data-v');
            F[f] = v;
            [].slice.call(bar.querySelectorAll('.wn-chip[data-f="' + f + '"]')).forEach(function (x) {
                x.classList.toggle('on', x === b);
            });
            render();
        });
        var y = document.getElementById('vmYear');
        if (y) y.addEventListener('change', function () { F.year = y.value; render(); });
        var k = document.getElementById('vmKind');
        if (k) k.addEventListener('change', function () { F.kind = k.value; render(); });
        var h = document.getElementById('vmHard');
        if (h) h.addEventListener('change', function () { F.hard = h.checked; render(); });
        var q = document.getElementById('vmSearch');
        if (q) q.addEventListener('input', function () { F.q = String(q.value || '').trim().toLowerCase(); render(); });
    }

    async function vmInit() {
        var box = document.getElementById('vmContent');
        try {
            await migrateVocabDecks();
            var all = await vocabByDeck('__all__');
            all.sort(function (a, b) { return (a.seq || 0) - (b.seq || 0); });
            var seen = new Set();
            ROWS = all.filter(function (v) {
                var w = String(v.word || '').trim();
                if (!w || seen.has(w)) return false;
                seen.add(w);
                return true;
            });
            try {
                var r = await fetch('data/topic_map.json');
                TOPIC = await r.json();
            } catch (e) { TOPIC = {}; }
            try {
                var r2 = await fetch('data/vocab_src_map.json');
                SRC = await r2.json();
            } catch (e) { SRC = {}; }
            ROWS.forEach(fillSource);
            try {
                await loadHardwords();
                HARD_OK = typeof isHardLoaded === 'function' && isHardLoaded();
            } catch (e) { HARD_OK = false; }
            if (!HARD_OK) {
                var h = document.getElementById('vmHard');
                if (h) { h.checked = false; h.disabled = true; h.parentNode.title = '精选难词表未加载，筛选已禁用'; }
                F.hard = false;
            }
            buildFilters();
            bindFilters();
            render();
        } catch (e) {
            if (box) box.innerHTML = '<p style="color:var(--text-light)">生词本读取失败：' + esc(e && e.message || e) + '</p>';
        }
    }

    vmInit();
})();
