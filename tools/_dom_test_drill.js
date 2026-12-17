/* 带练页 DOM 回归：jsdom 加载 drill.html + common.js/drill.js，mock fetch 用真实 small_drill.json。
   覆盖：12 篇切换 / 五步渲染 / 骨架高亮 / 无 I am writing / 点句译文 / 复制。 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');

const PWA = path.join(__dirname, '..', 'pwa');
const html = fs.readFileSync(path.join(PWA, 'drill.html'), 'utf8');
const data = fs.readFileSync(path.join(PWA, 'data/small_drill.json'), 'utf8');
const bigData = fs.readFileSync(path.join(PWA, 'data/big_drill.json'), 'utf8');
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
  const body = url === 'data/small_drill.json' ? data : (url === 'data/big_drill.json' ? bigData : null);
  return Promise.resolve({ ok: body !== null, status: body !== null ? 200 : 404, json: () => Promise.resolve(JSON.parse(body || '{}')) });
};
win.HTMLElement.prototype.scrollIntoView = function () {};
let copied = false;
win.document.execCommand = cmd => { if (cmd === 'copy') copied = true; return true; };
try { win.eval(commonJs); win.eval(drillJs); } catch (e) { fail('脚本执行异常: ' + e.message + '\n' + e.stack); }

(async () => {
  await wait(250);
  const src = JSON.parse(data);

  // 1. 顶栏一致性
  const links = [...d.querySelectorAll('.nav-links .nav-link')];
  const iSmall = links.findIndex(a => a.getAttribute('href') === 'smallwriting.html');
  const iDrill = links.findIndex(a => a.getAttribute('href') === 'drill.html');
  if (iDrill !== iSmall + 1) fail('带练未紧跟小作文'); else pass('顶栏：小作文 → 带练');
  if (!d.querySelector('.nav-link[href="drill.html"].active')) fail('当前页未高亮'); else pass('带练页高亮');
  const pages = fs.readdirSync(PWA).filter(f => f.endsWith('.html') && fs.readFileSync(path.join(PWA, f), 'utf8').includes('<div class="nav-links">'));
  const missing = pages.filter(f => !fs.readFileSync(path.join(PWA, f), 'utf8').includes('href="drill.html"'));
  if (missing.length) fail('顶栏缺带练入口: ' + missing.join(',')); else pass(pages.length + ' 个页面均有「带练」入口');

  // 2. 数据规模：英语二 12 篇，年份齐全
  const years = src.papers.map(p => p.year);
  if (years.join(',') !== '2010,2013,2014,2017,2018,2019,2020,2021,2022,2023,2024,2025') fail('年份异常: ' + years.join(','));
  else pass('英语二 12 篇：' + years.join(' / '));
  const yb = d.querySelectorAll('#sdYearbar .sd-year');
  if (yb.length !== 12) fail('年份切换按钮 ' + yb.length); else pass('年份切换 12 个');
  if (!yb[0].classList.contains('on')) fail('首篇未选中'); else pass('默认选中 2010');
  if (d.querySelectorAll('#sdStepbar .sd-step-link').length !== 5) fail('步骤 chips 异常'); else pass('五步 chips');

  // 3. 逐篇验证：五步齐全 / 骨架 / 无 I am writing / 词数
  for (let i = 0; i < src.papers.length; i++) {
    const p = src.papers[i];
    click(d.querySelectorAll('#sdYearbar .sd-year')[i]);
    await wait(10);
    const secs = d.querySelectorAll('#sdSteps > section.sd-block');
    if (secs.length !== 5) fail(p.year + ' 步骤数 ' + secs.length);
    if (!p.steps[0].thinking2 || !p.steps[0].thinking3) fail(p.year + ' 二/三段思路链缺失');
    const thinks = d.querySelectorAll('#sd-step-1 .sd-think');
    if (thinks.length !== 2) fail(p.year + ' 思路链渲染 ' + thinks.length + ' 行');
    const sents = d.querySelectorAll('#sd-step-3 [data-sd-sent]');
    if (!sents.length) fail(p.year + ' 第三步无句子');
    const wc = d.querySelector('#sd-step-3 .sd-wc');
    if (!wc || !wc.textContent.includes(String(p.wordCount))) fail(p.year + ' 词数异常');
    const whole = d.querySelector('#sd-step-3 .sd-letter').textContent;
    if (/I am writing/i.test(whole)) fail(p.year + ' 模板版残留 I am writing');
    const skel = d.querySelectorAll('#sd-step-3 .sd-skel').length;
    if (skel < 4) fail(p.year + ' 骨架高亮过少 ' + skel);
    const up = d.querySelectorAll('#sd-step-5 tbody tr');
    if (up.length !== p.steps[4].rows.length) fail(p.year + ' 第五步句数异常');
    const badUp = [...up].filter(tr => /I am writing/i.test(tr.querySelector('td[data-l="我的模板"]').textContent));
    if (badUp.length) fail(p.year + ' 第五步替换句残留 I am writing');
    // 表格 [[ ]] 标记不得原样显示
    const tbl = d.querySelector('#sd-step-2').textContent + d.querySelector('#sd-step-5').textContent;
    if (tbl.includes('[[')) fail(p.year + ' 表格残留 [[]] 标记');
  }
  pass('12 篇逐篇：五步 / 骨架 / 词数 / 替换句全清 I am writing / 无裸标记');

  // 4. 交互（回到 2019，用已知句子断言）
  click(d.querySelectorAll('#sdYearbar .sd-year')[5]);
  await wait(10);
  const sents = d.querySelectorAll('#sd-step-3 [data-sd-sent]');
  if (sents.length !== 7) fail('2019 第三步句数 ' + sents.length); else pass('2019：模板替换版 7 句');
  click(sents[0]);
  if (!sents[0].classList.contains('open') || !sents[0].querySelector('.sd-sent-cn').textContent.includes('安好')) fail('点句看译文失败'); else pass('点句看译文');
  const pc = d.querySelector('#sd-step-3 [data-sd-para-cn]');
  click(pc);
  const cnBox = pc.closest('.sd-para').querySelector('.sd-para-cn');
  if (cnBox.hidden) fail('本段译文未展开'); else pass('本段译文展开');
  click(d.querySelector('#sd-step-3 [data-sd-copy]'));
  if (!copied) fail('复制未触发'); else pass('复制模板替换版');

  // 5. 年份记忆
  if (win.localStorage.getItem('sd_year_small') !== '2019') fail('年份未持久化'); else pass('年份选择持久化（按模式分区）');

  // 6. 大作文/小作文切换
  const modeBtns = d.querySelectorAll('#sdModebar [data-sd-mode]');
  if (modeBtns.length !== 2) fail('切换按钮 ' + modeBtns.length); else pass('左上角大小作文切换按钮');
  if (!d.querySelector('[data-sd-mode="small"]').classList.contains('on')) fail('默认非小作文'); else pass('默认小作文选中');
  click(d.querySelector('[data-sd-mode="big"]'));
  await wait(120);
  const bigSrc = JSON.parse(bigData);
  const bigYears = bigSrc.papers.map(p => String(p.year)).join(',');
  if (bigYears !== '2012,2016,2017,2022,2023,2024,2025') fail('大作文章节年份异常: ' + bigYears);
  else pass('大作文 7 篇：' + bigYears);
  const byb = d.querySelectorAll('#sdYearbar .sd-year');
  if (byb.length !== 7) fail('大作文年份按钮 ' + byb.length); else pass('大作文年份切换 7 个');
  // 大作文题目逐年带图，图片路径需真实存在
  for (let i = 0; i < bigSrc.papers.length; i++) {
    click(d.querySelectorAll('#sdYearbar .sd-year')[i]); await wait(10);
    const fig = d.querySelector('#sdPrompt .sd-prompt-fig img');
    const want = bigSrc.papers[i].prompt.img;
    if (!fig || fig.getAttribute('src') !== want) fail(bigSrc.papers[i].year + ' 题目图缺失或错配');
    else if (!fs.existsSync(path.join(PWA, want))) fail(bigSrc.papers[i].year + ' 图片文件不存在 ' + want);
  }
  pass('大作文 7 篇题目均带真实图表');
  if (!d.querySelector('[data-sd-mode="big"]').classList.contains('on')) fail('大作文未选中态'); else pass('大作文选中态');
  if (win.localStorage.getItem('sd_mode') !== 'big') fail('模式未持久化'); else pass('模式切换持久化');
  const bsecs = d.querySelectorAll('#sdSteps > section.sd-block');
  if (bsecs.length !== 5) fail('大作文五步 ' + bsecs.length); else pass('大作文五步齐全');
  if (d.querySelector('#sd-step-1 .sd-think')) fail('大作文不应显示小作文思路链'); else pass('大作文不显示二/三段思路链');
  const bSent = d.querySelectorAll('#sd-step-3 [data-sd-sent]');
  if (!bSent.length) fail('大作文默写句未渲染'); else pass('大作文默写句 ' + bSent.length + ' 句');
  if (d.querySelector('#sd-step-3 .sd-sal') || d.querySelector('#sd-step-3 .sd-sig')) fail('大作文残留信件称呼落款'); else pass('大作文无称呼落款');
  const bSkel = d.querySelectorAll('#sd-step-3 .sd-skel');
  if (!bSkel.length) fail('大作文骨架高亮缺失'); else pass('大作文骨架高亮 ' + bSkel.length + ' 处');
  // 切回小作文，确认仍正常
  click(d.querySelector('[data-sd-mode="small"]'));
  await wait(120);
  if (d.querySelectorAll('#sdYearbar .sd-year').length !== 12 || !d.querySelector('#sd-step-3 .sd-sal')) fail('切回小作文异常'); else pass('切回小作文正常');
  if (d.querySelector('#sdPrompt .sd-prompt-fig')) fail('小作文题目不应带图表'); else pass('小作文题目不带图表');

  console.log(ok ? '\nDRILL DOM ALL PASS' : '\nDRILL DOM HAS FAILURES');
  process.exit(ok ? 0 : 1);
})();
