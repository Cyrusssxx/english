/* 真实 DOM 验证小作文「功能句骨架 + 弹药池」：照大作文 wrSectionCard 格式，默认展开。
   守：3 张段落卡 / 骨架与句池都在 / 分组与连续编号 / 建议三步法那两句在 / 24 句必背仍默认收起。 */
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

(async () => {
  await wait(250);
  const data = JSON.parse(swjson);
  const cards = [...d.querySelectorAll('#swFuncCards .sw-func-card')];

  if (cards.length !== (data.func_cards || []).length) fail('卡片数 ' + cards.length + ' != 数据 ' + (data.func_cards || []).length);
  else pass('功能句卡片渲染 ' + cards.length + ' 张');

  const total = cards.reduce((n, c) => n + c.querySelectorAll('.wr-sent').length, 0);
  const expected = (data.func_cards || []).reduce((n, c) => n + (c.pool || []).length, 0);
  if (total !== expected) fail('句池 DOM 数 ' + total + ' != 数据 ' + expected);
  else pass('句池句子渲染 ' + total + ' 条');

  cards.forEach((c, i) => {
    const src = data.func_cards[i];
    const sk = c.querySelector('.wr-tpl .sw-skel-en') || c.querySelector('.wr-tpl .wr-en');
    const wantSk = (src.skeletons && src.skeletons.length ? src.skeletons[0] : src.skeleton) || {};
    if (!sk || !sk.textContent.includes((wantSk.en || '').slice(0, 20))) fail('卡片 ' + src.id + ' 缺必背骨架');
    const groups = c.querySelectorAll('.wr-pool-group');
    if (groups.length !== src.pool_groups.length) fail('卡片 ' + src.id + ' 分组数 ' + groups.length + ' != ' + src.pool_groups.length);
    const nos = [...c.querySelectorAll('.wr-sent-no')].map(x => Number(x.textContent));
    if (nos.some((n, k) => n !== k + 1)) fail('卡片 ' + src.id + ' 编号不连续: ' + nos.join(','));
    const stars = c.querySelectorAll('.wr-freq');
    if (stars.length !== src.pool.length) fail('卡片 ' + src.id + ' 星级数错: ' + stars.length);
  });
  pass('每张卡骨架完整 / 分组数对 / 编号连续 / 星级齐全');

  const p2 = d.getElementById('sw_func_p2');
  const txt = p2 ? p2.textContent : '';
  if (!txt.includes('Before {{action}}, it is worth {{prep}}')) fail('建议三步法「前置准备」句缺失');
  if (!txt.includes('This way, you can {{result}}')) fail('建议三步法「做法→效果」句缺失');
  if (!txt.includes('建议·三步法')) fail('建议·三步法分组标题缺失');
  else pass('用户点名的建议三步法句子与分组就位');

  const egRows = [...d.querySelectorAll('#sw_func_p2 .wr-sent-eg')].map(x => x.textContent.trim());
  const srcP2 = data.func_cards.find(c => c.id === 'sw_func_p2');
  const egCount = (srcP2.pool || []).filter(s => s.eg).length;
  if (egRows.length !== egCount) fail('例句行数 ' + egRows.length + ' != 数据 ' + egCount);
  else pass('默认填词例句渲染 ' + egRows.length + ' 条');
  if (!egRows.some(x => x.includes('Before starting your job search'))) fail('缺「前置准备」笔记原例句');
  if (!egRows.some(x => x.includes('the university canteen offer more dishes'))) fail('缺「重要性→建议」笔记原例句');
  if (!egRows.some(x => x.includes('take an online course or seek professional guidance'))) fail('缺「做法→效果」笔记原例句');
  else pass('笔记三条主力例句（求职/食堂/网课）就位');

  const fb = d.getElementById('swFuncBlock');
  if (!fb || fb.tagName !== 'SECTION') fail('功能句区不是默认展开的 section');
  if (fb && fb.querySelector('details:not([open])')) fail('功能句区内存在默认收起的 details');
  const db = d.getElementById('swDrillBlock');
  if (!db || db.tagName !== 'DETAILS' || db.hasAttribute('open')) fail('24 句必背未保持默认收起');
  else pass('新卡片默认展开 / 24 句必背仍默认收起');

  const toc = d.querySelector('#swTocList a[data-target="sw_func_p2"]');
  if (!toc) fail('悬浮目录缺第二段卡片入口');
  else pass('悬浮目录含三段卡片入口');

  console.log(ok ? '\nFUNC CARDS ALL PASS' : '\nFUNC CARDS FAILED');
  process.exit(ok ? 0 : 1);
})();
