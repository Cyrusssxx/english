/* 2026-12-10：小作文「统一 8 句位骨架」专项回归。
   背景：核实《26 考研英语小作文模板》后把 10 套各自独立的整信骨架统一成 1 套：
     ① 背景句 ② 来意句 ③ 过渡句 ④ One point worth noting is that ⑤ Equally importantly, ⑥ Finally, ⑦⑧ 收尾
   本测试锁住「不再退回 10 套变体骨架」，并锁住公私二分判定确实渲染出来
   （#swSteps 容器原先在 HTML 里缺失，步骤区块一直没显示）。 */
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
const wc = s => (String(s || '').trim().split(/\s+/).filter(x => /[A-Za-z0-9]/.test(x))).length;

(async () => {
  await wait(300);
  const sw = JSON.parse(swjson);
  const bankPart = {};
  sw.banks.forEach(b => { bankPart[b.id] = b.part; });

  const L1 = 'One point worth noting is that';
  const L2 = 'Equally importantly,';
  const L3 = 'Finally,';
  const TYPES = ['intro', 'advice', 'notice', 'invite', 'inquire', 'opinion', 'thanks', 'congrats', 'apology', 'complaint'];

  // 1. 数据层：10 型全部 8 句位，段分布 2/4/2
  const shapeBad = [];
  TYPES.forEach(t => {
    const L = sw.letters[t];
    if (!L) { shapeBad.push(t + ' 缺 letters'); return; }
    const rows = L.rows || [];
    if (rows.length !== 8) { shapeBad.push(t + ' 句数=' + rows.length); return; }
    const parts = rows.map(r => (r[0] ? bankPart[String(r[0]).split('#')[0]] : 3));
    if (parts.join('') !== '11222233') shapeBad.push(t + ' 段分布=' + parts.join(''));
  });
  if (shapeBad.length) fail('骨架句位不统一: ' + shapeBad.join(' | '));
  else pass('10 型全部 8 句位，段分布统一 2/4/2');

  // 2. 三个衔接词全站固定（这是「好背」的核心）
  const linkBad = [];
  TYPES.forEach(t => {
    const r = sw.letters[t].rows;
    if (r[3][1].indexOf(L1) < 0) linkBad.push(t + ' 要点①');
    if (r[4][1].indexOf(L2) !== 0) linkBad.push(t + ' 要点②');
    if (r[5][1].indexOf(L3) !== 0) linkBad.push(t + ' 要点③');
  });
  if (linkBad.length) fail('衔接词未统一: ' + linkBad.join(', '));
  else pass('10 型要点①②③ 全部固定为 One point worth noting is that / Equally importantly, / Finally,');

  // 3. 旧骨架残留清零（曾经散成十几种）
  const legacy = ['To start with,', 'To begin with,', 'First and foremost,', 'First,', 'In addition,',
    'Furthermore,', 'In particular,', 'Beyond that,', 'To a large extent,', 'Taken together,',
    'From a personal standpoint,', 'Without doubt,', 'Consequently,', 'Specifically,',
    'In light of these facts,', 'To my profound disappointment,', 'I must admit that', 'Given your rich experience'];
  const hit = [];
  TYPES.forEach(t => sw.letters[t].rows.forEach((r, i) => {
    legacy.forEach(w => { if (r[1].indexOf(w) >= 0) hit.push(t + '#' + i + ' ' + w); });
  }));
  if (hit.length) fail('整信残留旧衔接词: ' + hit.join(', '));
  else pass('整信正文旧衔接词清零（' + legacy.length + ' 种全部不再出现）');

  // 4. cn_paras 三段齐全 + 正文 100..140 词
  const cnBad = [], wordBad = [];
  TYPES.forEach(t => {
    const L = sw.letters[t];
    if ((L.cn_paras || []).length !== 3) cnBad.push(t);
    const n = wc(L.rows.map(r => r[1]).join(' '));
    if (n < 100 || n > 140) wordBad.push(t + '=' + n);
  });
  if (cnBad.length) fail('cn_paras 段数不对: ' + cnBad.join(','));
  else pass('10 型 cn_paras 均为 3 段');
  if (wordBad.length) fail('正文词数越界（应 100..140）: ' + wordBad.join(','));
  else pass('10 型正文均 100..140 词');

  // 4b. 三要点每行「动作句 + 效果句」两句，单句 ≤22 词（2026-12-11 用户要求）
  const p2Bad = [];
  TYPES.forEach(t => {
    [3, 4, 5].forEach(i => {
      const en = sw.letters[t].rows[i][1];
      const ss = en.split('. ').map(s => s.trim()).filter(Boolean);
      if (ss.length < 2) p2Bad.push(t + '#' + i + ' 不足两句');
      ss.forEach(s => { if (wc(s) > 22) p2Bad.push(t + '#' + i + ' 单句' + wc(s) + '词'); });
    });
  });
  if (p2Bad.length) fail('要点动作+效果不达标: ' + p2Bad.slice(0, 8).join(', '));
  else pass('10 型 × 3 要点均为动作句+效果句，单句 ≤22 词');

  // 5. 场景范文同骨架
  const varBad = [];
  TYPES.forEach(t => (sw.letters[t].variants || []).forEach(v => {
    if ((v.rows || []).length !== 8) varBad.push(t + ':' + v.id + ' 句数=' + (v.rows || []).length);
  }));
  if (varBad.length) fail('场景范文骨架不一致: ' + varBad.join(', '));
  else pass('场景范文（推荐信 / 招募志愿者）同为 8 句位');
  const varP2Bad = [];
  TYPES.forEach(t => (sw.letters[t].variants || []).forEach(v => {
    [3, 4, 5].forEach(i => {
      const ss = (v.rows[i][1] || '').split('. ').filter(Boolean);
      if (ss.length < 2) varP2Bad.push(t + ':' + v.id + '#' + i);
    });
  }));
  if (varP2Bad.length) fail('场景范文要点缺效果句: ' + varP2Bad.join(','));
  else pass('场景范文三要点同样动作+效果两句');

  // 6. 公私二分判定进了 steps，且编号连续
  const steps = sw.steps || [];
  const pp = steps.find(s => /公私判定/.test(s.name || ''));
  if (!pp) fail('steps 里没有公私二分判定');
  else if (pp.layout !== 'compare' || !pp.compare) fail('公私判定缺 compare 两栏结构');
  else {
    const heads = (pp.compare.heads || []).join('|');
    if (!/私人信函/.test(heads) || !/公务信函/.test(heads)) fail('公私判定两栏表头不对: ' + heads);
    else if ((pp.compare.rows || []).length < 4) fail('公私判定对比行数不足');
    else pass('steps 含公私判定两栏对比：' + heads + ' · ' + pp.compare.rows.length + ' 行');
  }
  if (steps.map(s => s.no).join(',') !== steps.map((_, i) => i + 1).join(',')) fail('steps 编号不连续: ' + steps.map(s => s.no).join(','));
  else pass('steps 编号连续 1..' + steps.length);

  // 7. DOM：#swSteps 容器存在并渲染出公私判定（此前容器缺失，步骤区块从未显示）
  const stepBox = d.getElementById('swSteps');
  if (!stepBox) fail('#swSteps 容器缺失，步骤区块渲染不出来');
  else {
    const txt = stepBox.textContent || '';
    if (!/公私判定/.test(txt)) fail('#swSteps 渲染内容里没有公私判定');
    else if (stepBox.querySelectorAll('.sw-step').length !== steps.length) fail('#swSteps 步骤数 ' + stepBox.querySelectorAll('.sw-step').length + ' != ' + steps.length);
    else pass('#swSteps 渲染 ' + steps.length + ' 条步骤，含公私二分判定');
  }

  // 8. DOM：逐型切换，渲染出 3 个正文段、2/4/2 句、三个衔接词在正文里
  const domBad = [];
  for (const t of TYPES) {
    const tab = d.querySelector('#swTypeTabs .sw-ttab[data-t="' + t + '"]');
    if (!tab) { domBad.push(t + ' 无类型 tab'); continue; }
    tab.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
    await wait(40);
    const bodies = [...d.querySelectorAll('#swLetter .sw-para-body')];
    const counts = bodies.map(b => b.querySelectorAll('.sw-ls').length).join('/');
    if (counts !== '2/4/2') { domBad.push(t + ' 段句数=' + counts); continue; }
    const txt = d.getElementById('swLetter').textContent || '';
    if (txt.indexOf(L1) < 0 || txt.indexOf(L2) < 0 || txt.indexOf(L3) < 0) domBad.push(t + ' 渲染缺固定衔接词');
    const cn = d.querySelectorAll('#swLetter .sw-para-cn');
    if (cn.length !== 3) domBad.push(t + ' 段译文块=' + cn.length);
  }
  if (domBad.length) fail('DOM 渲染骨架不符: ' + domBad.join(' | '));
  else pass('DOM：10 型逐个切换均为 3 段 · 2/4/2 句 · 三衔接词在位 · 3 段译文块');

  // 9. DOM：排版专项 —— 截图里「不写自我介绍」「，直接进来意句」断行的根因
  if (stepBox) {
    const cmp = stepBox.querySelector('.sw-step-cmp');
    if (!cmp) fail('公私判定未渲染两栏对比 .sw-step-cmp');
    else {
      const heads = [...cmp.querySelectorAll('.sw-cmp-h span')].map(x => (x.textContent || '').trim()).filter(Boolean);
      if (heads.join('|') !== '私人信函|公务信函') fail('两栏表头渲染不对: ' + heads.join('|'));
      else if (cmp.querySelectorAll('.sw-cmp-r').length !== (pp ? pp.compare.rows.length : -1)) fail('对比渲染行数不符');
      else pass('DOM：公私判定两栏对比 ' + heads.join(' / ') + ' · ' + cmp.querySelectorAll('.sw-cmp-r').length + ' 行');
    }
    const pairs = stepBox.querySelectorAll('.sw-step-pairs .sw-pair');
    if (pairs.length !== 0) fail('称呼卡片仍在重复举例（应只在公私判定表出现，实为 ' + pairs.length + ' 行）');
    else pass('DOM：称呼举例已去重，只在公私判定表里出现');
    const ident = ((pp && pp.compare.rows) || []).find(r => /身份句/.test(r[0] || ''));
    if (!ident || /\.\.\.|…/.test(ident[2] || '')
        || !/majoring in Computer Science\./.test(ident[2] || '')
        || !/serve as a judge for our English speech contest\./.test(ident[2] || '')) {
      fail('身份句举例仍是省略号或未补全: ' + (ident && ident[2]));
    } else pass('身份句两个举例都补全成完整句');
    const css = fs.readFileSync(path.join(PWA, 'css/style.css'), 'utf8');
    if (/\.sw-step-body b\s*\{[^}]*display:\s*block/.test(css)) fail('CSS 仍把正文 b 撑成 block（断行根因未除）');
    else pass('CSS：正文加粗不再独占一行');
    if (!/\.sw-cmp-h,\s*\.sw-cmp-r\s*\{\s*display:\s*grid/.test(css)) fail('CSS 缺两栏对比网格');
    else pass('CSS：公私判定两栏网格在位');
    if ((stepBox.textContent || '').indexOf('To be more specific') >= 0) fail('步骤文案残留过期衔接词 To be more specific');
    else pass('步骤文案无过期衔接词');
  }

  console.log(ok ? '\nALL PASS' : '\nHAS FAIL');
  process.exit(ok ? 0 : 1);
})();
