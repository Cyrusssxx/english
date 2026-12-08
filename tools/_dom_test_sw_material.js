/* 守住 2026-12-02 蛋挞包材料补句 + 3 处说明口径 + 2 句必背去绕：
   新句全部落盘且默认填词无空槽 / 逐句 def 覆盖语法易错槽 / 必背两句不绕 /
   framework/linkers/notes 不再写死旧三连。 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');

const PWA = path.join(__dirname, '..', 'pwa');
const html = fs.readFileSync(path.join(PWA, 'smallwriting.html'), 'utf8');
const swjson = fs.readFileSync(path.join(PWA, 'data/small_writing.json'), 'utf8');
const wordsjson = fs.readFileSync(path.join(PWA, 'data/writing_words.json'), 'utf8');

let ok = true;
const fail = m => { ok = false; console.log('FAIL ' + m); };
const pass = m => console.log('OK   ' + m);

const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'http://localhost/smallwriting.html', pretendToBeVisual: true });
const { window } = dom;
window.fetch = url => {
  let body = null;
  if (url.indexOf('small_writing.json') >= 0) body = swjson;
  if (url.indexOf('writing_words.json') >= 0) body = wordsjson;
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
  const pools = data.func_cards.flatMap(c => c.pool || []);

  // 1. 蛋挞包新增句一条不缺
  const NEW = [
    'Having given some thought to our {{task}}',
    'Since you mentioned your interest in {{topic}}',
    "As you mentioned your interest in {{topic}}, I'd like to recommend",
    'I have been looking forward to our scheduled meeting',
    'In response to your inquiry',
    'The main duties include guiding visitors',
    'An interactive session will allow participants',
    'Our play is based on {{work}}',
    'It will feature lively dialogue',
    'I particularly enjoy {{activity}}',
    'The primary reason for {{topic}} is that {{reason}}',
    'Could we reschedule our meeting for {{time}}',
  ];
  const miss = NEW.filter(k => !pools.some(s => (s.en || '').startsWith(k)));
  if (miss.length) fail('新增功能句缺失: ' + miss.join(' / '));
  else pass('蛋挞包新增功能句 ' + NEW.length + ' 条全部落盘');

  // 2. DOM 里这些句子已默认填词、无空槽
  const txt = d.getElementById('swFuncCards').textContent;
  if (/\{\{[a-z0-9_]+\}\}/.test(txt)) fail('功能句卡仍有未填占位符');
  else pass('功能句卡新增句同样默认填词、无空槽');

  // 3. 逐句 def 覆盖语法易错槽（our {{task}} / recommend {{item}} / reason for {{topic}}）
  const byEn = k => pools.find(s => (s.en || '').startsWith(k)) || {};
  const taskDef = (byEn('Having given some thought').def || {}).task;
  if (!taskDef || taskDef.en !== 'group project') fail('共同任务句 task 未用逐句 def（会变 our take an online course）');
  const recDef = (byEn("As you mentioned your interest").def || {});
  if (!recDef.topic || !recDef.item) fail('推荐句未用逐句 def 理顺话题/推荐物');
  const cancelDef = (byEn('The primary reason for').def || {});
  if (!cancelDef.topic || !cancelDef.reason) fail('取消主因句未用逐句 def');
  else pass('语法易错槽均有逐句默认词（group project / 推荐物 / 取消主因）');

  // 4. 24 句必背里两句绕句已替换
  const s2 = data.banks.find(b => b.id === 'p2_advice_s2').items.find(i => i.tier === 'must').en;
  const s3 = data.banks.find(b => b.id === 'p2_advice_s3').items.find(i => i.tier === 'must').en;
  if (/highly beneficial/.test(s2)) fail('必背 s2 仍是绕句 highly beneficial');
  if (/taking concrete steps|optimize the current situation/.test(s3)) fail('必背 s3 仍是绕句 taking concrete steps');
  if (!/so that you can make steady progress/.test(s3)) fail('必背 s3 未换成短因果句');
  const mustCount = (data.banks || []).reduce((n, b) => n + b.items.filter(i => i.tier === 'must' || i.tier === 'core').length, 0);
  if (mustCount !== 24) fail('必背句数 ' + mustCount + ' != 24');
  else pass('必背两句去绕完成，仍为 24 句');

  // 5. 3 处说明不再写死旧三连
  const linkers = (data.linkers || []).map(x => (x.banned || '') + (x.better || '')).join(' ');
  if (/全站已统一/.test(linkers)) fail('linkers 仍写「稳组全站已统一」');
  if (!/骨架/.test(linkers)) fail('linkers 未指向功能句卡骨架');
  const fw = (data.framework || []).map(x => x.en).join(' ');
  if (/To start with, \+ 要点|More importantly, \+ 要点/.test(fw)) fail('framework 仍写死衔接词前缀');
  const notes = (data.notes || []).map(x => x.text || '').join(' ');
  if (/To start with、More importantly/.test(notes)) fail('notes 仍教旧三连');
  if (!/骨架换一换/.test(notes)) fail('notes 未改为换骨架口径');
  else pass('framework / linkers / notes 三处说明改为骨架口径');

  // 6. 三段变体落地
  const p3 = data.func_cards.find(c => c.id === 'sw_func_p3').pool.map(s => s.en).join(' | ');
  if (!/participation \/ application/.test(p3) || !/useful \/ helpful/.test(p3)) fail('第三段 participation/useful 变体缺失');
  if (!/This would mean a lot to me/.test(p3) && !pools.some(s => /This would mean a lot to me/.test(s.en))) fail('This would mean a lot to me 变体缺失');
  else pass('第三段三条变体（participation / helpful / mean a lot）就位');

  console.log(ok ? '\nSW MATERIAL ALL PASS' : '\nSW MATERIAL FAILED');
  process.exit(ok ? 0 : 1);
})();
