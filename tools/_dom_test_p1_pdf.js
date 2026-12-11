/* 守住 2.27 讲义第一段补齐：三套骨架「背景+意图」两句、四类弹药、不复活 I am writing to。 */
const fs = require('fs');
const path = require('path');
const data = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'pwa', 'data', 'small_writing.json'), 'utf8'));
let ok = true;
const pass = m => console.log('OK   ' + m);
const fail = m => { ok = false; console.log('FAIL ' + m); };

const card = (data.func_cards || []).find(c => c.id === 'sw_func_p1');
if (!card) { fail('缺 sw_func_p1 卡'); process.exit(1); }

// 1. 骨架三套按讲义两句：背景提要 + 来信意图
const names = (card.skeletons || []).map(s => s.name);
if (names.slice(0, 3).join('/') !== '建议信/通知邀请/倡议书') fail('骨架场景名不对: ' + names.join('/'));
else pass('三套场景骨架：建议信 / 通知邀请 / 倡议书');
const need = {
  '建议信': [/Thanks for your email/, /would like to offer/],
  '通知邀请': [/It is a pleasure to inform/, /This notice is intended/],
  '倡议书': [/becomes increasingly severe/, /call on everyone to take action/],
};
const skBad = [];
Object.entries(need).forEach(([name, pats]) => {
  const s = card.skeletons.find(x => x.name === name);
  if (!s) { skBad.push(name + ' 缺'); return; }
  pats.forEach((p, i) => { if (!p.test(s.en)) skBad.push(name + ' 第' + (i + 1) + '句不符'); });
  if (/I am writing to/.test(s.en)) skBad.push(name + ' 复活 I am writing to');
});
if (skBad.length) fail('骨架两句式: ' + skBad.join(' | '));
else pass('三套骨架均为「背景提要 + 来信意图」两句式');

// 2. 四类分组齐全且都有句子
const groups = (card.pool_groups || []).map(g => g.name);
const want = ['背景提要', '来信意图', '公务身份句', '通知概况+目的'];
if (groups.join('/') !== want.join('/')) fail('四类分组不对: ' + groups.join('/'));
else if (want.some(g => !(card.pool || []).some(s => s.cat === g))) fail('有分组无句子');
else pass('四类分组齐全：' + groups.join(' / '));

// 3. 弹药 ≥35 句，含讲义原文代表句；无 I am writing to / 旧衔接词
const pool = card.pool || [];
if (pool.length < 35) fail('弹药仅 ' + pool.length + ' 句（应 ≥35）');
else pass('弹药 ' + pool.length + ' 句');
const joints = [
  'Thanks for your email. I am very glad to hear that',
  'Allow me to extend my warmest greetings to you.',
  'I would like to express my gratitude for',
  'I would like to call on everyone to',
  'I am an undergraduate at a university, majoring in',
  'This notice serves the purpose of introducing',
];
const miss = joints.filter(k => !pool.some(s => s.en.startsWith(k)));
if (miss.length) fail('讲义代表句缺失: ' + miss.join(' | '));
else pass('讲义四类代表句全部落盘');
const banned = pool.filter(s => /I am writing to|\b(First|To start with|To begin with)\b/.test(s.en));
if (banned.length) fail('弹药有禁用句式 ' + banned.length + ' 条: ' + banned[0].en);
else pass('弹药无 I am writing to / First / To start with');

console.log(ok ? '\nP1 PDF ALL PASS' : '\nP1 PDF FAILED');
process.exit(ok ? 0 : 1);
