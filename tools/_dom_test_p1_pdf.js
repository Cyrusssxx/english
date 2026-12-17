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

// 1. 第一段 6 套必背骨架统一形式（2026-12-18）：称呼/标题 + 「As a student in our department, it gives me great pleasure to ...」+「I would like to ... and ...」
const names = (card.skeletons || []).map(s => s.name);
if (names.join('/') !== '建议信/通知邀请/倡议书/邀请信/推荐信/询问信') fail('骨架场景名不对: ' + names.join('/'));
else pass('六套场景骨架：建议信 / 通知邀请 / 倡议书 / 邀请信 / 推荐信 / 询问信');
// 第一段顶部「⭐ 优先背 · 万能开头公式」数据
const pb = card.priority_block;
if (!pb || !Array.isArray(pb.lines) || pb.lines.length !== 3 || pb.lines[0].indexOf('As a student in our department, it gives me great pleasure to') < 0)
  fail('缺少 priority_block 万能开头公式');
else pass('第一段 priority_block：身份 → 高兴来意 → 双动作目的');
const skBad = [];
(card.skeletons || []).forEach(s => {
  const lines = s.en.split('\n').filter(x => x.trim());
  const prose = lines.slice(1).join(' ');
  const parts = prose.split('. ').filter(Boolean);
  if (lines.length < 2 || !/^As a student in our department, it gives me great pleasure to /.test(prose)) skBad.push(s.name + ' 首句不是 As a student in our department, it gives me great pleasure to');
  if (!/I would like to .+ and /.test(prose)) skBad.push(s.name + ' 目的句缺 I would like to + 双动作');
  if (parts.length !== 2) skBad.push(s.name + ' 正文句数 ' + parts.length + '（应 2）');
  parts.forEach((pt, i) => {
    const n = (pt.match(/[A-Za-z0-9'-]+/g) || []).length;
    if (n > 22) skBad.push(s.name + ' 第' + (i + 1) + '句超 22 词(' + n + ')');
  });
  const enLines = lines.length;
  const cnLines = s.cn.split('\n').filter(x => x.trim()).length;
  if (enLines !== cnLines) skBad.push(s.name + ' 中英行数不等');
  if (/I am writing to/.test(s.en)) skBad.push(s.name + ' 复活 I am writing to');
  const toks = new Set((s.en.match(/\{\{(\w+)\}\}/g) || []).concat(s.cn.match(/\{\{(\w+)\}\}/g) || []).map(x => x.slice(2, -2)));
  const defs = Object.keys(s.def || {});
  if (defs.some(k => !toks.has(k)) || [...toks].some(k => defs.indexOf(k) < 0)) skBad.push(s.name + ' 占位符/def 不齐');
});
if (skBad.length) fail('骨架统一形式: ' + skBad.join(' | '));
else pass('六套骨架统一「As a student in our department, it gives me great pleasure to ... + I would like to ... and ...」两句，≤22词');

// 2. 2 组 + 14 句可见（48 条全保留：46 原句 + 万能句 + 事项类呼告句；34 hidden，数字索引不动）
const groups = (card.pool_groups || []).map(g => g.name);
if (groups.join('/') !== '先背 · 常用信型/备用 · 公务通知') fail('两组分类不对: ' + groups.join('/'));
else pass('两组分类：先背 · 常用信型 / 备用 · 公务通知');
const pool = card.pool || [];
const vis = pool.filter(s => !s.hidden);
if (pool.length !== 48) fail('池总数应 48（46 原句 + 万能句 + 事项类呼告句），实为 ' + pool.length);
if (vis.length !== 14) fail('可见句应 14，实为 ' + vis.length);
else if (pool.filter(s => s.hidden).length !== 34) fail('hidden 句应 34');
else pass('弹药 14 句可见 / 34 句隐藏，原 46 句一条未删');

// 3. rank 唯一，先背 10 句按频率排（万能句 → 建议 → 通知 → 介绍推荐…）
const ranks = vis.map(s => s.rank);
if (new Set(ranks).size !== vis.length) fail('rank 不唯一: ' + ranks.join(','));
const ranked = [...vis].sort((a, b) => a.rank - b.rank);
if (ranked[0].en !== 'Your active participation and cooperation would be highly appreciated.'
    || !ranked[1].en.startsWith('I was delighted to hear')
    || !ranked[2].en.startsWith('Our university is going to hold')) {
  fail('常用信型未排前: ' + ranked.slice(0, 4).map(x => x.en.slice(0, 35)).join(' | '));
} else pass('rank 排序：万能句 → 建议 → 通知 → 其余');
if (vis.filter(s => s.cat === '先背 · 常用信型').length !== 10
    || vis.filter(s => s.cat === '备用 · 公务通知').length !== 4) fail('两组句子数不是 10/4');

// 4. 万能句在（用户指定，接第一段末句），不再带 {{intent}} 占位
const master = vis.find(s => s.en === 'Your active participation and cooperation would be highly appreciated.' && s.cn === '我们将非常感激您的积极参与与配合。');
if (!master) fail('缺万能句 / 中文口径');
else if (master.def) fail('万能句不应带 def 占位');
else pass('万能句在位，无占位符、跨信型通用');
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
