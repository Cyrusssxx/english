/* 真实 DOM 验证单词本汇总筛选：jsdom 加载 vocab.html + 桩 IndexedDB/词典，跑筛选/计数/导出。 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');

const PWA = path.join(__dirname, '..', 'pwa');
const html = fs.readFileSync(path.join(PWA, 'vocab.html'), 'utf8');
const idx2 = fs.readFileSync(path.join(PWA, 'data/index.json'), 'utf8');
const idx1 = fs.readFileSync(path.join(PWA, 'data/en1_index.json'), 'utf8');
const inline = [...html.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]).join('\n');

let ok = true;
const fail = m => { ok = false; console.log('FAIL ' + m); };
const pass = m => console.log('OK   ' + m);
const wait = ms => new Promise(r => setTimeout(r, ms));

const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'http://localhost/vocab.html', pretendToBeVisual: true });
const { window } = dom;

const rows = [
  { word: 'allocate', meaning: '分配', article_id: '2020_text1', sentence_id: 's1' },
  { word: 'take advantage of', meaning: '利用', article_id: '2021_text2', sentence_id: 's2' },
  { word: 'inevitable', meaning: '不可避免的', article_id: 'en1_2023_text1', sentence_id: 's3' },
  { word: 'in the long run', meaning: '从长远看', article_id: 'en1_2023_text1', sentence_id: 's3' },
  { word: 'random', meaning: '随机的', article_id: '', sentence_id: '' }
];
const dbRows = () => rows.map((r, i) => ({ ...r, decks: ['default'], seq: rows.length - i, added_at: '2026-11-29 12:00:00' }));

window.fetch = url => {
  let body = null;
  if (url.indexOf('en1_index.json') >= 0) body = idx1;
  else if (url.indexOf('index.json') >= 0) body = idx2;
  return Promise.resolve({ ok: body !== null, status: body !== null ? 200 : 404, json: () => Promise.resolve(JSON.parse(body || '{}')) });
};
window.esc = s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
window.toast = m => { window._toast = m; };
window.freqBadge = () => '';
window.annotateLite = t => window.esc(t);
window.migrateVocabDecks = async () => {};
window.loadDict = async () => {};
window.loadPhrases = async () => {};
window.loadFreq = async () => {};
window.getActiveDeck = () => 'default';
window.getDecks = () => [{ id: 'default', name: '我的生词本', builtin: true }];
window.deckCounts = async () => ({ __all__: rows.length, default: rows.length });
window.deckStats = async () => ({ newCount: 0, learning: 0, mastered: 0, dueToday: 0 });
window.vocabByDeck = async () => dbRows();
window.deckName = id => (id === 'default' ? '我的生词本' : id);
window.dbDelete = async () => {};
window.dbPut = async () => {};
window.addWordsBulk = async () => 0;
window.promptAsync = async () => null;
window.confirmAsync = async () => true;
window.URL.createObjectURL = () => 'blob:test';
window.URL.revokeObjectURL = () => {};
window.HTMLAnchorElement.prototype.click = function () { window._download = this.download; };

try { window.eval(inline); } catch (e) { fail('内联脚本异常: ' + e.message + '\n' + e.stack); }

(async () => {
  await wait(200);
  const d = window.document;

  const sels = [...d.querySelectorAll('#vocabFilter select')];
  const search = d.querySelector('#vocabFilter input[type="search"]');
  if (sels.length !== 4 || !search) fail(`筛选条控件 ${sels.length} 个 select / search=${!!search}`);
  else pass('筛选条：科目 / 年份 / 文章 / 单词词组 + 搜索框');

  if (d.querySelectorAll('.item-card').length !== rows.length) fail('初始卡片数 ' + d.querySelectorAll('.item-card').length);
  else pass('初始全部 ' + rows.length + ' 条');

  const meta2 = window.vocabMeta({ article_id: '2020_text1' });
  const meta1 = window.vocabMeta({ article_id: 'en1_2023_text1' });
  const meta0 = window.vocabMeta({ article_id: '' });
  if (meta2.exam !== '英语二' || meta2.year !== '2020' || meta1.exam !== '英语一' || meta1.year !== '2023' || meta0.exam || meta0.year) {
    fail('article_id 解析 ' + JSON.stringify([meta2, meta1, meta0]));
  } else pass('年份/科目解析：2020 英二 · 2023 英一 · 无来源归空');

  const cases = [
    ['exam=英语一', { exam: '英语一' }, 2],
    ['year=2020', { year: '2020' }, 1],
    ['article=2020_text1', { article: '2020_text1' }, 1],
    ['kind=phrase', { kind: 'phrase' }, 2],
    ['kind=word', { kind: 'word' }, 3],
    ['q=allocate', { q: 'allocate' }, 1],
    ['q=利用', { q: '利用' }, 1]
  ];
  for (const [label, f, expect] of cases) {
    window.clearFilters();
    for (const [k, v] of Object.entries(f)) window.onFilterChange(k, v);
    const got = window.filterRows(dbRows()).length;
    if (got !== expect) fail(`${label}: ${got} != ${expect}`);
    else pass(`${label} → ${got} 条`);
  }
  window.clearFilters();

  window.onFilterChange('exam', '英语一');
  await wait(80);
  const cards = d.querySelectorAll('.item-card').length;
  const cnt = d.getElementById('vocabCount').textContent;
  const artSel = [...d.querySelectorAll('#vocabFilter select')][2];
  const artOpts = [...artSel.options].map(o => o.value).filter(Boolean);
  if (cards !== 2 || !/从 5 条筛出/.test(cnt)) fail(`英二→英一筛选后 ${cards} 张 / ${cnt}`);
  else pass(`联动筛选后 2 张卡片，计数「${cnt}」`);
  if (artOpts.length !== 1 || artOpts[0] !== 'en1_2023_text1') fail('文章下拉未按科目收窄: ' + JSON.stringify(artOpts));
  else pass('文章下拉随科目收窄为 1 篇（en1_2023_text1）');

  const srcSpan = [...d.querySelectorAll('.ic-src')].map(s => s.textContent);
  if (!srcSpan.length || !srcSpan[0].includes('2023')) fail('卡片未显示来源文章: ' + JSON.stringify(srcSpan));
  else pass('卡片显示来源：' + srcSpan[0]);

  window.exportDeckTxt();
  if (!/筛选/.test(window._download || '') || !/筛选结果/.test(window._toast || '')) {
    fail('导出非筛选结果: ' + window._download + ' / ' + window._toast);
  } else pass('导出只含筛选结果：' + window._download);

  window.clearFilters();
  await wait(80);
  if (d.querySelectorAll('.item-card').length !== rows.length) fail('清除筛选未恢复全部');
  else pass('清除筛选恢复全部 ' + rows.length + ' 条');

  console.log(ok ? '\nALL PASS' : '\nHAS FAILURE');
  process.exit(ok ? 0 : 1);
})();
