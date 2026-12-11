/* 2026-12-11：小作文范文「讲义三段式」专项回归。
   背景：用户对照《2.26 小作文模板》+《4.26 代表性真题带练》，指出部分范文
   「没有开头 没有过渡 太低级了」并要求全部重写。范式：
     第一段 2 句 = 背景/情绪 + 来意
     第二段首句 = The details can be listed as follows.
     第三段末句 = ...hearing from you soon.（期待回信）
   范围：NO41/49/45/47/46/50（书信）+ NO48（通知）。NO26 纪要保持原格式。 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');

const PWA = path.join(__dirname, '..', 'pwa');
const yjson = fs.readFileSync(path.join(PWA, 'data/yati.json'), 'utf8');
let ok = true;
const fail = m => { ok = false; console.log('FAIL ' + m); };
const pass = m => console.log('OK   ' + m);

const TARGET = [41, 45, 46, 47, 48, 49, 50];
const dom = new JSDOM('<!doctype html><html><body></body></html>', { runScripts: 'outside-only' });
const { window } = dom;
window.fetch = url => Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(JSON.parse(yjson)) });

(async () => {
  const d = JSON.parse(yjson);
  const t1 = d.groups.find(g => g.id === 't1');

  // 1. 数据层：7 篇三段形态
  const bad = [];
  TARGET.forEach(no => {
    const it = t1.items.find(x => x.no === no);
    if (!it) { bad.push('NO' + no + ' 缺'); return; }
    const paras = it.blocks.filter(b => b.sents && b.sents.length && !/^(Dear |Yours|Best|Li Ming|Notice$|Minutes|Date:|Time:|Location:|Objective:|Attendees:|Recorded by:|International Student Office|Cultural|December|\d{4})/.test(b.sents[0].en));
    if (paras.length !== 3) { bad.push('NO' + no + ' 正文段数=' + paras.length); return; }
    if (paras[0].sents.length !== 2) bad.push('NO' + no + ' 首段=' + paras[0].sents.length + '句');
    if (!paras[1].sents[0].en.startsWith('The details can be listed as follows.')) bad.push('NO' + no + ' 缺过渡句');
    if (paras[2].sents.length !== 2) bad.push('NO' + no + ' 尾段=' + paras[2].sents.length + '句');
    // 通知用讲义通知口径（请于某日前反馈），书信用期待回信口径
    const tailOk = no === 48
      ? /appreciate it if you could send your corrections/i.test(paras[2].sents[1].en)
      : /hearing from you soon/i.test(paras[2].sents[1].en);
    if (!tailOk) bad.push('NO' + no + ' 尾句不符合' + (no === 48 ? '通知' : '书信') + '口径');
    if (!(it.words >= 85 && it.words <= 140)) bad.push('NO' + no + ' 词数=' + it.words);
  });
  if (bad.length) fail('三段范式: ' + bad.join(' | '));
  else pass('7 篇均为 首段2句 / 第二段过渡句 / 尾段2句+期待回信，词数 85-140');

  // 2. NO41 will 堆砌清零（原 5 个 will）
  const it41 = t1.items.find(x => x.no === 41);
  const txt41 = it41.blocks.map(b => b.v || '').join(' ');
  const willn = (txt41.match(/\bwill\b/gi) || []).length;
  if (willn > 0) fail('NO41 仍有 will×' + willn);
  else pass('NO41 will 堆砌清零');

  // 3. swap 全部仍命中（build 断言的 DOM 侧复核）
  const allEn = new Set();
  [41, 45, 46, 47, 48, 49, 50].forEach(no => {
    const it = t1.items.find(x => x.no === no);
    (it.blocks || []).forEach(b => (b.sents || []).forEach(s => allEn.add(s.en)));
  });
  const swBad = [];
  [41, 45, 46, 47, 48, 49, 50].forEach(no => {
    const it = t1.items.find(x => x.no === no);
    (it.blocks || []).forEach(b => (b.sents || []).forEach(s => {
      if (s.swap) {
        const m = s.swap.match || s.swap.matchPrefix;
        if (m && ![...allEn].some(en => en.indexOf(m) === 0)) swBad.push('NO' + no + ' ' + m.slice(0, 30));
      }
    }));
  });
  if (swBad.length) fail('swap 未命中: ' + swBad.join(' | '));
  else pass('7 篇 swap 前缀全部命中正文');

  // 4. 中文逐句存在、无占位符
  const cnBad = [];
  TARGET.forEach(no => {
    const it = t1.items.find(x => x.no === no);
    (it.blocks || []).forEach(b => (b.sents || []).forEach(s => {
      if (!s.cn || !/[\u4e00-\u9fa5]/.test(s.cn)) cnBad.push('NO' + no + ' ' + s.en.slice(0, 26));
      if (/\{\{|\}\}/.test(s.en + s.cn)) cnBad.push('NO' + no + ' 占位符');
    }));
  });
  if (cnBad.length) fail('译文: ' + cnBad.join(' | '));
  else pass('7 篇逐句中文齐全、无占位符');

  console.log(ok ? '\nALL PASS' : '\nHAS FAIL');
  process.exit(ok ? 0 : 1);
})();
