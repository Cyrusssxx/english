/* 2026-12-05：第二段衔接词短语级可替换专项回归。
   默认正文不动（One point worth noting is that 保留），悬停/点击看同档换法；
   点词查译仍优先，占位符芯片不被拆，词组卡不与替换气泡抢。 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');
const PWA = path.join(__dirname, '..', 'pwa');
const html = fs.readFileSync(path.join(PWA, 'smallwriting.html'), 'utf8');
const swjson = fs.readFileSync(path.join(PWA, 'data/small_writing.json'), 'utf8');
const ctxjson = fs.readFileSync(path.join(PWA, 'data/sw_ctx.json'), 'utf8');
const kwjson = fs.readFileSync(path.join(PWA, 'data/writing_keywords.json'), 'utf8');

let ok = true;
const fail = m => { ok = false; console.log('FAIL ' + m); };
const pass = m => console.log('OK   ' + m);

const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'http://localhost/smallwriting.html', pretendToBeVisual: true });
const { window } = dom;
const LS = {};
Object.defineProperty(window, 'localStorage', { value: {
  getItem: k => (k in LS ? LS[k] : null), setItem: (k, v) => { LS[k] = String(v); },
  removeItem: k => { delete LS[k]; }, clear: () => { for (const k in LS) delete LS[k]; }
} });
window.fetch = url => {
  let body = null;
  if (url.indexOf('small_writing.json') >= 0) body = swjson;
  else if (url.indexOf('sw_ctx.json') >= 0) body = ctxjson;
  else if (url.indexOf('writing_keywords.json') >= 0) body = kwjson;
  return Promise.resolve({ ok: body !== null, status: body !== null ? 200 : 404, json: () => Promise.resolve(JSON.parse(body || '{}')) });
};
try { window.eval(fs.readFileSync(path.join(PWA, 'js/common.js'), 'utf8')); } catch (e) {}
try { window.eval(fs.readFileSync(path.join(PWA, 'js/kwpop.js'), 'utf8')); } catch (e) {}
try { window.eval(fs.readFileSync(path.join(PWA, 'js/smallwriting.js'), 'utf8')); } catch (e) { fail('脚本执行异常: ' + e.message); }

const d = window.document;
const wait = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  await wait(250);

  // 1. 功能句卡第二段骨架挂上 .sw-linker.wr-swap
  const links = [...d.querySelectorAll('#swFuncCards .sw-linker')];
  if (!links.length) fail('第二段骨架没挂 .sw-linker');
  pass('功能句卡第二段挂衔接词替换 ' + links.length + ' 处');

  // 2. data-swap JSON 合法、alts 有内容、orig 是默认衔接词
  const first = links[0];
  if (!first.classList.contains('wr-swap')) fail('衔接词缺 .wr-swap，气泡不弹');
  let d0 = null;
  try { d0 = JSON.parse(first.getAttribute('data-swap')); } catch (e) { fail('data-swap 非合法 JSON: ' + e.message); }
  if (!d0 || !d0.alts || !d0.alts.length) fail('data-swap 没有 alts');
  if (!d0.orig) fail('data-swap 没有 orig');
  if (!d0.alts.every(a => a.en && a.cn)) fail('替换项缺 en 或 cn');
  pass('data-swap 合法，orig=' + d0.orig + '，alts ' + d0.alts.length + ' 条');

  // 3. 默认正文仍是 One point worth noting is that（用户拍板保留）；
  //    气泡候选 2026-12-11 换成直接切入说法（As for 已引出，别再叠加"值得注意"）
  const allOrig = links.map(el => { try { return JSON.parse(el.getAttribute('data-swap')).orig; } catch (e) { return ''; } });
  if (!allOrig.includes('One point worth noting is that')) fail('默认第一点衔接词不在替换表里');
  const onePt = links.find(el => (el.getAttribute('data-swap') || '').indexOf('One point worth noting is that') >= 0);
  if (!onePt) fail('找不到 One point worth noting is that 替换点');
  else {
    const alts = JSON.parse(onePt.getAttribute('data-swap')).alts.map(a => a.en);
    ['In the first place,', 'First of all,', 'The first point is that'].forEach(x => {
      if (!alts.includes(x)) fail('第一点候选缺 ' + x);
    });
    ['It is worth noting that', 'Notably,', 'First and foremost,', 'Above all,', 'In particular,'].forEach(x => {
      if (alts.includes(x)) fail('第一点候选仍是冗余引出词: ' + x);
    });
    if (alts.includes('Last but not least,')) fail('第一点候选混入已删的 Last but not least');
  }
  pass('默认第一点保留；候选为直接切入说法，无"值得注意"类叠加、无 Last but not least');

  // 4. 衔接词本体仍可逐词点译（.sw-w），且点词带 data-cx 语境义
  const words = onePt.querySelectorAll('.sw-w');
  if (!words.length) fail('衔接词本体没拆出 .sw-w，点词查译失效');
  const worth = [...words].find(w => w.getAttribute('data-w') === 'worth');
  if (worth && !worth.getAttribute('data-cx')) fail('worth 缺语境义 data-cx（worth noting 搭配）');
  pass('衔接词本体逐词可点，worth 带语境义=' + (worth && worth.getAttribute('data-cx')));

  // 5. 占位符芯片不被拆词（改渲染顺序后最常见的回归）
  const chips = d.querySelectorAll('#swFuncCards .sw-fill-ph');
  if (!chips.length) fail('占位符芯片没了');
  const broken = [...chips].filter(c => c.querySelector('.sw-w') || c.querySelector('.sw-linker'));
  if (broken.length) fail('占位符被拆开: ' + broken.length);
  pass('占位符芯片保持完整，未被拆词或插入替换点');

  // 6. 点词优先：swWBind 捕获阶段 stopPropagation，不能让替换气泡顶掉词卡
  worth.dispatchEvent(new window.MouseEvent('click', { bubbles: true, cancelable: true }));
  await wait(30);
  if (!d.querySelector('.sw-wpop')) fail('点 worth 没弹词卡（替换气泡可能抢了事件）');
  if (d.querySelector('.wr-swap-pop')) fail('点词时替换气泡仍弹出，优先级错');
  pass('点词优先：弹词卡，不弹替换气泡');

  // 7. 句子库三视图也覆盖（swKwPh 同走 swRichSeg）
  window.eval('swView="theme"; swRender();');
  await wait(40);
  const themeLinks = d.querySelectorAll('#swContent .sw-linker');
  if (!themeLinks.length) fail('功能主题视图没挂衔接词替换');
  pass('功能主题视图挂替换 ' + themeLinks.length + ' 处');

  console.log(ok ? '\nALL PASS' : '\nSOME FAILED');
  process.exit(ok ? 0 : 1);
})();
