/* 押题页小作文「模板功能句」高亮回归（2026-11-21 改版：角标 → 整句高亮）
   运行：node tools/_dom_test_yati_tpl.js
   验：① 模板句是 .yt-jsent.yt-tpl（整句淡底 + 底部虚线），**不再**插「模板」角标；
       ② 大作文 18 篇零高亮（避免通用句式误标）；
       ③ 高亮不吞字：句子 textContent 严格等于原文；
       ④ 小作文图例出现「模板」项，大作文图例不出现；
       ⑤ 句式覆盖：寒暄/来意/收尾/纪要四类都能命中。 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');
const PWA = path.join(__dirname, '..', 'pwa');
const html = fs.readFileSync(path.join(PWA, 'yati.html'), 'utf8');
const raw = fs.readFileSync(path.join(PWA, 'data/yati.json'), 'utf8');
const data = JSON.parse(raw);
const css = fs.readFileSync(path.join(PWA, 'css/style.css'), 'utf8');
const js = fs.readFileSync(path.join(PWA, 'js/yati.js'), 'utf8');

let ok = true;
const fail = m => { ok = false; console.log('FAIL ' + m); };
const pass = m => console.log('OK   ' + m);

/* 1. JS / CSS 就位：高亮取代角标 */
if (!/ytIsTplSent/.test(js) || !/yt-tpl/.test(js)) fail('缺模板句判定/高亮逻辑');
else pass('模板句判定与高亮逻辑就位');
if (/yt-tpl-tag/.test(js)) fail('yati.js 仍在渲染「模板」角标');
else pass('不再逐句插「模板」角标');
if (!/\.yt-jsent\.yt-tpl\s*\{[^}]*background:/.test(css)) fail('缺模板句高亮样式');
else pass('模板句高亮样式就位（整句淡底，与骨架同套视觉）');
if (!/html\.dark \.yt-jsent\.yt-tpl/.test(css)) fail('缺模板句高亮深色样式');
else pass('模板句高亮深色主题适配');
if (/\.yt-tpl-tag\s*\{/.test(css)) fail('CSS 里还留着废弃的 .yt-tpl-tag');
else pass('废弃的角标样式已清掉');

/* 2. DOM 实跑：逐篇开弹层，数高亮 */
const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'http://localhost/yati.html', pretendToBeVisual: true });
const { window } = dom;
window.fetch = () => Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(JSON.parse(raw)) });
window.eval(`
  var KW_BY_KEY = new Map();
  function kwLoad(){ return Promise.resolve(); }
  function kwBind(){}
  function kwOpen(){}
  function kwSplit(){ return null; }
  function dictLookup(w){ return { p: '/test/', t: '桩:' + w }; }
  function loadDict(){ return Promise.resolve(); }
`);
window.document.querySelector('.navbar').dataset.collapsed = '0';
try { window.eval(fs.readFileSync(path.join(PWA, 'js/common.js'), 'utf8')); } catch (e) {}
try { window.eval(fs.readFileSync(path.join(PWA, 'js/yati.js'), 'utf8')); } catch (e) { fail('脚本异常 ' + e.message); }
const d = window.document;
const wait = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  await wait(150);
  let smallHi = 0, bigHi = 0, textBad = [];
  const smallNos = [];
  const SMALL_NOS = new Set([19, 20, 21, 22, 23, 24, 25, 26, 32, 39, 40, 41, 42]);
  for (const g of data.groups) {
    for (const it of g.items) {
      const isSmall = SMALL_NOS.has(it.no);
      window.ytOpen(it.no);
      const essay = d.getElementById('ytMEssay');
      const his = essay.querySelectorAll('.yt-jsent.yt-tpl');
      const tags = essay.querySelectorAll('.yt-tpl-tag');
      const sents = [...essay.querySelectorAll('.yt-jsent')];
      if (isSmall) {
        smallHi += his.length;
        if (his.length) smallNos.push(it.no);
      } else {
        bigHi += his.length;
      }
      if (tags.length) fail(`NO${it.no} 仍渲染了 ${tags.length} 个模板角标`);
      // meta 块（日期/记录人）走 metaLines，不产生 .yt-jsent；其余 h/p/sign 逐句
      const orig = [];
      (it.blocks || []).filter(b => b.k !== 'meta').forEach(b => (b.sents || []).forEach(s => orig.push(s.en)));
      sents.forEach((el, i) => {
        if (orig[i] != null && el.textContent !== orig[i]) textBad.push([it.no, i, el.textContent.slice(0, 30)]);
      });
    }
  }
  if (bigHi) fail('大作文出现模板高亮（误标）: ' + bigHi);
  else pass('大作文 23 篇零模板高亮');
  if (!smallHi) fail('小作文没有模板高亮');
  else pass(`小作文模板句高亮 ${smallHi} 句，分布篇号 ${smallNos.join(',')}`);
  if (smallNos.length !== 13) fail(`只有 ${smallNos.length} 篇有小作文模板高亮，应为 13 篇`);
  else pass(`小作文 ${smallNos.length} 篇都有模板句高亮`);
  if (textBad.length) fail('高亮吞了句子文字: ' + JSON.stringify(textBad.slice(0, 3)));
  else pass('所有句子 textContent 严格等于原文');

  /* 3. 图例：小作文有「模板」项，大作文没有 */
  window.ytOpen(19);
  const lg19 = d.getElementById('ytMEssay').querySelector('.yt-legend');
  if (!lg19) fail('小作文缺图例');
  else if (!lg19.querySelector('.yt-lg-tpl')) fail('小作文图例缺「模板」项');
  else pass('小作文图例含「模板」项：' + lg19.querySelector('.yt-lg-tpl').parentNode.textContent.trim());
  window.ytOpen(6);
  const lg6 = d.getElementById('ytMEssay').querySelector('.yt-legend');
  if (lg6 && lg6.querySelector('.yt-lg-tpl')) fail('大作文图例错显「模板」项');
  else pass('大作文图例不含「模板」项');

  /* 4. 关键句式覆盖：每类至少一句被高亮 */
  const need = ['I hope this message finds you well.', 'I would like to', 'I am looking forward to hearing from you soon.', 'the meeting concluded with'];
  const allSmallEn = data.groups.flatMap(g => g.items).filter(it => SMALL_NOS.has(it.no))
      .flatMap(it => (it.blocks || []).flatMap(b => (b.sents || []).map(s => s.en)));
  const hitEn = allSmallEn.filter(en => window.ytIsTplSent(en, 20));
  need.forEach(pat => {
    if (!hitEn.some(en => en.indexOf(pat) >= 0)) fail('模板句式未覆盖: ' + pat);
  });
  pass('寒暄/来意/收尾/纪要四类句式均覆盖');

  /* 5. 图表类骨架：模板「原样背」的固定片段必须整段标蓝，填槽内容不能误标。
        2026-11-21 补：原先正则只标到 illustrates，how…distributed / the changes in /
        The cartoon above depicts / the figure for 等整段漏掉（用户从截图发现）。 */
  const skelNeed = {
    6: ['clearly illustrates how', 'To be specific', 'takes the lead, accounting for', 'followed by', 'chosen by', 'come last, making up', 'It is apparent from the statistics that', 'On balance,'],
    7: ['clearly illustrates the changes in', 'To be specific', 'despite a dip', 'the figure for', 'fluctuated, peaking at', 'It is apparent from the statistics that', 'On balance,'],
    8: ['clearly illustrates the changes in', 'To be specific', 'Meanwhile,', 'the figure for', 'On balance,'],
    9: ['presents job-choice factors', 'To be specific', 'takes the lead, accounting for', 'followed by', 'chosen by', 'comes last, making up', 'It is apparent from the statistics that', 'On balance,'],
    10: ['the changes in', 'To be specific', 'On balance,'],
    11: ['The cartoon above depicts', 'while the chart above clearly illustrates the changes in', 'To be specific', 'the two images highlight', 'On balance,'],
    12: ['The cartoon above depicts', 'while the chart above clearly illustrates the changes in', 'To be specific', 'materials highlight', 'On balance,'],
    13: ['The cartoon above depicts', 'while the chart below clearly illustrates the changes in', 'Meanwhile,', 'the materials highlight', 'On balance,'],
    14: ['To be specific', 'the figure for', 'On balance,'],
    15: ['The two pie charts above clearly illustrate how', 'To be specific', 'On balance,'],
    // 2026-12-12 细节句定稿：前两项 … and … respectively / 第三项 makes up / 末项 comes last at
    36: ['clearly illustrates how', 'To be specific', 'takes the lead, accounting for', 'followed by', 'chosen by', 'comes last, making up', 'It is apparent from the statistics that', 'On balance,'],
    28: ['illustrate how', 'what lay behind the shift', 'To be specific', 'On balance,'],
    38: ['illustrate how', 'what lay behind the shift', 'To be specific', 'In my view,'],
    43: ['clearly illustrates the changes in', 'To be specific', 'It is apparent from the statistics that'],
    44: ['clearly illustrates how', 'To be specific', 'takes the lead, accounting for', 'followed by', 'chosen by', 'comes last, making up', 'It is apparent from the statistics that', 'In my view,'],
  };
  let skelBad = [];
  Object.entries(skelNeed).forEach(([no, phrases]) => {
    window.ytOpen(Number(no));
    const skel = [...d.querySelectorAll('#ytMEssay .yt-skel')].map(x => x.textContent).join('|').replace(/\s+/g, ' ');
    phrases.forEach(p => { if (!skel.includes(p)) skelBad.push(`NO${no}:${p}`); });
  });
  if (skelBad.length) fail('图表类模板骨架漏标: ' + skelBad.join(' '));
  else pass(`图表类 ${Object.keys(skelNeed).length} 篇模板骨架固定片段全标（${Object.values(skelNeed).reduce((a, b) => a + b.length, 0)} 处）`);
  window.ytOpen(6);
  const skel6 = [...d.querySelectorAll('#ytMEssay .yt-skel')].map(x => x.textContent).join(' ');
  if (/purposes of continuing education/.test(skel6)) fail('填槽内容被误标为骨架');
  else pass('填槽内容未被误标（purposes of continuing education 不在骨架内）');

  // NO7 的「回落」骨架规则不得误标别篇（这些片段只出现在 NO7）
  // 2026-12-16：overtook/regained 结论句已改背后信息，规则移除，此处同步
  const ripple = ['despite a dip', 'fluctuated'];
  let spill = [];
  for (const no of [6, 8, 9, 10, 11, 12, 13, 14, 15]) {
    window.ytOpen(no);
    const t = [...d.querySelectorAll('#ytMEssay .yt-skel')].map(x => x.textContent).join(' ').toLowerCase();
    ripple.forEach(p => { if (t.includes(p)) spill.push(`NO${no}:${p}`); });
  }
  if (spill.length) fail('回落/反超骨架规则误标别篇: ' + spill.join(' '));
  else pass('回落 2 条骨架规则只命中 NO7，别篇零误标');
  // NO7 第一段数据本体不得被标蓝
  window.ytOpen(7);
  const skel7 = [...d.querySelectorAll('#ytMEssay .yt-skel')].map(x => x.textContent).join(' ');
  if (/0\.79 million|1\.12 million|fuel vehicles|January/.test(skel7)) fail('NO7 数据/填槽被误标为骨架');
  else pass('NO7 数据本体未被误标');

  console.log(ok ? '\n全部通过' : '\n有失败');
  process.exit(ok ? 0 : 1);
})();
