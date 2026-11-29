/* 真实 DOM 验证词组一键记录：jsdom 加载 article.html + 词组词典桩，跑词组区按钮/单条加入/批量加入。 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');

const PWA = path.join(__dirname, '..', 'pwa');
const html = fs.readFileSync(path.join(PWA, 'article.html'), 'utf8');
// init() 会真实 fetch 文章；本测试只验词组区逻辑，去掉末尾自启动
const src = fs.readFileSync(path.join(PWA, 'js/article.js'), 'utf8').replace(/\ninit\(\);\s*$/, '\n');

let ok = true;
const fail = m => { ok = false; console.log('FAIL ' + m); };
const pass = m => console.log('OK   ' + m);
const wait = ms => new Promise(r => setTimeout(r, ms));

const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'http://localhost/article.html?id=2020_text1', pretendToBeVisual: true });
const { window } = dom;
const d = window.document;

const art = {
  id: '2020_text1', type: 'text1', questions: [],
  sentences: [
    { id: 's1', en: 'The policy can take advantage of new technology and play a key role in public life.', cn: '该政策利用新技术并在公共生活中发挥关键作用。' },
    { id: 's2', en: 'In the long run, this approach will bear fruit.', cn: '从长远看，这一办法会见效。' }
  ]
};
const PHRASES = {
  'take advantage of': '利用', 'play a key role': '发挥关键作用', 'in the long run': '从长远看'
};
window.esc = s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
window.toast = m => { window._toast = m; };
window.confirmAsync = async () => true;
window.deckName = () => '我的生词本';
window.getVocabTarget = () => 'default';
window.addVocab = async (...args) => { window._added = args; };
window.dbDelete = async (store, key) => { window._deleted = key; };
window.addWordsBulk = async (items, deck) => { window._bulk = { items, deck }; return items.length; };
window.phraseLookup = key => PHRASES[String(key || '').toLowerCase()] || null;
window.maxPhraseWords = () => 3;
window.phraseCandidates = first => Object.keys(PHRASES)
  .filter(k => k.split(' ')[0] === first)
  .sort((a, b) => b.split(' ').length - a.split(' ').length)
  .map(k => ({ tokens: k.split(' '), key: k, meaning: PHRASES[k] }));
window.phraseTokenEq = (tok, word) => tok.low === word;
window.dictLookup = () => null;

try {
  window.eval(src + `
article = ${JSON.stringify(art)};
vocabSet = new Set(['play a key role']);
window.__vocab = () => [...vocabSet];
window.__resetVocab = () => { vocabSet = new Set(); };
`);
} catch (e) { fail('article.js 执行异常: ' + e.message + '\n' + e.stack); }

(async () => {
  await wait(30);
  const rows = window.collectArticlePhrases();
  const keys = rows.map(r => r.key);
  if (keys.length !== 3 || !keys.includes('take advantage of') || !keys.includes('in the long run')) {
    fail('词组扫描异常: ' + JSON.stringify(keys));
  } else pass('本篇词组扫描出 3 条：' + keys.join(' / '));

  d.getElementById('readPane').innerHTML = '<div id="phraseZone">' + window.buildPhraseZoneHtml(rows) + '</div>';
  const btns = [...d.querySelectorAll('#readPane .pz-add[data-w]')];
  const allBtn = d.querySelector('#readPane .pz-add-all');
  if (btns.length !== 3 || !allBtn) fail(`词组区按钮：单条 ${btns.length} / 整体 ${!!allBtn}`);
  else pass('词组区每条带加入按钮 + 标题带「一键记录本篇词组」');
  const pre = btns.filter(b => b.classList.contains('added')).map(b => b.getAttribute('data-w'));
  if (pre.length !== 1 || pre[0] !== 'play a key role') fail('已收词按钮初始态: ' + JSON.stringify(pre));
  else pass('已在生词本的词组显示「已收 ✓」');

  const one = btns.find(b => b.getAttribute('data-w') === 'take advantage of');
  await window.onPhraseZoneAdd(one);
  const a = window._added || [];
  if (a[0] !== 'take advantage of' || a[1] !== '利用' || a[3] !== 's1' || a[4] !== '2020_text1' ||
      !/take advantage of/.test(a[5] || '') || !/利用/.test(a[6] || '')) {
    fail('单条加入落库参数: ' + JSON.stringify(a));
  } else pass('单条加入带词组释义 / 句 id / 文章 id / 中英例句');
  if (!window.__vocab().includes('take advantage of') || !/已收/.test(one.textContent)) fail('单条加入后按钮未同步');
  else pass('单条加入后按钮即时变「已收 ✓」');

  const gone = btns.find(b => b.getAttribute('data-w') === 'play a key role');
  await window.onPhraseZoneAdd(gone);
  if (window._deleted !== 'play a key role' || !/\+ 生词/.test(gone.textContent)) fail('移出生词本异常: ' + window._deleted);
  else pass('再点已收词组可移出生词本并恢复文字');

  window.__resetVocab();
  await window.recordArticlePhrases();
  const bulk = window._bulk || { items: [], deck: '' };
  const bad = bulk.items.filter(x => x.word !== x.word.trim() || !x.meaning || !x.article_id || !x.sentence_id || !x.example_en);
  if (bulk.items.length !== 3 || bad.length || bulk.deck !== 'default') {
    fail('批量记录参数: ' + JSON.stringify(bulk).slice(0, 400));
  } else pass(`一键记录 3 个词组到「default」，来源/例句齐全`);
  const allOn = [...d.querySelectorAll('#readPane .pz-add[data-w]')].every(b => /已收/.test(b.textContent));
  if (!allOn || !/3 个词组/.test(window._toast || '')) fail('批量后按钮/toast 异常: ' + window._toast);
  else pass('批量后全部按钮同步，toast：' + window._toast);

  console.log(ok ? '\nALL PASS' : '\nHAS FAILURE');
  process.exit(ok ? 0 : 1);
})();
