/* 完形填空定位联动回归（2026-12-08）：
 * 修复前：jumpQ 用 scrollIntoView → 连带滚 window，点正文空位时左侧正文被拽到固定位置；
 *         题号条点击只滚右边题块，不理左边正文空位。
 * 修复后：① 题号条点击 → 右栏 quizScroll + 左栏 window 双向定位；
 *        ② 点正文空位 → 只滚右栏 quizScroll，window.scrollTo 零调用；
 *        ③ 题号条按钮 / 题块 / 正文空位三处 active-q 高亮互斥。
 * 用法: NODE_PATH=E:/deps_cache/jsdom-test/node_modules node tools/_dom_test_cloze_focus.js
 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('jsdom');
const ROOT = path.resolve(__dirname, '..');
const PWA = path.join(ROOT, 'pwa');
const AID = '2010_cloze';
const yearData = JSON.parse(fs.readFileSync(path.join(PWA, 'data', '2010.json'), 'utf8'));
const article = (yearData.articles || []).find(a => a.id === AID);
if (!article || article.type !== 'cloze') { console.log('FAIL: 无 2010_cloze 夹具'); process.exit(1); }

function makeDom() {
    const html = fs.readFileSync(path.join(PWA, 'article.html'), 'utf8');
    const dom = new JSDOM(html, {
        url: 'http://localhost/article.html?id=' + AID,
        runScripts: 'outside-only', pretendToBeVisual: true,
    });
    const w = dom.window;
    const LS = { readMode: 'quiz' };
    Object.defineProperty(w, 'localStorage', { value: {
        getItem: k => (k in LS ? LS[k] : null), setItem: (k, v) => { LS[k] = String(v); },
        removeItem: k => { delete LS[k]; }, clear: () => { for (const k in LS) delete LS[k]; }
    }});
    w.fetch = () => Promise.resolve({ ok: false, json: () => Promise.resolve({}), text: () => Promise.resolve('') });
    w.scrollCalls = [];
    w.scrollTo = (o) => { w.scrollCalls.push(o); };
    w.alert = () => {}; w.confirm = () => true; w.toast = () => {};
    // jsdom 里 getBoundingClientRect 全 0，给需要滚动的元素造坐标：元素在容器视野外
    const libs = ['common.js', 'storage.js', 'dict.js', 'annotate.js', 'article.js']
        .map(f => fs.readFileSync(path.join(PWA, 'js', f), 'utf8')).join('\n;\n')
        .replace(/\ninit\(\);\s*$/, '\n/* init 跳过：本测试只验定位函数 */');
    w.eval(libs + '\n;article = ' + JSON.stringify(article) + ';');
    // 造最小 DOM：右栏滚动容器 + 题号条 + 两道题块；左栏正文空位
    const quizScroll = w.document.getElementById('quizScroll');
    quizScroll.innerHTML = article.questions.slice(0, 3).map(q =>
        `<div class="qblock cloze-q" id="q-${q.id}"><span class="q-no">Q${q.number}</span></div>`).join('');
    w.document.getElementById('quizJumpbar').innerHTML = article.questions.slice(0, 3).map(q =>
        `<button class="qj-btn" id="qj-${q.id}">Q${q.number}</button>`).join('');
    w.document.getElementById('readPane').innerHTML =
        article.questions.slice(0, 3).map(q => `<p><span class="blank" id="blank-${q.number}">[${q.number}]</span> text</p>`).join('');
    // 坐标桩：scrollTop=0，容器高 400；题 1 在容器上方(-200)，题 3 在容器下方(600)
    w.document.getElementById('quizScroll').getBoundingClientRect = () => ({ top: 100, bottom: 500, left: 0, right: 400, height: 400, width: 400 });
    [1, 2, 3].forEach((n, i) => {
        const top = [ -80, 200, 900 ][i];
        const el = w.document.getElementById('blank-' + n);
        const blk = w.document.getElementById('q-' + article.questions[i].id);
        el.getBoundingClientRect = () => ({ top, bottom: top + 20, left: 0, right: 60, height: 20, width: 60 });
        blk.getBoundingClientRect = () => ({ top, bottom: top + 40, left: 0, right: 380, height: 40, width: 380 });
    });
    return dom;
}

const q1 = article.questions[0], q2 = article.questions[1], q3 = article.questions[2];
let dom = makeDom();
let w = dom.window;
let fail = [];

// 1. 点题号条 Q3：右栏题块与左栏空位都滚，window.scrollTo 有调用
w.scrollCalls.length = 0;
w.document.getElementById('quizScroll').scrollTop = 0;
w.jumpQ(q3.id);
{
    const st = w.document.getElementById('quizScroll').scrollTop;
    if (!(st > 0)) fail.push('题号条点击未滚右栏 quizScroll: ' + st);
    if (!w.scrollCalls.length) fail.push('题号条点击未滚左栏 window');
}

// 2. 三处高亮同时挂上，且互斥（再点 Q1 后 Q3 全部清除）
{
    const on3 = [
        w.document.getElementById('qj-' + q3.id).classList.contains('active-q'),
        w.document.getElementById('q-' + q3.id).classList.contains('active-q'),
        w.document.getElementById('blank-' + q3.number).classList.contains('active-q'),
    ];
    if (on3.some(x => !x)) fail.push('题号条点击三处高亮未全挂: ' + on3.join(','));
}
w.jumpQ(q1.id);
{
    const old = [
        w.document.getElementById('qj-' + q3.id).classList.contains('active-q'),
        w.document.getElementById('q-' + q3.id).classList.contains('active-q'),
        w.document.getElementById('blank-' + q3.number).classList.contains('active-q'),
    ];
    if (old.some(Boolean)) fail.push('切换题号后旧高亮未清: ' + old.join(','));
}

// 3. 点正文空位 Q3：只滚右栏，window.scrollTo 零调用（核心 bug）
w.scrollCalls.length = 0;
w.document.getElementById('quizScroll').scrollTop = 0;
{
    const ev = { stopPropagation() {} };
    w.onBlankClick(ev, q3.number);
    const st = w.document.getElementById('quizScroll').scrollTop;
    if (!(st > 0)) fail.push('点空位未滚右栏题块: ' + st);
    if (w.scrollCalls.length) fail.push('点空位滚了 window（正文乱跳）: ' + JSON.stringify(w.scrollCalls));
}
// 4. 点空位后高亮也切到对应题
if (!w.document.getElementById('q-' + q3.id).classList.contains('active-q')) fail.push('点空位右栏题块未高亮');

// 5. 空位在视野内时，题号条点击不重复滚 window
dom = makeDom(); w = dom.window;
w.scrollCalls.length = 0;
w.jumpQ(q2.id);   // q2 坐标 top=200，在 100..500 视野内
if (w.scrollCalls.length) fail.push('空位已在视野内仍滚了 window: ' + JSON.stringify(w.scrollCalls));

if (fail.length) { console.log('FAIL\n - ' + fail.join('\n - ')); process.exit(1); }
console.log('ALL PASS 完形填空双向定位：题号条两侧滚 / 点空位只滚右栏 / 高亮互斥 / 视野内不空滚');
process.exit(0);   // jsdom 的 resize/scroll 监听会挂住 event loop
