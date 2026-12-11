/* 真实 DOM 验证 recite 页：用 jsdom 加载 HTML + 执行 recite.js，mock fetch 提供真实数据。 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');

const PWA = path.join(__dirname, '..', 'pwa');
const html = fs.readFileSync(path.join(PWA, 'recite.html'), 'utf8');
const words = fs.readFileSync(path.join(PWA, 'data/writing_words.json'), 'utf8');
const swaps = fs.readFileSync(path.join(PWA, 'data/word_swaps.json'), 'utf8');
const dict = fs.readFileSync(path.join(PWA, 'data/dict.json'), 'utf8');
const wn = fs.readFileSync(path.join(PWA, 'data/wordnotes.json'), 'utf8');

let ok = true;
const fail = m => { ok = false; console.log('FAIL ' + m); };
const pass = m => console.log('OK   ' + m);

const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'http://localhost/recite.html', pretendToBeVisual: true });
const { window } = dom;
// mock fetch：按 URL 返回真实数据
window.fetch = url => {
  let body = null;
  if (url === 'data/writing_words.json') body = words;
  else if (url === 'data/word_swaps.json') body = swaps;
  else if (url === 'data/dict.json') body = dict;
  else if (url === 'data/wordnotes.json') body = wn;
  else if (url === 'data/writing_senses.json') body = JSON.stringify({ words: {} });
  return Promise.resolve({ ok: body !== null, status: body !== null ? 200 : 404, json: () => Promise.resolve(JSON.parse(body || '{}')) });
};
// dataset.collapsed 等
window.document.querySelector('.navbar').dataset.collapsed = '0';

const js = fs.readFileSync(path.join(PWA, 'js/recite.js'), 'utf8');
const dictJs = fs.readFileSync(path.join(PWA, 'js/dict.js'), 'utf8');
try {
  window.eval(dictJs);
  window.eval(js);
} catch (e) {
  fail('脚本执行异常: ' + e.message + '\n' + e.stack);
}

const d = window.document;
function wait(ms) { return new Promise(r => setTimeout(r, ms)); }

(async () => {
  await wait(200); // 等 async rcInit 完成
  // 1. 词条渲染
  const rows = d.querySelectorAll('.rcw-row');
  const expect = JSON.parse(words).groups.reduce((s, g) => s + g.items.length, 0);
  if (rows.length !== expect) fail(`词条渲染数 ${rows.length} != ${expect}`);
  else pass(`词条渲染 ${rows.length} 条`);
  // 2. 分区
  const groups = JSON.parse(words).groups;
  const secs = d.querySelectorAll('.rc-wg');
  if (secs.length !== groups.length) fail('分区数 ' + secs.length + ' != ' + groups.length); else pass('分区 ' + groups.length + ' 个');
  // 3. 目录链接与锚点对应（左侧 wr-toc）
  const links = [...d.querySelectorAll('#rcTocList a[data-t]')];
  if (links.length !== groups.length + 1) fail('目录链接数 ' + links.length + ' != ' + (groups.length + 1));
  else {
    const bad = links.filter(a => !d.getElementById(a.dataset.t));
    if (bad.length) fail('目录锚点失效 ' + bad.length);
    else if (links[0].dataset.t !== 'rcSwaps') fail('目录首项不是用词替换表');
    else pass('目录 ' + links.length + ' 链接均指向有效分区（含顶部替换表）');
  }
  // 3b. 顶部用词替换表：六类折叠、54 组 145 方案、短语可点、无频次、无裸槽位
  const swData = JSON.parse(swaps);
  const swCats = d.querySelectorAll('#rcSwaps .rc-sw-cat');
  const swGroups = d.querySelectorAll('#rcSwaps tr.rc-sw-g');
  const swPlans = d.querySelectorAll('#rcSwaps .rc-sw-ph');
  if (swCats.length !== swData.meta.categories * 2 || swGroups.length !== swData.meta.groups || swPlans.length !== swData.meta.plans * 2)
    fail(`替换表渲染 ${swCats.length} 类 / ${swGroups.length} 组 / ${swPlans.length} 短语（应 ${swData.meta.categories * 2}/${swData.meta.groups}/${swData.meta.plans * 2}）`);
  else pass(`前置速查表 ${swData.meta.categories} 类 + 后置例句明细 ${swData.meta.categories} 类，各 ${swPlans.length / 2} 短语`);
  if (!d.querySelector('#rcSwaps .rc-sw-cat[open]') || !d.querySelector('#rcSwaps .rc-sw-detail .rc-sw-cat[open]'))
    fail('两块折叠默认无展开项');
  else pass('两块六类折叠均默认展开首类');
  if (d.querySelector('#rcSwaps .rc-sw-tbl .rc-sw-eg')) fail('速查表误带例句');
  else pass('前置速查表无例句列');
  const dg = d.querySelectorAll('#rcSwaps .rc-sw-detail .rc-sw-g');
  const de = d.querySelectorAll('#rcSwaps .rc-sw-detail .rc-sw-eg');
  if (dg.length !== swData.meta.groups || de.length !== swData.meta.plans)
    fail(`例句明细 ${dg.length} 组 / ${de.length} 条例句（应 ${swData.meta.groups}/${swData.meta.plans}）`);
  else pass(`例句明细 ${dg.length} 组 / ${de.length} 条例句`);
  const chips = d.querySelectorAll('#rcSwaps .rc-sw-ph.word[data-w][data-ph="1"]');
  if (chips.length !== swData.meta.plans * 2) fail('替换短语可点数 ' + chips.length);
  else pass('替换短语速查表+明细各 ' + swData.meta.plans + ' 条均可点查词');
  const badKey = [...chips].filter(x => /\bsb\b|\bsth\b/.test(x.dataset.w));
  if (badKey.length) fail('替换短语 key 残留 sb/sth: ' + badKey[0].dataset.w);
  else pass('替换短语 key 已把 sb/sth 展开为 someone/something');
  const rawSlot = [...chips].filter(x => /\{\{|\}\}/.test(x.textContent));
  if (rawSlot.length) fail('替换短语含裸槽位');
  else pass('替换短语无裸槽位');
  const freq = d.querySelectorAll('#rcSwaps .rc-sw-freq');
  if (freq.length) fail('仍显示频次标记 ' + freq.length);
  else pass('不显示频次');
  const egWords = d.querySelectorAll('#rcSwaps .rc-sw-detail .rc-sw-eg .word[data-w]');
  if (!egWords.length || egWords.length < swData.meta.plans * 3) fail('例句可点实词过少: ' + egWords.length);
  else pass('例句可点实词 ' + egWords.length + ' 个');
  // 例句数据本身：全部用替换方案，不残留被替换的原词
  const banned = {
    suggest: ['suggest'], support: ['support'], understand: ['understand'],
    give: ['gives', 'gave'], expect: ['expect'], highlight: ['highlights'],
    require: ['requires', 'required'], different: ['different options'], widely: ['widely'],
  };
  let badEg = [];
  swData.categories.forEach(c => c.groups.forEach(g => (g.plans || []).forEach(p => {
    (banned[g.id] || []).forEach(w => {
      if (new RegExp('\\b' + w + '\\b', 'i').test(p.eg)) badEg.push(g.id + ': ' + p.eg);
    });
    if (!p.eg || !p.egCn) badEg.push(g.id + ': 例句/译文缺失');
  })));
  if (badEg.length) fail('例句残留原词或缺字段: ' + badEg.slice(0, 3).join(' | '));
  else pass('全部 ' + swData.meta.plans + ' 条例句用替换方案且中英齐全');
  // 4. 英文词条可点（人名地名组除外，专名无词典释义）
  const parsed = JSON.parse(words);
  const nameN = parsed.groups.find(g => g.id === 'name').items.length;
  const ws = d.querySelectorAll('.rcw.word[data-w][data-ph="1"]');
  const expectClick = expect - nameN;
  if (ws.length !== expectClick) fail(`可点词条 ${ws.length} != ${expectClick}`); else pass(`可点词条 ${ws.length} 条（专名 ${nameN} 条不可点）`);
  // 括号注释已从 key 去掉（显示保留）
  const ai = [...ws].find(x => x.textContent.includes('artificial intelligence'));
  if (ai && /\(/.test(ai.dataset.w)) fail('词组 key 仍含括号'); else pass('词组 key 已去括号注释');
  // 4a. 六大方面词库置顶：六大方面块 + 132 条 + 21 小类 tag + 无分号
  const firstSec = d.querySelector('.rc-wg');
  const sdData = parsed.groups[0];
  const sd = firstSec && firstSec.id === 'rcG_sixdomains' ? firstSec : null;
  if (!sd || sdData.id !== 'sixdomains') fail('六大方面词库未置顶: ' + (firstSec && firstSec.id));
  else pass('六大方面词库置顶 (' + sdData.name + ')');
  const sdBlocks = sd ? [...sd.querySelectorAll('.rc-hw-block')] : [];
  const sdRows = sd ? sd.querySelectorAll('.rcw-row') : [];
  if (sdBlocks.length !== 6 || sdData.blocks.length !== 6) fail('六大方面分块数 ' + sdBlocks.length);
  else pass('六大方面分 6 块');
  if (sdRows.length !== 132 || sdData.items.length !== 132) fail('六大方面词条数 ' + sdRows.length);
  else pass('六大方面 132 条全渲染');
  const sdEmpty = sdBlocks.find(b => !b.querySelector('.rcw-row'));
  if (sdEmpty) fail('六大方面存在空块: ' + sdEmpty.querySelector('.rc-hw-title').textContent);
  else pass('六大方面无空块');
  const sdTags = sd ? [...sd.querySelectorAll('.rcw-row .rcw-tag')].map(x => x.textContent) : [];
  if (sdTags.length !== 132 || new Set(sdTags).size !== 21) fail('六大方面小类 tag 数 ' + sdTags.length + '/' + new Set(sdTags).size);
  else pass('六大方面 21 小类 tag 齐全');
  if (sd && /；/.test(sd.textContent)) fail('六大方面残留分号');
  else pass('六大方面无分号');
  // 4b. 押题话题分块渲染：5 块题材 + 高频词 chips + 26 题行不丢 + 紧跟主题词组
  const t26 = d.getElementById('rcG_topics26');
  const t26secs = [...d.querySelectorAll('.rc-wg')].map(s => s.id);
  const topicIdx = t26secs.indexOf('rcG_topic');
  if (topicIdx < 0 || t26secs[topicIdx + 1] !== 'rcG_topics26') fail('topics26 未紧跟主题词组: ' + t26secs.slice(0, 4));
  else pass('topics26 紧跟主题词组');
  const blocks = t26 ? [...t26.querySelectorAll('.rc-hw-block')] : [];
  if (blocks.length !== 5) fail('押题分块数 ' + blocks.length + ' != 5');
  else pass('押题话题分 5 块');
  const t26rows = t26 ? t26.querySelectorAll('.rcw-row').length : 0;
  if (t26rows !== 26) fail('押题 26 题行 ' + t26rows);
  else pass('押题 26 题行全渲染');
  const hws = t26 ? t26.querySelectorAll('.rc-hw.word[data-w]') : [];
  if (!hws.length || hws.length !== (parsed.groups.find(g => g.id === 'topics26').blocks || []).reduce((s, b) => s + b.words.length, 0))
    fail('分块高频词 chips 数不符 ' + hws.length);
  else pass('分块高频词 ' + hws.length + ' 个均可点查词');
  // 4c. 主题词组也分块（4 块、无空块、词条总数不丢）
  const topicG = d.getElementById('rcG_topic');
  const topicBlocks = topicG ? [...topicG.querySelectorAll('.rc-hw-block')] : [];
  const topicData = parsed.groups.find(g => g.id === 'topic');
  if (topicBlocks.length !== (topicData.blocks || []).length) fail('主题词分块数 ' + topicBlocks.length + ' != ' + (topicData.blocks || []).length);
  else pass('主题词分 ' + topicBlocks.length + ' 块');
  const emptyBlock = topicBlocks.find(b => b.querySelectorAll('.rcw-row').length === 0);
  if (emptyBlock) fail('主题词存在空块: ' + emptyBlock.querySelector('.rc-hw-title').textContent);
  else pass('主题词无空块');
  const topicRows = topicG ? topicG.querySelectorAll('.rcw-row').length : 0;
  if (topicRows !== topicData.items.length) fail('主题词行 ' + topicRows + ' != ' + topicData.items.length);
  else pass('主题词 ' + topicRows + ' 条全渲染');
  // 4d. 连接词组只收骨架真词：on balance 在、to begin with/admittedly 不在
  const linkG = d.getElementById('rcG_link');
  const linkText = linkG ? linkG.textContent : '';
  if (!/on balance/i.test(linkText)) fail('连接词缺 On balance（骨架立场句）');
  else pass('连接词含骨架立场句 On balance');
  if (!/Primary among these is/i.test(linkText) || !/Equally important/i.test(linkText) || !/A further driver is/i.test(linkText))
    fail('连接词缺第二段机制句引入语');
  else pass('连接词含三条机制句引入语');
  if (/to begin with|admittedly|therefore/i.test(linkText)) fail('连接词混入非骨架词');
  else pass('连接词无骨架外词');
  // 5. 左侧目录 wrapper + 折叠按钮 + 竖条抽屉 tab
  const toc = d.getElementById('rcToc');
  const tocList = d.getElementById('rcTocList');
  const foldBtn = d.getElementById('rcTocFold');
  const tab = d.getElementById('rcTocTab');
  const mask = d.getElementById('rcTocMask');
  if (!toc || !tocList || !foldBtn || !tab || !mask) fail('左侧目录骨架缺失');
  else pass('左侧目录骨架完整');
  if (!/wr-toc/.test(toc.className)) fail('目录未复用 wr-toc 样式类');
  else if (foldBtn.textContent.trim() !== '‹ 收起') fail('收起按钮文案: ' + foldBtn.textContent.trim());
  else pass('目录复用大作文样式 + 收起按钮正确');
  // 6. 无旧内容
  if (d.getElementById('rcBig') || d.getElementById('rcSmall')) fail('旧视图容器残留');
  else pass('无旧速记视图');

  console.log(ok ? '\nDOM ALL PASS' : '\nDOM HAS FAILURES');
  process.exit(ok ? 0 : 1);
})();
