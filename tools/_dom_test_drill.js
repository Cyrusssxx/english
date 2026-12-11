/* 带练页真实 DOM 验证：jsdom 加载 drill.html + 执行 common.js/drill.js，mock fetch 用真实 small_drill.json。 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');

const PWA = path.join(__dirname, '..', 'pwa');
const html = fs.readFileSync(path.join(PWA, 'drill.html'), 'utf8');
const data = fs.readFileSync(path.join(PWA, 'data/small_drill.json'), 'utf8');
const commonJs = fs.readFileSync(path.join(PWA, 'js/common.js'), 'utf8');
const drillJs = fs.readFileSync(path.join(PWA, 'js/drill.js'), 'utf8');

let ok = true;
const fail = m => { ok = false; console.log('FAIL ' + m); };
const pass = m => console.log('OK   ' + m);
const wait = ms => new Promise(r => setTimeout(r, ms));
const click = el => el.dispatchEvent(new win.MouseEvent('click', { bubbles: true }));

const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'http://localhost/drill.html', pretendToBeVisual: true });
const win = dom.window;
const d = win.document;
win.fetch = url => {
  const body = url === 'data/small_drill.json' ? data : null;
  return Promise.resolve({ ok: body !== null, status: body !== null ? 200 : 404, json: () => Promise.resolve(JSON.parse(body || '{}')) });
};
win.HTMLElement.prototype.scrollIntoView = function () {};
let copied = false;
win.document.execCommand = cmd => { if (cmd === 'copy') copied = true; return true; };
try { win.eval(commonJs); win.eval(drillJs); } catch (e) { fail('脚本执行异常: ' + e.message + '\n' + e.stack); }

(async () => {
  await wait(250);
  const src = JSON.parse(data);

  // 1. 导航：紧跟小作文，当前页高亮；所有页面都有入口
  const links = [...d.querySelectorAll('.nav-links .nav-link')];
  const iSmall = links.findIndex(a => a.getAttribute('href') === 'smallwriting.html');
  const iDrill = links.findIndex(a => a.getAttribute('href') === 'drill.html');
  if (iDrill !== iSmall + 1) fail('带练未紧跟小作文'); else pass('顶栏：小作文 → 带练');
  const active = d.querySelector('.nav-link[href="drill.html"].active');
  if (!active) fail('当前页未高亮'); else pass('带练页高亮');
  const pages = fs.readdirSync(PWA).filter(f => f.endsWith('.html') && fs.readFileSync(path.join(PWA, f), 'utf8').includes('<div class="nav-links">'));
  const missing = pages.filter(f => !fs.readFileSync(path.join(PWA, f), 'utf8').includes('href="drill.html"'));
  if (missing.length) fail('顶栏缺带练入口: ' + missing.join(',')); else pass(pages.length + ' 个页面均有「带练」入口');

  // 2. 题目与五步齐全
  if (!d.getElementById('sdPrompt').textContent.includes('city traffic')) fail('题目未渲染'); else pass('题目原文渲染');
  const secs = d.querySelectorAll('#sdSteps > section.sd-block');
  if (secs.length !== 5) fail('步骤数 ' + secs.length); else pass('五步全部渲染');
  if (d.querySelectorAll('#sdTocList a').length !== 5) fail('目录项数异常'); else pass('目录 5 项');

  // 3. 第二步：三句方案 + 模板对应
  const t2 = d.querySelectorAll('#sd-step-2 tbody tr');
  if (t2.length !== 3 || !t2[1].textContent.includes('thought-provoking')) fail('第二步方案表异常'); else pass('第二步：3 句方案 + 我的模板对应');

  // 4. 第三步：7 句 / 骨架高亮 / 109 词 / 中文交互
  const sents = d.querySelectorAll('#sd-step-3 [data-sd-sent]');
  if (sents.length !== 7) fail('第三步句数 ' + sents.length); else pass('第三步：模板替换版 7 句');
  if (!d.querySelector('#sd-step-3 .sd-wc').textContent.includes('109')) fail('词数异常'); else pass('第三步：正文 109 词');
  const skel = d.querySelectorAll('#sd-step-3 .sd-skel');
  const fill = d.querySelectorAll('#sd-step-3 .sd-fill');
  if (skel.length !== 7 || fill.length !== 6) fail('骨架高亮 span 异常 ' + skel.length + '/' + fill.length);
  else pass('第三步：模板骨架 ' + skel.length + ' 块 + 填空 ' + fill.length + ' 块');
  const whole = d.querySelector('#sd-step-3 .sd-letter').textContent;
  if (/I am writing/i.test(whole)) fail('模板替换版残留 I am writing'); else pass('模板替换版无 I am writing');
  click(sents[0]);
  if (!sents[0].classList.contains('open') || !sents[0].querySelector('.sd-sent-cn').textContent.includes('安好')) fail('点句看译文失败'); else pass('点句看译文');
  const pc = d.querySelector('#sd-step-3 [data-sd-para-cn]');
  click(pc);
  if (pc.nextElementSibling.hidden) fail('本段译文未展开'); else pass('本段译文展开');
  click(d.querySelector('#sd-step-3 [data-sd-copy]'));
  if (!copied) fail('复制未触发'); else pass('复制模板替换版');

  // 5. 第四步 + 第五步：辐射两题 / 五句升级全替换
  if (d.querySelectorAll('#sd-step-4 tbody tr').length !== 2) fail('举一反三题数异常'); else pass('第四步：2 道辐射题');
  const up = d.querySelectorAll('#sd-step-5 tbody tr');
  if (up.length !== 5) fail('升级句数 ' + up.length); else pass('第五步：5 句升级');
  const badRows = [...up].filter(tr => /I am writing/i.test(tr.querySelector('.sd-t-tpl').textContent));
  if (badRows.length) fail('升级替换句残留 I am writing'); else pass('第五步：替换句全清 I am writing');

  console.log(ok ? '\nDRILL DOM ALL PASS' : '\nDRILL DOM HAS FAILURES');
  process.exit(ok ? 0 : 1);
})();
