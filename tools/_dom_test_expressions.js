/* 词句练习页真实 DOM 验证：jsdom 加载 HTML + 执行 common.js/expressions.js，mock fetch 用真实数据。 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');

const PWA = path.join(__dirname, '..', 'pwa');
const html = fs.readFileSync(path.join(PWA, 'expressions.html'), 'utf8');
const data = fs.readFileSync(path.join(PWA, 'data/expressions.json'), 'utf8');
const commonJs = fs.readFileSync(path.join(PWA, 'js/common.js'), 'utf8');
const exJs = fs.readFileSync(path.join(PWA, 'js/expressions.js'), 'utf8');

let ok = true;
const fail = m => { ok = false; console.log('FAIL ' + m); };
const pass = m => console.log('OK   ' + m);
const wait = ms => new Promise(r => setTimeout(r, ms));
const click = el => el.dispatchEvent(new win.MouseEvent('click', { bubbles: true }));

const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'http://localhost/expressions.html', pretendToBeVisual: true });
const win = dom.window;
const d = win.document;
d.querySelector('.navbar').dataset.collapsed = '0';
win.fetch = url => {
  const body = url === 'data/expressions.json' ? data : null;
  return Promise.resolve({ ok: body !== null, status: body !== null ? 200 : 404, json: () => Promise.resolve(JSON.parse(body || '{}')) });
};
// jsdom 无 clipboard：捕获 execCommand，确认复制动作被触发
let copied = false;
win.document.execCommand = cmd => { if (cmd === 'copy') copied = true; return true; };
try { win.eval(commonJs); win.eval(exJs); } catch (e) { fail('脚本执行异常: ' + e.message + '\n' + e.stack); }

(async () => {
  await wait(200);
  const src = JSON.parse(data);
  const d3 = win.EX_DATA();
  if (!d3) { fail('数据未加载'); done(); return; }

  // 1. 数据规模与结构
  if (src.meta.topics !== 11 || src.meta.entries !== 363 || src.meta.exercises !== 33
      || src.meta.customTopics !== undefined || src.meta.customEntries !== 246) fail('数据规模 ' + JSON.stringify(src.meta));
  else pass('数据 11 主题 / 363 词句（已归类 246）/ 33 仿写题');
  if (!/11 个主题 · 363 条词句（含自有 246）/.test(d.getElementById('exSubtitle').textContent)) fail('页头统计未随数据更新: ' + d.getElementById('exSubtitle').textContent);
  else pass('页头统计由数据驱动');
  if (d.querySelectorAll('#exTopic option').length !== 12 || d.querySelectorAll('#prLevel option').length !== 4) fail('下拉选项数异常');
  else pass('主题下拉 12 项 / 类型下拉 4 项');
  if ([...d.querySelectorAll('#exTopic option')].some(o => /^m[123]$/.test(o.value))) fail('仍存在单独的自有主题');
  else pass('自有句未单开分类');

  // 2. 词句渲染与筛选
  let rows = d.querySelectorAll('#exList .ex-item');
  if (rows.length !== 363) fail('词句渲染 ' + rows.length + ' 条'); else pass('词句渲染 363 条');
  // 自有主题：字段齐全、无占位符例句时留空但不报错
  const mine = [...d.querySelectorAll('#exList .ex-item')].filter(li => /大作文模板|小作文模板|押题范文/.test(li.textContent));
  if (mine.length !== 246) fail('自有主题渲染 ' + mine.length + ' 条（应 246）'); else pass('自有模板/范文句渲染 246 条');
  const noEx = mine.find(li => !li.querySelector('.ex-eg').textContent.trim());
  if (!noEx) fail('无例句条目未保留空位'); else pass('无例句条目正常渲染空位');
  d.getElementById('exTopic').value = '3';
  d.getElementById('exTopic').dispatchEvent(new win.Event('change', { bubbles: true }));
  rows = d.querySelectorAll('#exList .ex-item');
  if (rows.length !== 27) fail('主题 3 筛出 ' + rows.length + ' 条（应 27）'); else pass('主题筛选：健康生活 27 条（含归类自有句）');
  d.getElementById('exClear').dispatchEvent(new win.MouseEvent('click', { bubbles: true }));
  d.getElementById('exTopic').value = '10';
  d.getElementById('exTopic').dispatchEvent(new win.Event('change', { bubbles: true }));
  const t10 = [...d.querySelectorAll('#exList .ex-item')];
  if (t10.length !== 27 || !t10.some(li => /大作文模板/.test(li.textContent))) fail('图表主题归类异常: ' + t10.length);
  else pass('图表主题 27 条（含大作文模板句）');
  d.getElementById('exClear').dispatchEvent(new win.MouseEvent('click', { bubbles: true }));
  // 自有句必须落在全部 11 个主题，不能只堆在某一类
  const perTopic = src.topics.map(t => t.entries.filter(e => /^(大作文模板|小作文模板|押题范文)/.test(e.role)).length);
  if (perTopic.some(n => !n)) fail('有主题未分到自有句: ' + perTopic.join(','));
  else pass('自有句覆盖全部 11 主题: ' + perTopic.join('/'));
  d.getElementById('exSearch').value = 'sleep';
  d.getElementById('exSearch').dispatchEvent(new win.Event('input', { bubbles: true }));
  rows = d.querySelectorAll('#exList .ex-item');
  if (rows.length < 1 || rows.length >= 363) fail('搜索 sleep 筛出 ' + rows.length + ' 条');
  else pass('搜索生效：' + rows.length + ' 条');
  d.getElementById('exClear').dispatchEvent(new win.MouseEvent('click', { bubbles: true }));

  // 3. 复制 / 收藏（收藏持久化 + 只看收藏）
  const first = d.querySelector('#exList .ex-item');
  click(first.querySelector('button[data-act="copy"]'));
  if (!copied) fail('复制按钮未触发'); else pass('复制按钮触发剪贴板');
  click(first.querySelector('button[data-act="fav"]'));
  const favCount = JSON.parse(win.localStorage.getItem('ex_fav_v1') || '[]').length;
  if (favCount !== 1) fail('收藏未持久化: ' + favCount); else pass('收藏写入 localStorage');
  d.getElementById('exFavOnly').checked = true;
  d.getElementById('exFavOnly').dispatchEvent(new win.Event('change', { bubbles: true }));
  if (d.querySelectorAll('#exList .ex-item').length !== 1) fail('只看收藏筛选失败'); else pass('只看收藏：1 条');
  d.getElementById('exClear').dispatchEvent(new win.MouseEvent('click', { bubbles: true }));

  // 4. 仿写练习：题数 / 切题 / 草稿留存 / 参考写法
  win.exSwitchTab('practice');
  if (d.getElementById('exPractice').hidden || !d.getElementById('exLibrary').hidden) fail('标签切换失败');
  else pass('标签切换：句子仿写');
  if (!d.getElementById('prCount').textContent.includes('33')) fail('仿写题数 ' + d.getElementById('prCount').textContent);
  else pass('仿写题 33 道');
  const card = d.querySelector('#prCard .ex-pr');
  if (!card || !card.querySelector('.ex-ref-row') || !card.querySelector('.ex-checks li')) fail('仿写卡片字段不全');
  else pass('仿写卡片：任务/句式/范句/参考/自查齐全');
  const firstId = card.dataset.id;
  const ta = d.getElementById('prAnswer');
  ta.value = 'My own answer.';
  ta.dispatchEvent(new win.Event('input', { bubbles: true }));
  click(d.getElementById('prNext'));
  if (win.localStorage.getItem('ex_pr_v1:' + firstId) !== 'My own answer.') fail('草稿未保存');
  else pass('回写草稿按题号保存');
  click(d.getElementById('prPrev'));
  if (d.getElementById('prAnswer').value !== 'My own answer.') fail('草稿未恢复'); else pass('切回题目恢复草稿');
  d.getElementById('prTopic').value = '3';
  d.getElementById('prTopic').dispatchEvent(new win.Event('change', { bubbles: true }));
  if (!d.getElementById('prCount').textContent.includes('3')) fail('仿写主题筛选失败: ' + d.getElementById('prCount').textContent);
  else pass('仿写主题筛选：3 道');

  // 5. 顶栏入口覆盖率
  const pages = fs.readdirSync(PWA).filter(f =>
    f.endsWith('.html') && fs.readFileSync(path.join(PWA, f), 'utf8').includes('<div class="nav-links">'));
  const missing = pages.filter(f => !fs.readFileSync(path.join(PWA, f), 'utf8').includes('href="expressions.html"'));
  if (missing.length) fail('顶栏缺入口: ' + missing.join(',')); else pass(pages.length + ' 个页面均有「词句练习」入口');

  done();
})();

function done() { console.log(ok ? 'ALL PASS' : 'HAS FAILURE'); process.exit(ok ? 0 : 1); }
