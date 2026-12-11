/* 小作文 {{topic}} 点选替换回归（2026-12-02）
   守：点芯片弹选词卡且不触发点句翻译/查词；选词后英文句与中文段译都嵌入；
   复制整封带填好的词；自定义/恢复占位符；高亮按主题词分桶不串位。 */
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
const d = window.document;
window.fetch = url => {
  const body = url.indexOf('small_writing.json') >= 0 ? swjson
    : (url.indexOf('writing_words.json') >= 0 ? wordsjson : null);
  return Promise.resolve({ ok: body !== null, status: body !== null ? 200 : 404, json: () => Promise.resolve(JSON.parse(body || '{}')) });
};
let copied = '';
Object.defineProperty(window.navigator, 'clipboard', {
  configurable: true,
  value: { writeText: t => { copied = t; return Promise.resolve(); } }
});
try { window.eval(fs.readFileSync(path.join(PWA, 'js/common.js'), 'utf8')); } catch (e) {}
try { window.eval(fs.readFileSync(path.join(PWA, 'js/kwpop.js'), 'utf8')); } catch (e) {}
try { window.eval(fs.readFileSync(path.join(PWA, 'js/smallwriting.js'), 'utf8')); } catch (e) { fail('脚本执行异常: ' + e.message); }
const wait = ms => new Promise(r => setTimeout(r, ms));
const click = el => el.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));

(async () => {
  await wait(300);

  // 1. 正文 topic 芯片可点，普通占位符仍是老芯片
  const chips = [...d.querySelectorAll('#swLetter .sw-topic-ph')];
  const plain = [...d.querySelectorAll('#swLetter .sw-ph:not(.sw-topic-ph)')];
  if (!chips.length) fail('整信正文没有 {{topic}} 芯片');
  else pass('整信正文 {{topic}} 芯片 ' + chips.length + ' 个');
  if (!plain.length || plain.some(x => x.classList.contains('sw-topic-ph'))) fail('普通占位符被误做成 topic 芯片');
  else pass('其它占位符保持普通芯片 ' + plain.length + ' 个');

  // 2. 点芯片弹卡，但不触发点句翻译（.sw-ls-cn 开合状态不变）/查词卡
  const chip = chips[0];
  const sent = chip.closest('.sw-ls');
  const cn = d.querySelector('.sw-ls-cn[data-for="' + sent.dataset.i + '"]');
  const cnHiddenBefore = cn ? cn.hidden : null;
  click(chip);
  const pop = d.querySelector('.sw-topic-pop');
  if (!pop) fail('点 topic 芯片未弹选词卡');
  else pass('点 topic 芯片弹出选词卡');
  if (cn && cn.hidden !== cnHiddenBefore) fail('点 topic 芯片误触发了点句翻译');
  else pass('点 topic 芯片不触发点句翻译');
  if (d.querySelector('.kw-pop')) fail('点 topic 芯片误触发查词卡');
  else pass('点 topic 芯片不触发查词卡');

  // 3. 候选词来自 lettertopic 组（42 条，按 sub 分块）
  await wait(60);
  const items = [...pop.querySelectorAll('.swt-item')];
  const grp = [...pop.querySelectorAll('.swt-grp')];
  if (items.length !== 42 || grp.length !== 5) fail(`候选词 ${items.length} 条 / ${grp.length} 组（应 42 / 5）`);
  else pass('候选词 42 条 · 5 个题材分块');
  let first = items.find(x => x.dataset.en === 'the charity sale');
  if (!first) fail('缺 the charity sale 候选');
  const search = pop.querySelector('.swt-search');
  search.value = '义卖';
  search.dispatchEvent(new window.Event('input', { bubbles: true }));
  if (pop.querySelectorAll('.swt-item').length !== 1) fail('中文搜索未过滤到 1 条');
  else pass('搜索「义卖」过滤到 1 条');

  // 4. 点选候选 → 整页嵌入：英文句填英文、中文段译填中文
  search.value = '';
  search.dispatchEvent(new window.Event('input', { bubbles: true }));
  first = [...pop.querySelectorAll('.swt-item')].find(x => x.dataset.en === 'the charity sale');
  click(first);
  await wait(60);
  if (d.querySelector('.sw-topic-pop')) fail('选中后选词卡未关闭');
  const filled = [...d.querySelectorAll('#swLetter .sw-topic-ph.is-filled')];
  if (!filled.length || filled.some(x => /\{\{topic\}\}/.test(x.textContent))) fail('选中后正文未嵌入主题词');
  else pass('整信 ' + filled.length + ' 处 topic 已嵌入 the charity sale');
  const enText = d.querySelector('#swLetter .sw-para-body').textContent;
  const cnText = [...d.querySelectorAll('#swLetter .sw-para-cn')].map(x => x.textContent).join(' ');
  if (enText.indexOf('the charity sale') < 0) fail('英文正文没出现英文主题词');
  else pass('英文正文出现 the charity sale');
  if (cnText.indexOf('义卖活动') < 0) fail('中文段译没出现中文主题词');
  else pass('中文段译出现「义卖活动」');
  const btn = d.getElementById('swTopicBtn');
  if (!btn || btn.textContent.indexOf('the charity sale') < 0) fail('顶部按钮未同步当前主题词');
  else pass('顶部按钮同步当前主题词');

  // 5. 复制整封带填好的词
  click(d.getElementById('swCopyLetter'));
  await wait(20);
  if (copied.indexOf('the charity sale') < 0 || copied.indexOf('{{topic}}') >= 0) fail('复制整封未替换 topic');
  else pass('复制整封带填好的词，无残留 {{topic}}');

  // 6. 高亮分桶：模板态与填词态各存各的，切回模板老高亮还在
  const keys = Object.keys(window.localStorage).filter(k => k.indexOf('sw_mk_v1') === 0);
  if (!keys.some(k => k.indexOf('_t_') > 0)) fail('填词态未使用独立高亮桶');
  else pass('填词态高亮独立分桶（模板态老数据不动）');

  // 7. 自己写 + 恢复占位符
  click(d.getElementById('swTopicBtn'));
  await wait(40);
  const customEn = d.querySelector('.swt-en');
  customEn.value = 'the robotics club';
  d.querySelector('.swt-cn').value = '机器人社团';
  click(d.querySelector('.swt-apply'));
  await wait(40);
  if (!d.querySelector('#swLetter .sw-para-body').textContent.includes('the robotics club')) fail('自定义英文主题词未嵌入');
  else pass('自定义主题词可嵌入');
  click(d.getElementById('swTopicBtn'));
  await wait(30);
  click(d.querySelector('.swt-clear'));
  await wait(40);
  // 2026-12-11 逐信话题后，「恢复」回到当前信型默认词而非全局 charity sale，也不是空槽
  const curDef = JSON.parse(swjson).letters.intro.topic_def.en;
  if (![...d.querySelectorAll('#swLetter .sw-topic-ph')].some(x => x.textContent === curDef)) fail('恢复后未回到本型默认词 ' + curDef);
  else pass('一键恢复本型默认词 ' + curDef);

  console.log(ok ? '\nALL PASS' : '\nSOME FAILED');
  process.exit(ok ? 0 : 1);
})();
