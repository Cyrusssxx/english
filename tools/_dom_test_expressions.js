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
// jsdom 无 Blob.text / createObjectURL：捕获导出下载的文件名与内容
let exportedFile = null, exportedText = null;
win.URL.createObjectURL = blob => { exportedFile = blob; return 'blob:fake'; };
win.URL.revokeObjectURL = () => {};
const realBlob = win.Blob;
win.Blob = class extends realBlob {
  constructor(parts, opts) { super(parts, opts); parts.forEach(p => { exportedText = String(p); }); }
};
let downloadedName = null;
win.HTMLAnchorElement.prototype.click = function () { if (this.download) downloadedName = this.download; };
// jsdom 无 FileReader：直接同步把 result 塞给 onload
win.FileReader = class {
  readAsText(file) { this.result = file.__text; if (this.onload) this.onload(); }
};
const makeFile = text => ({ __text: text });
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
  if (!/11 个主题 · 372 条词句（含自有 246）（新增 9）/.test(d.getElementById('exSubtitle').textContent)) fail('页头统计未随数据更新: ' + d.getElementById('exSubtitle').textContent);
  else pass('页头统计由数据驱动');
  if (d.querySelectorAll('#exTopic option').length !== 12 || d.querySelectorAll('#exSource option').length !== 6 || d.querySelectorAll('#prLevel option').length !== 4) fail('下拉选项数异常');
  else pass('主题下拉 12 项 / 来源下拉 6 项 / 类型下拉 4 项');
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

  // 3a. 收藏跨设备迁移：导出 JSON 文件 / 导入合并去重 / 非法文件不炸
  click(d.getElementById('exExportFav'));
  if (!downloadedName || !/^词句练习收藏-\d{4}-\d{2}-\d{2}\.json$/.test(downloadedName)) fail('导出未下载 JSON: ' + downloadedName);
  else pass('导出收藏下载 JSON 文件：' + downloadedName);
  let exp;
  try { exp = JSON.parse(exportedText); } catch (e) { fail('导出非 JSON: ' + exportedText); }
  if (!Array.isArray(exp) || exp.length !== 1 || !exp[0].includes('|')) fail('导出收藏格式异常: ' + exportedText);
  else pass('导出格式合法：en|zh 字符串数组');
  const favKey0 = exp[0];
  const favFile = d.getElementById('exFavFile');
  if (!favFile || favFile.type !== 'file') fail('缺文件选择 input');
  else pass('导入走 type=file 选择器');
  win.localStorage.setItem('ex_fav_v1', JSON.stringify([]));
  win.exToggleFav(favKey0);
  Object.defineProperty(favFile, 'files', { value: [makeFile(JSON.stringify([favKey0, favKey0, 'not-a-key']))], configurable: true });
  favFile.dispatchEvent(new win.Event('change', { bubbles: true }));
  const afterImport = JSON.parse(win.localStorage.getItem('ex_fav_v1') || '[]');
  if (afterImport.length !== 1 || afterImport[0] !== favKey0) fail('导入合并去重失败: ' + JSON.stringify(afterImport));
  else pass('导入 JSON：去重 + 过滤非法键 + 保留已有');
  // 整份备份 JSON 也能被这里导入
  win.localStorage.setItem('ex_fav_v1', JSON.stringify([]));
  Object.defineProperty(favFile, 'files', { value: [makeFile(JSON.stringify([{ version: 1, expressions_fav: [favKey0] }]))], configurable: true });
  favFile.dispatchEvent(new win.Event('change', { bubbles: true }));
  if (JSON.parse(win.localStorage.getItem('ex_fav_v1') || '[]').length !== 1) fail('整份备份 JSON 导入失败');
  else pass('导入：整份备份 JSON 也能识别');
  Object.defineProperty(favFile, 'files', { value: [makeFile('{bad')], configurable: true });
  favFile.dispatchEvent(new win.Event('change', { bubbles: true }));
  const badKept = JSON.parse(win.localStorage.getItem('ex_fav_v1') || '[]');
  if (badKept.length !== 1 || badKept[0] !== favKey0) fail('非法文件污染了收藏: ' + JSON.stringify(badKept));
  else pass('非法文件被拒绝且不污染收藏');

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
