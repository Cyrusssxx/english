/* 悬浮替换气泡「来源锁」回归（2026-12-15）
   场景：气泡固定在视口顶部；用户悬停下方绿框 A，鼠标上移去点气泡，
   途中经过上方绿框 B/C。途经不得把气泡内容切成 B/C（原 bug：一经过就变上面那句）。
   真离开气泡后应能正常给下一句开气泡。走真实 mouseover/mouseout/延迟。 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');
const PWA = path.join(__dirname, '..', 'pwa');
const read = p => fs.readFileSync(path.join(PWA, p), 'utf8');

let ok = true;
const fail = m => { ok = false; console.log('FAIL ' + m); };
const pass = m => console.log('OK   ' + m);
const wait = ms => new Promise(r => setTimeout(r, ms));

const DATA = {
    'data/yati.json': read('data/yati.json'),
    'data/dict.json': read('data/dict.json'),
    'data/phrases.json': read('data/phrases.json'),
    'data/hardwords.json': read('data/hardwords.json'),
};
const dom = new JSDOM(read('yati.html'), { runScripts: 'outside-only', url: 'http://localhost/yati.html', pretendToBeVisual: true });
const W = dom.window, D = W.document;
W.fetch = url => {
    const key = String(url).split('?')[0];
    const body = DATA[key];
    return Promise.resolve({ ok: body != null, status: body != null ? 200 : 404,
        json: () => Promise.resolve(body != null ? JSON.parse(body) : {}), text: () => Promise.resolve(body || '') });
};
for (const f of ['js/common.js', 'js/dict.js', 'js/kwpop.js', 'js/yati.js']) {
    try { W.eval(read(f)); } catch (e) { fail(f + ' 执行异常: ' + e.message); }
}

const mo = el => el.dispatchEvent(new W.MouseEvent('mouseover', { bubbles: true }));
const mout = (el, to) => el.dispatchEvent(new W.MouseEvent('mouseout', { bubbles: true, relatedTarget: to }));
const orig = () => { const p = D.querySelector('.wr-swap-pop'); return p ? p.querySelector('.wup-orig b').textContent.trim() : null; };

(async () => {
    await wait(500);
    W.ytOpen(6);
    await wait(100);
    const els = [...D.querySelectorAll('#ytMEssay .yt-jsent.yt-swap')];
    if (els.length < 3) { fail('NO6 可替换句不足 3 条，无法测途径'); done(); return; }
    const A = els[2], B = els[1], C = els[0];
    const txt = el => (el.textContent || '').replace(/\s+/g, ' ').trim();

    mo(A); await wait(400);
    const want = txt(A);
    if (orig() !== want) fail('悬停 A 后气泡当前表达不是 A 原句');
    else pass('悬停 A 弹出 A 的气泡');

    // 鼠标上移途经 B、C，每句短暂停留（远小于意图阈值）
    mout(A, B); mo(B); await wait(200);
    mout(B, C); mo(C); await wait(200);
    if (orig() !== want) fail('途经上方绿框后气泡被切成上面那句：' + String(orig()).slice(0, 40));
    else pass('途经 B/C 后气泡仍是 A（来源锁生效）');

    // 进入顶部气泡并停留：确认看的是 A
    const pop = D.querySelector('.wr-swap-pop');
    if (!pop) fail('气泡在行程中消失');
    else {
        pop.dispatchEvent(new W.MouseEvent('mouseenter'));
        await wait(400);
        if (orig() !== want) fail('鼠标进气泡后内容变了');
        else pass('鼠标进气泡停留，内容仍是 A');
        pop.dispatchEvent(new W.MouseEvent('mouseleave'));
    }

    await wait(320);
    if (orig()) fail('离开气泡后未收起');
    else pass('离开气泡 200ms 后收起');

    // 重新悬停另一句仍正常弹它的气泡
    mo(C); await wait(400);
    if (orig() !== txt(C)) fail('重新悬停 C 未弹 C 的气泡');
    else pass('锁释放后可正常切换到另一句');

    done();
})();

function done() { console.log(ok ? 'SWAP LOCK ALL PASS' : 'SWAP LOCK HAS FAILURES'); if (!ok) process.exitCode = 1; }
