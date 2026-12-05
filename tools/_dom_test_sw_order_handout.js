/* 2026-12-05：整信背诵类型顺序 + 讲义句型悬浮替换专项回归。
   顺序按 2027 讲义押题优先级：介绍 → 建议 → 通知 → 邀请 → 询问 → 回复 → 低频四类。
   讲义三处（联系方式 / 学生会身份 / P2 三点）默认正文不动，只挂悬浮候选。 */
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

  // 1. 类型顺序：types 数组 + 渲染出的 tabs 一致
  const want = ['intro','advice','notice','invite','inquire','opinion','thanks','congrats','apology','complaint'];
  const sw = JSON.parse(swjson);
  const got = (sw.types || []).map(t => t.id);
  if (JSON.stringify(got) !== JSON.stringify(want)) fail('types 顺序不符: ' + got.join(','));
  const tabs = [...d.querySelectorAll('#swTypeTabs button[data-t]')].map(b => b.dataset.t);
  if (JSON.stringify(tabs) !== JSON.stringify(want)) fail('tabs 顺序不符: ' + tabs.join(','));
  pass('顺序 = ' + tabs.slice(0, 6).join('→') + ' →…（10 类一致）');

  // 2. 默认打开是介绍信（无 localStorage 时），且介绍信有推荐信场景变体
  if (!d.querySelector('#swTypeTabs button[data-t="intro"]').classList.contains('on')) fail('默认不在介绍信');
  const vars = [...d.querySelectorAll('#swVarTabs button')].map(b => b.textContent);
  if (!vars.some(x => x.indexOf('推荐') >= 0)) fail('介绍信缺推荐信场景变体');
  pass('默认介绍信，推荐信变体在 ' + vars.join('/'));

  // 3. 讲义三处锚点都挂上 .wr-swap，且候选带讲义原句
  //    默认「按类型」视图含来意句；再切 part/theme 覆盖全部锚点
  window.eval('swView="part"; swRender();');
  await wait(30);
  window.eval('swView="theme"; swRender();');
  await wait(30);
  window.eval('swView="type"; swRender();');
  await wait(30);
  const allLinks = [...d.querySelectorAll('#swContent .sw-linker.wr-swap, #swLetter .sw-linker.wr-swap')];
  const swapData = allLinks.map(el => { try { return JSON.parse(el.getAttribute('data-swap')); } catch (e) { return null; } }).filter(Boolean);
  const tags = new Set(swapData.map(x => x.tag));
  ['联系方式 · 讲义写法','身份 / 来意 · 讲义写法','第二段 · 讲义三点要求'].forEach(t => {
    if (!tags.has(t)) fail('缺讲义替换类: ' + t);
  });
  pass('讲义三类替换全挂上，气泡总计 ' + allLinks.length + ' 处');

  // 4. 候选内容锁死：联系方式含 no later than / 电话 / 邮箱；身份含 Students' Union；三点含 3 个衔接词
  const contact = swapData.find(x => x.tag === '联系方式 · 讲义写法');
  if (!contact || !contact.alts.some(a => a.en.indexOf('no later than') >= 0)) fail('联系方式缺 no later than 写法');
  if (!contact || !contact.alts.some(a => a.en.indexOf('call 12345') >= 0)) fail('联系方式缺电话写法');
  if (!contact || !contact.alts.some(a => a.en.indexOf('123@qq.com') >= 0)) fail('联系方式缺邮箱写法');
  const ident = swapData.find(x => x.tag === '身份 / 来意 · 讲义写法');
  if (!ident || !ident.alts.some(a => a.en.indexOf("Students' Union") >= 0)) fail("身份候选缺 Students' Union");
  const three = swapData.find(x => x.tag === '第二段 · 讲义三点要求');
  if (!three || !three.alts.some(a => (a.en.match(/worth noting|In the first place/g) || []).length >= 1)) fail('三点候选缺衔接词框架');
  pass('候选内容齐全：截止时间/电话/邮箱 + 学生会身份 + 三点框架');

  // 5. 默认正文没被改：整信里仍是 I hope this message finds you well / Feel free to contact me
  window.eval('swRender();');
  await wait(30);
  const body = d.getElementById('swLetter').textContent;
  if (body.indexOf('I hope this message finds you well') < 0) fail('默认问候句被替换');
  const bankContact = JSON.parse(swjson).banks.filter(b => b.id === 'p3')[0].items.filter(x => x.en.indexOf('Feel free to contact me') >= 0);
  if (!bankContact.length) fail('默认收尾联系方式句被改');
  pass('默认正文未改：问候句 + Feel free to contact me 仍在');

  // 6. 已删口径不回潮
  const allCandidates = swapData.flatMap(x => x.alts.map(a => a.en)).join(' | ');
  if (allCandidates.indexOf('Last but not least') >= 0) fail('已删的 Last but not least 回潮');
  pass('已删口径未回潮');

  console.log(ok ? '\nALL PASS' : '\nSOME FAILED');
  process.exit(ok ? 0 : 1);
})();
