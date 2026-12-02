/* 2026-12-02：小作文三套场景骨架 + 押题范文衔接词同步 专项回归。 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');

const PWA = path.join(__dirname, '..', 'pwa');
const html = fs.readFileSync(path.join(PWA, 'smallwriting.html'), 'utf8');
const swjson = fs.readFileSync(path.join(PWA, 'data/small_writing.json'), 'utf8');
const yatijson = fs.readFileSync(path.join(PWA, 'data/yati.json'), 'utf8');
const applyjson = fs.readFileSync(path.join(PWA, 'data/small_apply.json'), 'utf8');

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
  const sw = JSON.parse(swjson);

  // 1. 三段骨架都有三套场景，名字固定
  ['sw_func_p1', 'sw_func_p2', 'sw_func_p3'].forEach(id => {
    const c = sw.func_cards.find(x => x.id === id);
    const names = (c.skeletons || []).map(s => s.name);
    if (names.slice(0, 3).join('/') !== '建议信/通知邀请/倡议书') {
      fail(id + ' 前三套场景骨架不符: ' + names.join('/'));
    }
  });
  pass('三段骨架前三套均为 建议信 / 通知邀请 / 倡议书');

  // 2. 三套场景骨架的关键写法在位（第一点 worth noting / 递进 / 收尾 By doing so / Otherwise）
  const p2 = sw.func_cards.find(x => x.id === 'sw_func_p2');
  const advice = p2.skeletons.find(s => s.name === '建议信');
  const notice = p2.skeletons.find(s => s.name === '通知邀请');
  const init = p2.skeletons.find(s => s.name === '倡议书');
  if (!/One point worth noting is that/.test(advice.en) || !/Equally importantly/.test(advice.en) || !/By doing so/.test(advice.en)) fail('建议信骨架写法不符');
  if (!/Beyond that/.test(notice.en) || !/Otherwise/.test(notice.en)) fail('通知邀请骨架缺 Beyond that / Otherwise');
  if (!/Equally importantly/.test(init.en) || !/One point worth noting is that/.test(init.en)) fail('倡议书骨架写法不符');
  else pass('三套场景骨架关键写法（worth noting / Equally importantly / Beyond that / Otherwise）在位');

  // 2c. 三套场景骨架第二点衔接词口径统一（2026-12-02）：Equally importantly / Beyond that，禁 More importantly / More significantly
  [advice, notice, init].forEach(s => {
    if (/More importantly|More significantly/.test(s.en)) fail('第二点衔接词未统一口径: ' + s.name);
  });
  if (!/Equally importantly/.test(advice.en) || !/Equally importantly/.test(init.en)) fail('建议信/倡议书第二点缺 Equally importantly');
  pass('建议信/倡议书第二点统一 Equally importantly，通知邀请保留 Beyond that');

  // 2b. p2 三套骨架首句不得重复 p1 的来意/背景句（2026-12-02 修）
  const p1 = sw.func_cards.find(x => x.id === 'sw_func_p1');
  p1.skeletons.slice(0, 3).forEach((s, i) => {
    const first = s.en.split('\n').pop().replace(/\.$/, '');
    if ((p2.skeletons[i].en || '').indexOf(first) !== -1) fail('p2 首句重复 p1: ' + s.name);
  });
  pass('p2 三套骨架首句不与 p1 来意/背景句重复');

  // 3. 三套场景骨架逐句默认词填出完整句（无空槽）
  function fill(s, defs) {
    const f = Object.assign({}, sw.func_defaults, defs || {});
    return s.replace(/\{\{(\w+)\}\}/g, (m, k) => (f[k] && f[k].en) || m);
  }
  [advice, notice, init].forEach(s => {
    if (/\\{\{/.test(fill(s.en, s.def))) fail('场景骨架残留空槽: ' + s.name);
  });
  pass('三套场景骨架默认填词后无空槽');

  // 3b. 因果链骨架补逐句 def：so that / can 后必须是完整谓语（2026-12-02 修）
  const causal = p2.skeletons.find(s => s.name === '因果链');
  const cf = fill(causal.en, causal.def);
  if (/so that make\b|can useful\b/.test(cf)) fail('因果链默认词仍缺主语/动词: ' + cf);
  if (/\{\{/.test(cf)) fail('因果链残留空槽: ' + cf);
  pass('因果链骨架默认填词后 so that / can 后语法完整');

  // 3c. 全功能句卡弹药句：默认词填出后不得有语病/空槽（2026-12-02 逐句审查）
  const allFill = [];
  sw.func_cards.forEach(c => {
    (c.pool || []).forEach((it, i) => {
      const en = fill(it.en, it.def), cn = fill(it.cn, it.def);
      allFill.push({ id: c.id + '#pool' + i, en, cn });
    });
    (c.skeletons || []).forEach((s, i) => allFill.push({ id: c.id + '#skel' + i, en: fill(s.en, s.def), cn: fill(s.cn, s.def) }));
  });
  const badPattern = [
    [/how to (the|a|an) /, 'how to + 名词'],
    [/of (take|make|do|get|learn|read|write|improve|join|use) /, 'of + 动词原形'],
    [/gain (build|make|take|get|learn|improve|enjoy) /, 'gain + 动词短语'],
    [/^[a-z]/, '英文句首小写'],
    [/'s daily life/, '复数 + s 所有格'],
    [/\{\{/, '残留空槽'],
  ];
  const hits = [];
  allFill.forEach(x => badPattern.forEach(([re, why]) => { if (re.test(x.en)) hits.push(x.id + ' [' + why + '] ' + x.en.slice(0, 60)); }));
  if (hits.length) fail('默认填词语病:\n    ' + hits.join('\n    '));
  pass('全部骨架+弹药句 ' + allFill.length + ' 条默认填词无语法硬伤');

  // 4. 前端渲染：三段都有 tab，第二段落款/换行生效
  ['sw_func_p1', 'sw_func_p2', 'sw_func_p3'].forEach(id => {
    const c = d.getElementById(id);
    const n = c ? c.querySelectorAll('.sw-skel-tab').length : 0;
    const src = sw.func_cards.find(x => x.id === id);
    if (n !== (src.skeletons || []).length) fail(id + ' tab 数 ' + n + ' != ' + (src.skeletons || []).length);
  });
  pass('前端三段骨架 tab 全部渲染');

  // 5. 押题小作文范文衔接词同步：无旧三连，新的 worth noting / Equally importantly 在位
  const yati = JSON.parse(yatijson);
  const g = yati.groups.find(x => x.name === '小作文');
  let old = [], upgraded = 0;
  (g.items || []).forEach(it => {
    const en = (it.blocks || []).map(b => b.v || '').join(' ');
    if (/To start with|More importantly|Last but not least/.test(en)) old.push(it.no);
    if (/One point worth noting is that/.test(en)) upgraded++;
  });
  if (old.length) fail('押题小作文残留旧衔接词: NO' + old.join(',NO'));
  if (upgraded < 10) fail('押题小作文升级篇数偏少: ' + upgraded);
  else pass('押题 13 篇小作文衔接词已同步（' + upgraded + ' 篇含第一点新写法）');

  // 6. 中文中性直译：值得注意的一点是 / 同样重要的是 / 最后， （无旧词）
  let cnOld = 0, cnNew = 0;
  (g.items || []).forEach(it => {
    (it.blocks || []).forEach(b => (b.sents || []).forEach(s => {
      if (/首先，|更重要的是，|最后但同样重要的是，/.test(s.cn)) cnOld++;
      if (/值得注意的一点是，|同样重要的是，|除此之外，/.test(s.cn)) cnNew++;
    }));
  });
  if (cnOld) fail('押题中文残留旧衔接词 ' + cnOld + ' 句');
  if (cnNew < 20) fail('押题中文新衔接词偏少: ' + cnNew);
  else pass('押题中文中性直译同步（' + cnNew + ' 句）');

  // 7. 小作文句子库 + 17 篇真题套用示范：收尾口径与骨架/押题范文一致（Finally / 最后，）
  const swData = JSON.parse(swjson), apData = JSON.parse(applyjson);
  const swAll = JSON.stringify(swData), apAll = JSON.stringify(apData);
  if (/Last but not least|最后但同样重要的是/.test(swAll)) fail('小作文句子库残留 Last but not least');
  if (/Last but not least|最后但同样重要的是/.test(apAll)) fail('小作文真题套用示范残留 Last but not least');
  if (!/Finally, /.test(swAll) || !/Finally, /.test(apAll)) fail('小作文收尾新口径 Finally 未就位');
  else pass('句子库 + 示范文收尾统一为 Finally，无 Last but not least 残留');

  // 8. 来意句 a few → several（2026-12-02 用户口径）：禁「a few + 建议/想法/看法」弱语气
  const goldenAll = fs.readFileSync(path.join(PWA, 'data/golden_sentences.json'), 'utf8');
  [['句子库', swAll], ['示范文', apAll], ['精选好句', goldenAll]].forEach(([name, txt]) => {
    if (/a few (practical )?(suggestions|reflective thoughts|ideas)/.test(txt)) fail(name + ' 来意句仍有 a few suggestions/thoughts');
  });
  if (!/several reflective thoughts/.test(swAll)) fail('p1s2#1 来意句 several 未就位');
  else pass('来意句 a few → several 全链路一致（句子库/示范文/精选好句）');

  console.log(ok ? '\nSCENE TEMPLATES ALL PASS' : '\nSCENE TEMPLATES FAILED');
  process.exit(ok ? 0 : 1);
})();
