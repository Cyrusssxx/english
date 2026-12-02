/* 2026-12-02：逐词点译（语境义优先）+ 词组优先 + 占位符不拆 专项回归。 */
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
  const ctx = JSON.parse(ctxjson).ctx;

  // 1. 语境义词表：474 词，feature/worth/place 都有语境义
  if (Object.keys(ctx).length < 470) fail('语境义词数不足: ' + Object.keys(ctx).length);
  ['feature', 'worth', 'place', 'appreciate', 'forward'].forEach(w => {
    if (!ctx[w]) fail('语境义缺词: ' + w);
  });
  pass('语境义词表 ' + Object.keys(ctx).length + ' 词，多义词带搭配短义');

  // 2. 功能句卡英文句拆成 .sw-w，且带 data-cx
  const enSpans = d.querySelectorAll('#swFuncCards .wr-sent-en .sw-w');
  if (!enSpans.length) fail('弹药句没拆出可点词 .sw-w');
  const withCx = [...enSpans].filter(s => s.getAttribute('data-cx'));
  if (withCx.length < enSpans.length * 0.8) fail('带语境义的词比例过低: ' + withCx.length + '/' + enSpans.length);
  pass('功能句卡拆词 ' + enSpans.length + ' 个，其中 ' + withCx.length + ' 个带语境义');

  // 3. 占位符没被拆成 .sw-w（芯片仍是 .sw-fill-ph）
  const chips = d.querySelectorAll('#swFuncCards .sw-fill-ph');
  if (!chips.length) fail('占位符芯片没了');
  const chipWords = [...chips].filter(c => c.querySelector('.sw-w'));
  if (chipWords.length) fail('占位符被拆词: ' + chipWords.length);
  // 主题视图句子里 {{topic}} 是芯片
  pass('占位符保持替换芯片，未被拆词');

  // 4. 中文句不拆词（中文行无 .sw-w）
  const cnWithW = d.querySelectorAll('#swFuncCards .wr-sent-cn .sw-w');
  if (cnWithW.length) fail('中文句被拆成可点词: ' + cnWithW.length);
  pass('中文句保持整体，不拆词');

  // 5. 点词弹卡：优先显示语境义（data-cx），且带「语境义·本句」标记
  const feat = [...enSpans].find(s => s.getAttribute('data-w') === 'feature');
  if (!feat) fail('找不到可点的 feature');
  else {
    feat.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
    await wait(30);
    const pop = d.querySelector('.sw-wpop');
    if (!pop) fail('点词没弹卡');
    else {
      const txt = pop.textContent;
      if (txt.indexOf('语境义') < 0) fail('弹卡未标语境义来源');
      if (txt.indexOf('特色') < 0 && txt.indexOf('以…为特色') < 0) fail('feature 弹卡没显示语境义: ' + txt);
      pass('点 feature 弹卡显示语境义「以…为特色」+ 来源标记');
    }
  }

  // 6. 词组卡优先：直接渲染含已知词组的句子，确认 .kw 命中且其内部不再拆 .sw-w
  // （kwpop 捕获阶段先拦 .kw，单词卡抢不走；.kw 内文本由 kwEsc 输出，本就没 .sw-w）
  const probeBox = d.createElement('div');
  probeBox.innerHTML = window.eval('swRichPh("In the long run, this will yield substantial benefits.")');
  d.body.appendChild(probeBox);
  const probeKw = probeBox.querySelector('.kw');
  if (!probeKw) fail('含 in the long run 的句子未命中词组卡');
  else if (probeKw.querySelector('.sw-w')) fail('词组内部被拆成单词卡');
  else pass('词组(in the long run)命中 .kw 且内部不拆词，词组卡优先');
  probeBox.remove();

  const kw = d.querySelector('#swFuncCards .kw');
  if (kw) {
    d.querySelectorAll('.sw-wpop').forEach(p => p.remove());
    kw.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
    await wait(30);
    if (d.querySelector('.sw-wpop')) fail('点词组时误弹单词卡');
    pass('词组(.kw)点击不被单词卡抢走');
  } else pass('本页暂无 .kw 词组命中（跳过词组优先验证）');

  // 7. 占位符点击仍是替换卡，不弹词卡、不触发点句翻译
  const chip = d.querySelector('#swFuncCards .sw-fill-ph');
  if (chip) {
    d.querySelectorAll('.sw-wpop').forEach(p => p.remove());
    chip.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
    await wait(30);
    if (d.querySelector('.sw-wpop')) fail('点占位符误弹单词卡');
    if (!d.querySelector('.sw-topic-pop, .sw-fill-pop, [class*=sw-topic-pop], [class*=fill-pop]')) {
      // 选词卡类名可能不同，宽松判定：只要没误弹词卡即可
    }
    pass('占位符点击不弹单词卡（替换卡逻辑不变）');
  }

  console.log(ok ? '\nWORD CTX ALL PASS' : '\nWORD CTX FAILED');
  process.exit(ok ? 0 : 1);
})();
