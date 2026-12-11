/* 守住第一段精简版：14 句可见 / 2 组 / 常用信型按 rank 排序 / 12 种意图合为 {{intent}} 芯片替换。
   骨架仍按 2.27 讲义「背景+意图」两句；不复活 I am writing to。 */
const fs = require('fs');
const path = require('path');
const data = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'pwa', 'data', 'small_writing.json'), 'utf8'));
let ok = true;
const pass = m => console.log('OK   ' + m);
const fail = m => { ok = false; console.log('FAIL ' + m); };

const card = (data.func_cards || []).find(c => c.id === 'sw_func_p1');
if (!card) { fail('缺 sw_func_p1 卡'); process.exit(1); }

// 1. 骨架三套按讲义两句
const names = (card.skeletons || []).map(s => s.name);
if (names.slice(0, 3).join('/') !== '建议信/通知邀请/倡议书') fail('骨架场景名不对: ' + names.join('/'));
else pass('三套场景骨架：建议信 / 通知邀请 / 倡议书');
const need = {
  '建议信': [/Thanks for your email/, /would like to \{\{intent\}\}\./],
  '通知邀请': [/It is a pleasure to inform/, /This notice is intended to \{\{intent\}\}\./],
  '倡议书': [/becomes increasingly severe/, /I would like to \{\{intent\}\}\./],
};
const skBad = [];
Object.entries(need).forEach(([name, pats]) => {
  const s = card.skeletons.find(x => x.name === name);
  if (!s) { skBad.push(name + ' 缺'); return; }
  pats.forEach((p, i) => { if (!p.test(s.en)) skBad.push(name + ' 第' + (i + 1) + '句不符'); });
  // intent 芯片嵌在句中，前后文字连成完整一句；中英都要有，且自带默认词
  ['en', 'cn'].forEach(lang => {
    const m = /(.+?)\{\{intent\}\}(.+)/.exec(s[lang]);
    if (!m || !m[1].trim() || !m[2].trim()) skBad.push(name + ' ' + lang + ' intent 未接前后句');
  });
  if (!s.def || !s.def.intent || !s.def.intent.en) skBad.push(name + ' 缺 intent 默认词');
  if (/I am writing to/.test(s.en)) skBad.push(name + ' 复活 I am writing to');
});
if (skBad.length) fail('骨架两句式: ' + skBad.join(' | '));
else pass('三套骨架均为「背景提要 + 来信意图」两句式');

// 2. 2 组 + 14 句可见（47 条全保留、33 条 hidden、数字索引不动）
const groups = (card.pool_groups || []).map(g => g.name);
if (groups.join('/') !== '先背 · 常用信型/备用 · 公务通知') fail('两组分类不对: ' + groups.join('/'));
else pass('两组分类：先背 · 常用信型 / 备用 · 公务通知');
const pool = card.pool || [];
const vis = pool.filter(s => !s.hidden);
if (pool.length !== 47) fail('池总数应 47（46 原句 + 1 万能句），实为 ' + pool.length);
if (vis.length !== 14) fail('可见句应 14，实为 ' + vis.length);
else if (pool.filter(s => s.hidden).length !== 33) fail('hidden 句应 33');
else pass('弹药 14 句可见 / 33 句隐藏，原 46 句一条未删');

// 3. rank 唯一，先背 10 句按频率排（万能意图 → 建议 → 通知 → 介绍推荐…）
const ranks = vis.map(s => s.rank);
if (new Set(ranks).size !== vis.length) fail('rank 不唯一: ' + ranks.join(','));
const ranked = [...vis].sort((a, b) => a.rank - b.rank);
if (ranked[0].en !== 'I would like to {{intent}}.'
    || !ranked[1].en.startsWith('I was delighted to hear')
    || !ranked[2].en.startsWith('Our university is going to hold')) {
  fail('常用信型未排前: ' + ranked.slice(0, 4).map(x => x.en.slice(0, 35)).join(' | '));
} else pass('rank 排序：万能意图 → 建议 → 通知 → 其余');
if (vis.filter(s => s.cat === '先背 · 常用信型').length !== 10
    || vis.filter(s => s.cat === '备用 · 公务通知').length !== 4) fail('两组句子数不是 10/4');

// 4. 万能意图句在，且同框架近义句已隐藏
const master = vis.find(s => s.en === 'I would like to {{intent}}.' && s.cn === '我想{{intent}}。');
if (!master) fail('缺万能意图句 / 中文槽位');
else pass('万能意图句在位，点 {{intent}} 芯片替换 12 种信型');
const merged = [
  'I would like to express my gratitude for',
  'Please allow me to apologize for',
  'I would like to complain about',
  'I would like to congratulate you on',
  'I would like to recommend',
  'Please allow me to express my gratitude',
];
const stillVisible = merged.filter(k => vis.some(s => s.en.startsWith(k)));
if (stillVisible.length) fail('近义意图句仍占位: ' + stillVisible.join(' | '));
else pass('同框架意图句已收进芯片，不再逐句占屏');

// 5. 讲义代表句（可见部分）+ 禁用句式
const joints = [
  'Thanks for your email. I am very glad to hear that',
  'I am an undergraduate at a university, majoring in',
  'This notice serves the purpose of introducing',
];
const miss = joints.filter(k => !vis.some(s => s.en.startsWith(k)));
if (miss.length) fail('讲义代表句缺失: ' + miss.join(' | '));
else pass('讲义代表句保留');
const banned = pool.filter(s => /I am writing to|\b(First|To start with|To begin with)\b/.test(s.en));
if (banned.length) fail('弹药有禁用句式 ' + banned.length + ' 条: ' + banned[0].en);
else pass('弹药无 I am writing to / First / To start with');

console.log(ok ? '\nP1 LEAN ALL PASS' : '\nP1 LEAN FAILED');
process.exit(ok ? 0 : 1);
