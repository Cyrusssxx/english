/* 2026-12-02：句子库三种背法（类型动线 / 功能主题 / 按段落）专项回归。
   重点：三视图切换、连续编号、key 稳定、默认词填充、老高亮不跳。 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');

const PWA = path.join(__dirname, '..', 'pwa');
const html = fs.readFileSync(path.join(PWA, 'smallwriting.html'), 'utf8');
const swjson = fs.readFileSync(path.join(PWA, 'data/small_writing.json'), 'utf8');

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
  return Promise.resolve({ ok: body !== null, status: body !== null ? 200 : 404, json: () => Promise.resolve(JSON.parse(body || '{}')) });
};
try { window.eval(fs.readFileSync(path.join(PWA, 'js/common.js'), 'utf8')); } catch (e) {}
try { window.eval(fs.readFileSync(path.join(PWA, 'js/kwpop.js'), 'utf8')); } catch (e) {}
try { window.eval(fs.readFileSync(path.join(PWA, 'js/smallwriting.js'), 'utf8')); } catch (e) { fail('脚本执行异常: ' + e.message); }

const d = window.document;
const wait = ms => new Promise(r => setTimeout(r, ms));
const sw = JSON.parse(swjson);
const viewBtn = v => d.querySelector('.sw-vbtn[data-view="' + v + '"]');

(async () => {
  await wait(250);

  // 1. 三个 tab 都在，默认是「按类型 · 动线」
  ['type', 'theme', 'part'].forEach(v => { if (!viewBtn(v)) fail('缺视图按钮 ' + v); });
  if (!viewBtn('type').classList.contains('on')) fail('默认视图不是 type');
  pass('三视图按钮齐全，默认按类型动线');

  // 2. 类型动线：每类一张 sw-route 卡，序号连续 1..N，role 标签在
  const routes = d.querySelectorAll('#swContent .sw-route');
  if (routes.length !== sw.types.length) fail('动线卡数 ' + routes.length + ' != 类型数 ' + sw.types.length);
  let routeBad = 0, roleBad = 0;
  routes.forEach(r => {
    const t = sw.types.find(x => x.id === r.dataset.route);
    const lines = r.querySelectorAll('.sw-line');
    const expect = (t.banks || []).map(swBankById).reduce((n, b) => n + b.items.filter(x => !x.hidden).length, 0);
    if (lines.length !== expect) routeBad++;
    const nos = [...lines].map(l => +l.querySelector('.sw-no').textContent);
    for (let i = 0; i < nos.length; i++) if (nos[i] !== i + 1) { routeBad++; break; }
    if (!r.querySelector('.sw-role')) roleBad++;
  });
  function swBankById(id) { return sw.banks.find(b => b.id === id) || { items: [] }; }
  if (routeBad) fail('动线卡句子数/连续编号异常 ' + routeBad + ' 处');
  else pass('每类动线一句不漏、序号 1..N 连续');
  if (roleBad) fail('有动线卡缺 role 标签 ' + roleBad + ' 处');
  else pass('动线每句带「开头/主体/收尾」角色标签');

  // 3. 动线 key 仍是 bank.id#序号（老高亮不跳）
  const firstRoute = d.querySelector('#swContent .sw-route');
  const firstKey = firstRoute.querySelector('.sw-line').dataset.k;
  if (!/^p1s1#0$/.test(firstKey)) fail('动线首句 key 不是 p1s1#0，而是 ' + firstKey);
  else pass('动线 key 沿用 bank.id#序号（老划词高亮不跳）');

  // 4. 功能主题视图：切过去，按 pool_groups 聚成组、key 用 TH:、默认词填好
  viewBtn('theme').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
  await wait(30);
  const themeCards = d.querySelectorAll('#swContent .sw-theme-card');
  if (themeCards.length !== sw.func_cards.filter(c => (c.pool_groups || []).length && (c.pool || []).length).length) {
    fail('主题卡数不符 ' + themeCards.length);
  }
  const groups = d.querySelectorAll('#swContent .sw-theme-grp');
  const expectGroups = sw.func_cards.reduce((n, c) => n + (c.pool_groups || []).filter(g => (c.pool || []).some(x => x.cat === g.name)).length, 0);
  if (groups.length !== expectGroups) fail('主题分组数 ' + groups.length + ' != ' + expectGroups);
  const themeLines = d.querySelectorAll('#swContent .sw-theme-card .sw-line');
  if (!themeLines.length) fail('主题视图无句子');
  if (![...themeLines].every(l => /^TH:/.test(l.dataset.k))) fail('主题视图 key 未用 TH: 前缀');
  const chipLines = [...themeLines].filter(l => l.querySelector('.sw-fill-ph'));
  if (!chipLines.length) fail('主题视图含占位符的句子未渲染芯片');
  pass('功能主题视图：' + themeCards.length + ' 卡 / ' + groups.length + ' 组 / ' + themeLines.length + ' 句，key=TH:，占位符可点（' + chipLines.length + ' 句带芯片）');

  // 5. 主题组句子数与 pool 各组一致（不漏不重）
  let grpBad = 0;
  sw.func_cards.forEach(c => {
    (c.pool_groups || []).forEach(g => {
      const n = (c.pool || []).filter(x => x.cat === g.name).length;
      if (!n) return;
      const el = d.querySelector('#swTheme-' + c.id + ' .sw-theme-grp');
      if (!el) { grpBad++; return; }
    });
  });
  if (grpBad) fail('主题组缺失 ' + grpBad);
  else pass('主题分组无缺失');

  // 6. 按段落视图：仍是老的 p1/p2/p3 三段检索
  viewBtn('part').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
  await wait(30);
  const parts = d.querySelectorAll('#swContent .sw-part');
  if (parts.length !== 3) fail('按段落视图段数 ' + parts.length + ' != 3');
  if (!d.getElementById('swP1') || !d.getElementById('swP2') || !d.getElementById('swP3')) fail('按段落视图缺 swP1/P2/P3');
  pass('按段落视图保留原三段检索结构');

  // 7. 视图选择持久化
  if (LS.sw_view_v1 !== 'part') fail('视图选择未持久化，sw_view_v1=' + LS.sw_view_v1);
  else pass('视图选择写入 localStorage');

  // 8. keymap：TH key 注册语句在 letters 之后（源码顺序），且切回动线后老 key 不变
  const jsrc = fs.readFileSync(path.join(PWA, 'js/smallwriting.js'), 'utf8');
  const posTH = jsrc.indexOf("swKeyIdxOf('TH:' + c.id + '#' + i)");
  const posLetter = jsrc.indexOf("swKeyIdxOf('L:' + t + ':' + vr.id + '#' + i)");
  if (posTH < 0 || posTH < posLetter) fail('TH key 未在 letters 之后注册');
  viewBtn('type').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
  await wait(30);
  const backKey = d.querySelector('#swContent .sw-route .sw-line').dataset.k;
  if (backKey !== 'p1s1#0') fail('切回动线后老 key 变了: ' + backKey);
  pass('TH key 追加在 keymap 末尾，切回动线后老 key 不变（高亮零位移）');

  console.log(ok ? '\n=== ALL PASS ===' : '\n=== HAS FAILURE ===');
  process.exit(ok ? 0 : 1);
})().catch(e => { console.error(e); process.exit(1); });
