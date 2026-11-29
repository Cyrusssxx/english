/* 真实 DOM 验证 nearmap 第三个按钮「生词汇总」：jsdom 加载页面 + 桩生词本/难词表，跑主题分组/去重/筛选/切换。 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');

const PWA = path.join(__dirname, '..', 'pwa');
const html = fs.readFileSync(path.join(PWA, 'nearmap.html'), 'utf8');
const vmjs = fs.readFileSync(path.join(PWA, 'js/vocabmap.js'), 'utf8');
const topic = fs.readFileSync(path.join(PWA, 'data/topic_map.json'), 'utf8');
const src = fs.readFileSync(path.join(PWA, 'data/vocab_src_map.json'), 'utf8');
const inline = [...html.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const switcher = inline[inline.length - 1];

let ok = true;
const fail = m => { ok = false; console.log('FAIL ' + m); };
const pass = m => console.log('OK   ' + m);
const wait = ms => new Promise(r => setTimeout(r, ms));

const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'http://localhost/nearmap.html', pretendToBeVisual: true });
const { window } = dom;
const d = window.document;

const DATA = [
  { word: 'allocate', meaning: '分配', article_id: '2020_text1', sentence_id: 's1', seq: 5 },
  { word: 'allocate', meaning: '重复词（归首次）', article_id: '2021_text1', sentence_id: 's2', seq: 9 },
  { word: 'take advantage of', meaning: '利用', article_id: '2021_text2', sentence_id: 's3', seq: 4 },
  { word: 'curb', meaning: '抑制', article_id: 'en1_2015_text2', sentence_id: 's4', seq: 3 },
  { word: 'primary', meaning: '首要的', article_id: '2025_writing_a', sentence_id: '', seq: 2 },
  { word: 'Accommodating', meaning: 'v. 接纳', article_id: '', sentence_id: '', seq: 1,
    example_en: 'Accommodating this new world of people in motion will require new attitudes on both sides of the immigration battle.' }
];
const HARD = new Set(['allocate', 'take advantage of', 'primary', 'accommodating']);

window.fetch = url => Promise.resolve({
  ok: true, status: 200,
  json: () => Promise.resolve(JSON.parse(
    String(url).indexOf('topic_map.json') >= 0 ? topic :
    String(url).indexOf('vocab_src_map.json') >= 0 ? src : '{}'))
});
window.migrateVocabDecks = async () => {};
window.vocabByDeck = async () => DATA.slice();
window.loadHardwords = async () => {};
window.isHardLoaded = () => true;
window.isHard = w => HARD.has(String(w || '').toLowerCase());

try { window.eval(vmjs); } catch (e) { fail('vocabmap.js 异常: ' + e.message + '\n' + e.stack); }
try { window.eval(switcher); } catch (e) { fail('按钮切换异常: ' + e.message + '\n' + e.stack); }

(async () => {
  await wait(200);

  const btns = [...d.querySelectorAll('.vw-btn')];
  if (btns.length !== 3 || btns[2].dataset.v !== 'words') fail('第三按钮缺失: ' + btns.map(b => b.dataset.v));
  else pass('顶部三个按钮：near / phrase / words');

  btns[2].click();
  await wait(20);
  if (d.getElementById('viewWords').hidden || !d.getElementById('viewNear').hidden || !d.getElementById('viewPhrase').hidden) {
    fail('点第三按钮后 section 显隐错误');
  } else pass('点第三按钮只显示「生词汇总」，其余隐藏');
  if (window.localStorage.getItem('nm_view_v1') !== 'words') fail('第三按钮选择未记忆');
  else pass('按钮选择写入 localStorage');

  const items = () => [...d.querySelectorAll('#vmContent .vm-item')];
  const cnt = () => d.getElementById('vmCount').textContent;
  if (items().length && items().every(x => x.parentElement && x.parentElement.classList.contains('vm-list'))) {
    pass('词条包在 .vm-list 内（CSS 多列铺满整行）');
  } else fail('词条未包进 .vm-list，单主题会只占一列');
  if (items().length !== 4 || !/仅精选难词/.test(cnt())) fail(`默认难词筛选：${items().length} 条 / ${cnt()}`);
  else pass('默认仅精选难词：4 条（curb 被筛掉）');

  const heads = [...d.querySelectorAll('#vmContent .ph-card h3')].map(h => h.childNodes[0].textContent.trim());
  if (JSON.stringify(heads) !== JSON.stringify(['政法', '商业经济', '科学科技', '其他'])) fail('默认主题分组: ' + JSON.stringify(heads));
  else pass('主题分组：政法 / 商业经济 / 科学科技 / 其他');

  const backfill = [...d.querySelectorAll('#vmContent .ph-card')].find(c => /政法/.test(c.querySelector('h3').textContent));
  const acc = backfill && [...backfill.querySelectorAll('.vm-item')].find(x => /Accommodating/.test(x.textContent));
  if (!acc || !/2013/.test(acc.textContent) || !/2013_text2/.test(acc.querySelector('a').getAttribute('href'))) {
    fail('无来源词条未按例句反查归主题: ' + (acc ? acc.textContent : '未找到'));
  } else pass('无来源词条按例句反查 2013_text2 → 政法组');

  const dup = items().filter(x => /allocate/.test(x.textContent));
  if (dup.length !== 1 || !/2020_text1/.test(dup[0].querySelector('a').getAttribute('href'))) {
    fail('去重或来源错误: ' + dup.map(x => x.innerHTML).join(' | '));
  } else pass('同词跨篇只留一条，归首次加入的 2020_text1');

  const hard = d.getElementById('vmHard');
  hard.checked = false;
  hard.dispatchEvent(new window.Event('change'));
  await wait(20);
  if (items().length !== 5) fail('取消难词筛选后条数 ' + items().length);
  else pass('取消「仅精选难词」后 5 条（去重后全量）');
  const allHeads = [...d.querySelectorAll('#vmContent .ph-card h3')].map(h => h.childNodes[0].textContent.trim());
  if (!allHeads.includes('政法') || allHeads.filter(x => x === '其他').length !== 1) fail('全量分组缺政法/其他: ' + JSON.stringify(allHeads));
  else pass('全量分组含政法（英一完形）与「其他」（作文/无来源）');

  const chip = (f, v) => [...d.querySelectorAll('#vmFilters .wn-chip')].find(b => b.getAttribute('data-f') === f && b.getAttribute('data-v') === v);
  chip('cat', '其他').click();
  await wait(20);
  if (items().length !== 1 || !/primary/.test(items()[0].textContent)) fail('主题=其他 后: ' + items().map(x => x.textContent).join(','));
  else pass('主题筛选「其他」→ 1 条（作文词 primary，无法反查）');
  chip('cat', '').click();
  await wait(20);

  chip('exam', '英语一').click();
  await wait(20);
  if (items().length !== 1 || !/curb/.test(items()[0].textContent)) fail('科目=英一 后: ' + items().map(x => x.textContent).join(','));
  else pass('科目筛选「英一」→ 1 条 curb');
  chip('exam', '').click();
  await wait(20);

  const yr = d.getElementById('vmYear');
  yr.value = '2020';
  yr.dispatchEvent(new window.Event('change'));
  await wait(20);
  if (items().length !== 1 || !/allocate/.test(items()[0].textContent)) fail('年份=2020 后: ' + items().map(x => x.textContent).join(','));
  else pass('年份筛选 2020 → 1 条 allocate');
  yr.value = '';
  yr.dispatchEvent(new window.Event('change'));
  await wait(20);

  const q = d.getElementById('vmSearch');
  q.value = '利用';
  q.dispatchEvent(new window.Event('input'));
  await wait(20);
  if (items().length !== 1 || !/take advantage of/.test(items()[0].textContent)) fail('搜索释义后: ' + items().map(x => x.textContent).join(','));
  else pass('搜中文释义 → 1 条 take advantage of');

  console.log(ok ? '\nALL PASS' : '\nHAS FAILURE');
  process.exit(ok ? 0 : 1);
})();
