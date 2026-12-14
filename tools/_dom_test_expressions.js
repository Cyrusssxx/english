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
  if (src.meta.topics !== 11 || src.meta.entries !== 372 || src.meta.exercises !== 33
      || src.meta.customTopics !== undefined || src.meta.customEntries !== 246 || src.meta.addedEntries !== 9) fail('数据规模 ' + JSON.stringify(src.meta));
  else pass('数据 11 主题 / 372 词句（自有 246 + 新增 9）/ 33 仿写题');
  if (!/11 个主题 · 372 条词句（含自有 246）（新增 9） · 33 道精编仿写 \+ 372 句范句仿写/.test(d.getElementById('exSubtitle').textContent)) fail('页头统计未随数据更新: ' + d.getElementById('exSubtitle').textContent);
  else pass('页头统计由数据驱动（含全量范句仿写）');
  if (d.querySelectorAll('#exTopic option').length !== 12 || d.querySelectorAll('#exSource option').length !== 6 || d.querySelectorAll('#prLevel option').length !== 5) fail('下拉选项数异常');
  else pass('主题下拉 12 项 / 来源下拉 6 项 / 类型下拉 5 项（含整句仿写）');
  if ([...d.querySelectorAll('#exTopic option')].some(o => /^m[123]$/.test(o.value))) fail('仍存在单独的自有主题');
  else pass('自有句未单开分类');

  // 2. 词句渲染与筛选
  let rows = d.querySelectorAll('#exList .ex-item');
  if (rows.length !== 372) fail('词句渲染 ' + rows.length + ' 条'); else pass('词句渲染 372 条');
  const noTrans = [...rows].filter(li => !li.querySelector('.ex-eg-zh') || !li.querySelector('.ex-eg').textContent.trim());
  if (noTrans.length) fail('缺小字译文/例句 ' + noTrans.length + ' 条'); else pass('所有词条均有整句 + 小字译文');
  const withSlot = [...rows].filter(li => /\{\{/.test(li.textContent));
  if (withSlot.length) fail('仍有槽位未填: ' + withSlot.length); else pass('槽位全部填成具体词');
  // 自有主题：字段齐全、无占位符例句时留空但不报错
  const mine = [...d.querySelectorAll('#exList .ex-item')].filter(li => /大作文模板|小作文模板|押题范文/.test(li.textContent));
  if (mine.length !== 246) fail('自有主题渲染 ' + mine.length + ' 条（应 246）'); else pass('自有模板/范文句渲染 246 条');
  d.getElementById('exTopic').value = '3';
  d.getElementById('exTopic').dispatchEvent(new win.Event('change', { bubbles: true }));
  rows = d.querySelectorAll('#exList .ex-item');
  if (rows.length !== 28) fail('主题 3 筛出 ' + rows.length + ' 条（应 28）'); else pass('主题筛选：健康生活 28 条（含归类自有句）');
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

  // 来源筛选（与收藏独立）
  const expectBySource = { site: 117, big_tpl: 100, small_tpl: 64, yati: 82, added: 9 };
  for (const [sid, n] of Object.entries(expectBySource)) {
    d.getElementById('exSource').value = sid;
    d.getElementById('exSource').dispatchEvent(new win.Event('change', { bubbles: true }));
    rows = [...d.querySelectorAll('#exList .ex-item')];
    if (rows.length !== n || rows.some(li => li.dataset.source !== sid)) {
      fail('来源筛选 ' + sid + ' 得 ' + rows.length + '（应 ' + n + '）');
    } else pass('来源筛选 ' + sid + '：' + n + ' 条');
  }
  d.getElementById('exTopic').value = '3';
  d.getElementById('exTopic').dispatchEvent(new win.Event('change', { bubbles: true }));
  rows = d.querySelectorAll('#exList .ex-item');
  if (rows.length !== 1 || !rows[0].textContent.includes('好处3')) fail('主题 + 来源组合筛选失败: ' + rows.length);
  else pass('主题 + 来源组合筛选：健康生活的后续新增 1 条');
  d.getElementById('exClear').dispatchEvent(new win.MouseEvent('click', { bubbles: true }));
  if (d.getElementById('exSource').value !== '' || d.querySelectorAll('#exList .ex-item').length !== 372) fail('清除搜索未重置来源');
  else pass('清除搜索重置来源筛选');

  d.getElementById('exSearch').value = 'sleep';
  d.getElementById('exSearch').dispatchEvent(new win.Event('input', { bubbles: true }));
  rows = d.querySelectorAll('#exList .ex-item');
  if (rows.length < 1 || rows.length >= 372) fail('搜索 sleep 筛出 ' + rows.length + ' 条');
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

  // 3a. 收藏导出/导入已统一到首页「导出备份」，本页不再有独立按钮
  if (d.getElementById('exExportFav') || d.getElementById('exImportFav') || d.getElementById('exFavFile')) {
      fail('词句练习页仍残留导出/导入按钮');
  } else pass('词句练习页无独立导出/导入按钮（统一走首页备份）');

  // 4. 仿写练习：全量题池 / 收藏筛选 / 切题 / 草稿留存 / 参考写法
  win.exSwitchTab('practice');
  if (d.getElementById('exPractice').hidden || !d.getElementById('exLibrary').hidden) fail('标签切换失败');
  else pass('标签切换：句子仿写');
  const pool = win.EX_PRACTICE_POOL();
  if (!pool || pool.length !== 405) fail('仿写题池 ' + (pool && pool.length) + ' 条（应 33 + 372 = 405）');
  else pass('仿写题池覆盖全部句子：33 精编 + 372 范句');
  if (!d.getElementById('prCount').textContent.includes('405')) fail('仿写题数 ' + d.getElementById('prCount').textContent);
  else pass('仿写默认题数 405 条');
  let card = d.querySelector('#prCard .ex-pr');
  if (!card || !card.querySelector('.ex-pr-task') || !card.querySelector('.ex-pr-pattern') ||
      !card.querySelector('.ex-ref-row') || !card.querySelector('.ex-checks li')) fail('仿写卡片字段不全');
  else pass('仿写卡片：任务/句式/范句/参考/自查齐全');
  if (!card.querySelector('button[data-act="prfav"]')) fail('仿写卡片缺收藏按钮');
  else pass('仿写卡片支持直接收藏');

  // 只看收藏：词库里收藏的那条范句要能直接在仿写里筛出
  const favKey = JSON.parse(win.localStorage.getItem('ex_fav_v1') || '[]')[0];
  const favEntry = src.topics.reduce((acc, t) => acc.concat(t.entries.map(e => ({ t, e }))), [])
    .find(o => o.e.en + '|' + o.e.zh === favKey);
  d.getElementById('prFavOnly').checked = true;
  d.getElementById('prFavOnly').dispatchEvent(new win.Event('change', { bubbles: true }));
  if (!favEntry) fail('找不到收藏对应的词句');
  else if (!d.getElementById('prCount').textContent.includes('1 条')) fail('仿写只看收藏题数异常: ' + d.getElementById('prCount').textContent);
  else if (d.querySelector('#prCard .ex-pr').dataset.id !== 'lib:' + favEntry.t.id + ':' + (favEntry.e._pid || 1)) fail('收藏筛选未定位到对应范句');
  else pass('仿写只看收藏：筛出词库收藏的范句');
  d.getElementById('prFavOnly').checked = false;
  d.getElementById('prFavOnly').dispatchEvent(new win.Event('change', { bubbles: true }));

  // 仿写卡片收藏可写回同一份收藏，取消收藏不影响原有数据
  card = d.querySelector('#prCard .ex-pr');
  click(card.querySelector('button[data-act="prfav"]'));
  if (JSON.parse(win.localStorage.getItem('ex_fav_v1') || '[]').length !== 2) fail('仿写卡片收藏未写入');
  else pass('仿写卡片收藏写入同一份收藏');
  click(d.querySelector('#prCard .ex-pr button[data-act="prfav"]'));
  if (JSON.parse(win.localStorage.getItem('ex_fav_v1') || '[]').length !== 1) fail('仿写卡片取消收藏失败');
  else pass('仿写卡片可取消收藏');

  // 类型 / 主题筛选
  d.getElementById('prLevel').value = '整句仿写';
  d.getElementById('prLevel').dispatchEvent(new win.Event('change', { bubbles: true }));
  if (!d.getElementById('prCount').textContent.includes('372')) fail('整句仿写筛选失败: ' + d.getElementById('prCount').textContent);
  else pass('类型筛选：整句仿写 372 条');
  d.getElementById('prLevel').value = '';
  d.getElementById('prLevel').dispatchEvent(new win.Event('change', { bubbles: true }));
  d.getElementById('prTopic').value = '3';
  d.getElementById('prTopic').dispatchEvent(new win.Event('change', { bubbles: true }));
  if (!d.getElementById('prCount').textContent.includes('31')) fail('仿写主题筛选失败: ' + d.getElementById('prCount').textContent);
  else pass('仿写主题筛选：健康生活 31 条（含 28 句范句）');
  d.getElementById('prTopic').value = '';
  d.getElementById('prTopic').dispatchEvent(new win.Event('change', { bubbles: true }));

  const firstId = d.querySelector('#prCard .ex-pr').dataset.id;
  const ta = d.getElementById('prAnswer');
  ta.value = 'My own answer.';
  ta.dispatchEvent(new win.Event('input', { bubbles: true }));
  click(d.getElementById('prNext'));
  if (win.localStorage.getItem('ex_pr_v1:' + firstId) !== 'My own answer.') fail('草稿未保存');
  else pass('回写草稿按题号保存');
  click(d.getElementById('prPrev'));
  if (d.getElementById('prAnswer').value !== 'My own answer.') fail('草稿未恢复'); else pass('切回题目恢复草稿');

  // 4b. 筛选状态持久化：改动 → 写入 localStorage → 清空 → 模拟刷新恢复
  d.getElementById('exTopic').value = '3';
  d.getElementById('exTopic').dispatchEvent(new win.Event('change', { bubbles: true }));
  d.getElementById('exSource').value = 'added';
  d.getElementById('exSource').dispatchEvent(new win.Event('change', { bubbles: true }));
  d.getElementById('prLevel').value = '整句仿写';
  d.getElementById('prLevel').dispatchEvent(new win.Event('change', { bubbles: true }));
  win.exSwitchTab('practice');
  let saved = null;
  try { saved = JSON.parse(win.localStorage.getItem('ex_filter_v1') || 'null'); } catch (e) {}
  if (!saved || saved.tab !== 'practice' || saved.exTopic !== '3' || saved.exSource !== 'added' || saved.prLevel !== '整句仿写') fail('筛选未写入 localStorage: ' + JSON.stringify(saved));
  else pass('筛选状态写入 localStorage（含当前面板）');
  ['exTopic', 'exSource', 'prLevel'].forEach(id => { d.getElementById(id).value = ''; });
  win.exRestoreFilters();
  if (d.getElementById('exTopic').value !== '3' || d.getElementById('exSource').value !== 'added' || d.getElementById('prLevel').value !== '整句仿写'
      || !d.querySelector('.ex-tab[data-tab="practice"]').classList.contains('active')) fail('刷新后筛选未恢复');
  else pass('刷新后筛选恢复（主题/来源/类型/面板）');

  // 5. 顶栏入口覆盖率
  const pages = fs.readdirSync(PWA).filter(f =>
    f.endsWith('.html') && fs.readFileSync(path.join(PWA, f), 'utf8').includes('<div class="nav-links">'));
  const missing = pages.filter(f => !fs.readFileSync(path.join(PWA, f), 'utf8').includes('href="expressions.html"'));
  if (missing.length) fail('顶栏缺入口: ' + missing.join(',')); else pass(pages.length + ' 个页面均有「词句练习」入口');

  done();
})();

function done() { console.log(ok ? 'ALL PASS' : 'HAS FAILURE'); process.exit(ok ? 0 : 1); }
