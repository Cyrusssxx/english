/* 真实 DOM 验证小作文「功能句骨架 + 弹药池」：照大作文 wrSectionCard 格式，默认展开。
   守：3 张段落卡 / 骨架与句池都在 / 分组与连续编号 / 建议三步法那两句在 / 第二段 50 句块仍默认收起。 */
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
  const expected = (data.func_cards || []).reduce((n, c) => n + (c.pool || []).filter(x => !x.hidden).length, 0);
  if (total !== expected) fail('句池 DOM 数 ' + total + ' != 数据 ' + expected);
  else pass('句池句子渲染 ' + total + ' 条');

  cards.forEach((c, i) => {
    const src = data.func_cards[i];
    const sk = c.querySelector('.wr-tpl .sw-skel-en') || c.querySelector('.wr-tpl .wr-en');
    const wantSk = (src.skeletons && src.skeletons.length ? src.skeletons[0] : src.skeleton) || {};
    // 占位符已默认填词，断言比对不含 {{token}} 的静态前缀
    const stem = String(wantSk.en || '').split('{{')[0].slice(0, 12);
    if (!sk || !stem || !sk.textContent.includes(stem)) fail('卡片 ' + src.id + ' 缺必背骨架');
    const groups = c.querySelectorAll('.wr-pool-group');
    if (groups.length !== src.pool_groups.length) fail('卡片 ' + src.id + ' 分组数 ' + groups.length + ' != ' + src.pool_groups.length);
    const nos = [...c.querySelectorAll('.wr-sent-no')].map(x => Number(x.textContent));
    if (nos.some((n, k) => n !== k + 1)) fail('卡片 ' + src.id + ' 编号不连续: ' + nos.join(','));
    const stars = c.querySelectorAll('.wr-freq');
    const vis = src.pool.filter(x => !x.hidden).length;
    if (stars.length !== vis) fail('卡片 ' + src.id + ' 星级数错: ' + stars.length + ' != 可见 ' + vis);
    // 查重/精简收口：hidden 句绝不渲染进 DOM（按整句精确比对，避免同前缀可见句误伤）
    const shown = [...c.querySelectorAll('.wr-sent-en .wr-sent-txt')].map(x => x.textContent.trim());
    const rendered = s => String(s.en).replace(/\{\{(\w+)\}\}/g, (m, k) => {
        const all = Object.assign({}, data.func_defaults || {}, s.def || {});
        return (all[k] && all[k].en) || m;
    }).trim();
    const hiddenHits = src.pool.filter(x => x.hidden).filter(x => shown.includes(rendered(x)));
    if (hiddenHits.length) fail('卡片 ' + src.id + ' hidden 句仍渲染: ' + hiddenHits.map(x => x.en.slice(0, 40)).join(' | '));
  });
  pass('每张卡骨架完整 / 分组数对 / 编号连续 / 星级齐全 / hidden 句不渲染');

  const p2 = d.getElementById('sw_func_p2');
  const txt = p2 ? p2.textContent : '';
  if (!txt.includes('Before improving your English')) fail('三步法「前置准备」默认填词缺失');
  if (!txt.includes('This way, you can learn useful translation techniques')) fail('三步法「做法→效果」默认填词缺失');
  if (!txt.includes('建议·三步法')) fail('建议·三步法分组标题缺失');
  else pass('用户点名的建议三步法句与分组就位（已填默认词）');

  // 用户要求：不要例句行。句子本身就是填好词的完整句（数据 def 来自笔记例句）。
  const egRows = [...d.querySelectorAll('#sw_func_p2 .wr-sent-eg')];
  if (egRows.length) fail('例句行未删除，仍有 ' + egRows.length + ' 行');
  else pass('例句行已删除，模板句直接显示填好的词');
  const defs = (data.func_cards.find(c => c.id === 'sw_func_p2').pool || []).filter(s => s.def).length;
  if (defs < 6) fail('逐句默认词不足: ' + defs);
  else if (!txt.includes('the university canteen offer more dishes')) fail('缺「重要性→建议」笔记原句');
  else if (!txt.includes('take an online course or seek professional guidance')) fail('缺「做法→效果」笔记原句');
  else pass('笔记三条主力句（提高英语/食堂/网课）作为默认词填进模板');

  const fb = d.getElementById('swFuncBlock');
  if (!fb || fb.tagName !== 'SECTION') fail('功能句区不是默认展开的 section');
  if (fb && fb.querySelector('details:not([open])')) fail('功能句区内存在默认收起的 details');
  const db = d.getElementById('swDrillBlock');
  if (!db || db.tagName !== 'DETAILS' || db.hasAttribute('open')) fail('第二段 50 句块未保持默认收起');
  else pass('新卡片默认展开 / 第二段 50 句块仍默认收起');

  const toc = d.querySelector('#swTocList a[data-target="sw_func_p2"]');
  if (!toc) fail('悬浮目录缺第二段卡片入口');
  else pass('悬浮目录含三段卡片入口');

  console.log(ok ? '\nFUNC CARDS ALL PASS' : '\nFUNC CARDS FAILED');
  process.exit(ok ? 0 : 1);
})();
