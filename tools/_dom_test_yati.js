/* 真实 DOM 验证 yati 押题页：jsdom 加载 HTML + 执行 yati.js，mock fetch 返回真实 yati.json。 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');

const PWA = path.join(__dirname, '..', 'pwa');
const html = fs.readFileSync(path.join(PWA, 'yati.html'), 'utf8');
const yati = fs.readFileSync(path.join(PWA, 'data/yati.json'), 'utf8');

let ok = true;
const fail = m => { ok = false; console.log('FAIL ' + m); };
const pass = m => console.log('OK   ' + m);

const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'http://localhost/yati.html', pretendToBeVisual: true });
const { window } = dom;
window.fetch = url => {
  let body = null;
  if (url.indexOf('yati.json') >= 0) body = yati;
  return Promise.resolve({ ok: body !== null, status: body !== null ? 200 : 404, json: () => Promise.resolve(JSON.parse(body || '{}')) });
};
window.document.querySelector('.navbar').dataset.collapsed = '0';

try { window.eval(fs.readFileSync(path.join(PWA, 'js/common.js'), 'utf8')); } catch (e) { /* common 可能依赖 DOM API */ }
try { window.eval(fs.readFileSync(path.join(PWA, 'js/yati.js'), 'utf8')); } catch (e) { fail('脚本执行异常: ' + e.message + '\n' + e.stack); }

const d = window.document;
const wait = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  await wait(200);
  const data = JSON.parse(yati);
  const total = data.groups.reduce((s, g) => s + g.items.length, 0);

  // 1. 分组
  const grps = [...d.querySelectorAll('.yt-grp')];
  if (grps.length !== data.groups.length) fail('分组数 ' + grps.length + ' != ' + data.groups.length);
  else pass('分组 ' + grps.length + ' 个');

  // 2. 分组顺序（用户 2026-11-30 最终定：恢复题型 6 组，组内按命中概率排）
  const names = grps.map(g => g.querySelector('.yt-grp-name').textContent.trim());
  const expect = ['单图表', '小作文', '图画+图表', '双图表', '单图画', '双图画'];
  if (JSON.stringify(names) !== JSON.stringify(expect)) fail('分组顺序 ' + JSON.stringify(names));
  else pass('分组顺序正确: ' + expect.join(' → '));

  // 2b. 组内优先级：每组第一项必为该组最该先背的题（构建期 LEVEL_ORDER 决定）
  const firstNos = data.groups.map(g => g.items[0].no);
  const expectFirst = [43, 39, 29, 44, 1, 16];
  if (JSON.stringify(firstNos) !== JSON.stringify(expectFirst)) fail('组内首题 ' + JSON.stringify(firstNos));
  else pass('组内按优先级排，首题 ' + expectFirst.join(' / '));

  // 2c. 双图表组内 NO15 冰激凌排末位（消费渠道撞车，用户 2026-11-30 定）
  const t3Nos = data.groups.find(g => g.name === '双图表').items.map(x => x.no);
  if (t3Nos[t3Nos.length - 1] !== 15) fail('双图表组 NO15 未在末位: ' + JSON.stringify(t3Nos));
  else pass('双图表组 NO15 排末位: ' + t3Nos.join(' → '));

  // 2d. 小作文按信函类型分组排（用户 2026-12-10 定，与整信背诵 TYPE_ORDER 一致）：
  //     介绍 → 建议 → 通知 → 邀请 → 询问 → 感谢/道歉/投诉 → 申请/纪要
  const t1 = data.groups.find(g => g.name === '小作文');
  const t1Nos = t1.items.map(x => x.no);
  const expectT1 = [39, 19, 49, 32, 20, 21, 45, 47, 48, 25, 41, 46, 42, 50, 23, 22, 40, 24, 26];
  if (JSON.stringify(t1Nos) !== JSON.stringify(expectT1)) fail('小作文组顺序 ' + JSON.stringify(t1Nos));
  else pass('小作文组按信函类型排: ' + t1Nos.join(' → '));

  // 2e. 小作文类型分段：段头数量 = 类型数，段内题号与数据一致，且每段紧跟本类型卡片。
  const t1Grp = [...d.querySelectorAll('.yt-grp')].find(g => g.querySelector('.yt-grp-name').textContent.trim() === '小作文');
  const seps = [...t1Grp.querySelectorAll('.yt-type-sep')];
  const typeCount = new Set(t1.items.map(x => x.letterType)).size;
  if (seps.length !== typeCount) fail('类型分段数 ' + seps.length + ' != ' + typeCount);
  else pass('类型分段 ' + seps.length + ' 段: ' + seps.map(s => s.querySelector('.yt-type-sep-n').textContent).join(' · '));
  const segmentOf = {};
  let cur = null;
  [...t1Grp.querySelector('.yt-grid').children].forEach(el => {
    if (el.classList.contains('yt-type-sep')) { cur = el.dataset.t; segmentOf[cur] = []; }
    else if (cur && el.classList.contains('yt-card')) segmentOf[cur].push(Number(el.dataset.no));
  });
  const sepOk = seps.every(sep =>
    JSON.stringify(segmentOf[sep.dataset.t]) ===
    JSON.stringify(t1.items.filter(x => x.letterType === sep.dataset.t).map(x => x.no)));
  if (!sepOk) fail('类型分段内题号与数据不符 ' + JSON.stringify(segmentOf));
  else pass('每段题号连续且与类型一致');

  // 2f. 1~2 篇的小类型段头加 inline class（不跨满整行，与卡片并排塞满一行）；>=3 篇保持跨行。
  const wrongInline = seps.filter(sep => {
    const n = t1.items.filter(x => x.letterType === sep.dataset.t).length;
    const isInline = sep.classList.contains('yt-type-sep-inline');
    return (n <= 2) !== isInline;
  });
  if (wrongInline.length) fail('段头 inline 标注与篇数不符: ' + wrongInline.map(s => s.dataset.t).join(','));
  else pass('小类型(<=2篇)段头 inline 塞满一行，大类型(>=3篇)跨行');

  // 3. 默认全部收起
  const openedGrp = grps.filter(g => g.open).length;
  if (openedGrp) fail('默认展开的分组数 ' + openedGrp);
  else pass('5 档默认全部收起');

  // 4. 按需加载：收起状态整页 0 张图请求，展开哪组才载哪组
  const cards = [...d.querySelectorAll('.yt-card')];
  if (cards.length !== total) fail('题卡数 ' + cards.length + ' != ' + total);
  else pass('题卡 ' + total + ' 张');
  const imgs = [...d.querySelectorAll('.yt-thumb img')];
  const withSrc = imgs.filter(i => i.getAttribute('src'));
  const withData = imgs.filter(i => i.getAttribute('data-src'));
  if (withSrc.length) fail('初始就有 ' + withSrc.length + ' 张图发请求（应 0）');
  else if (withData.length !== total) fail('data-src 覆盖 ' + withData.length + ' != ' + total);
  else pass('初始 0 张图请求，' + total + ' 张全部待加载（data-src）');

  const g0 = grps[0];
  g0.open = true;
  window.ytActivateGroup(g0);
  await wait(60);
  const g0src = [...g0.querySelectorAll('.yt-thumb img')].filter(i => i.getAttribute('src'));
  const otherSrc = grps.slice(1).flatMap(g => [...g.querySelectorAll('.yt-thumb img')]).filter(i => i.getAttribute('src'));
  if (g0src.length !== g0src.length || !g0src.length) fail('展开组未加载图片');
  else if (otherSrc.length) fail('未展开组也加载了 ' + otherSrc.length + ' 张');
  else pass(`按需加载：展开「${names[0]}」只载该组 ${g0src.length} 张，其余 ${total - g0src.length} 张未请求`);
  g0.open = false;

  const enCards = cards.filter(c => c.querySelector('.yt-card-en'));
  if (enCards.length !== total) fail('英文题名卡片数 ' + enCards.length + ' != ' + total);
  else pass('每张卡都带英文题名');
  const noWord = cards.filter(c => !/\d+\s*词/.test(c.querySelector('.yt-words').textContent));
  if (noWord.length) fail('词数缺失 ' + noWord.length); else pass('每张卡都有词数');

  // 5. 范文：段落块（非 PDF 硬换行）。大作文必须 3 段且每段成句；小作文按书信/通知格式
  const allItems = data.groups.flatMap(g => g.items);
  const isLetter = it => /Dear |Notice|Minutes/.test((it.blocks[0] || {}).v || '');
  const badBlocks = allItems.filter(it => {
    const ps = (it.blocks || []).filter(b => b.k === 'p');
    if (/\n/.test(it.blocks.map(b => b.v).join(''))) return true;      // 硬换行残留
    if (isLetter(it)) return ps.length < 2;
    return ps.length !== 3 || ps.some(b => b.v.length < 60 || !/[.!?]$/.test(b.v));
  });
  if (badBlocks.length) fail('段落块异常 ' + badBlocks.map(b => b.no).join(','));
  else pass('全部范文段落整理正确（大作文均 3 段，无硬换行残留）');

  // 6. 左侧目录
  const toc = d.getElementById('ytToc');
  const links = [...d.querySelectorAll('#ytTocList a[data-t]')];
  if (!toc || !/wr-toc/.test(toc.className)) fail('左侧目录骨架缺失');
  else if (links.length !== data.groups.length) fail('目录链接数 ' + links.length);
  else {
    const bad = links.filter(a => !d.getElementById(a.dataset.t));
    if (bad.length) fail('目录锚点失效 ' + bad.length);
    else pass('左侧目录 ' + links.length + ' 链接均有效');
  }

  // 7. 搜索过滤
  const search = d.getElementById('ytSearch');
  search.value = '绿色';
  search.dispatchEvent(new window.Event('input'));
  await wait(200);
  const visCards = cards.filter(c => !c.hidden);
  const visGrps = grps.filter(g => !g.hidden);
  const expectHit = cards.filter(c => c.dataset.k.indexOf('绿色') >= 0).length;
  if (!expectHit) fail('测试词「绿色」无命中');
  else if (visCards.length !== expectHit) fail('搜索命中卡片 ' + visCards.length + ' != ' + expectHit);
  else if (visGrps.some(g => !g.open)) fail('搜索时命中分组未自动展开');
  else pass(`搜索「绿色」命中 ${expectHit} 题并自动展开分组`);
  search.value = '';
  search.dispatchEvent(new window.Event('input'));
  await wait(200);
  if (cards.some(c => c.hidden)) fail('清空搜索后卡片仍隐藏');
  else if (grps.some(g => g.open)) fail('清空搜索后分组未回到收起');
  else pass('清空搜索：全部恢复且默认收起');

  // 8. 弹层阅读器：打开 → 内容 → 上一题/下一题 → Esc
  const card17 = cards.find(c => c.dataset.no === '17');
  card17.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
  const modal = d.getElementById('ytModal');
  if (modal.hidden) fail('点击卡片未打开弹层');
  else pass('点击卡片打开弹层');
  const it17 = data.groups.flatMap(g => g.items).find(i => i.no === 17);
  if (d.getElementById('ytMTitle').textContent !== it17.title) fail('弹层标题不符');
  else pass('弹层标题 = ' + it17.title);
  if (d.getElementById('ytMImg').getAttribute('src') !== it17.img) fail('弹层图片不符');
  else pass('弹层图片与数据一致');
  if (d.getElementById('ytMEn').textContent !== it17.en) fail('弹层英文题名不符: ' + d.getElementById('ytMEn').textContent);
  else pass('弹层英文题名 = ' + it17.en);
  const noteEls = d.querySelectorAll('.yt-notes .yt-note');
  if (noteEls.length !== it17.notes.length) fail('图注对照条数 ' + noteEls.length + ' != ' + it17.notes.length);
  else pass(`图内中文 → 英文对照 ${noteEls.length} 条`);
  const ps = d.querySelectorAll('#ytMEssay .yt-en > p');
  const expectP = it17.blocks.filter(b => b.k === 'p').length;
  if (ps.length !== it17.blocks.length) fail('弹层段落数 ' + ps.length + ' != ' + it17.blocks.length);
  else pass(`弹层范文 ${ps.length} 段（其中正文 ${expectP} 段）`);
  const totalN = data.groups.reduce((s, g) => s + g.items.length, 0);
  if (new RegExp('^\\s*\\d+\\s*/\\s*' + totalN).test(d.getElementById('ytMCnt').textContent) === false) fail('计数显示 ' + d.getElementById('ytMCnt').textContent);
  else pass('计数器 ' + d.getElementById('ytMCnt').textContent);
  d.getElementById('ytNext').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
  if (d.getElementById('ytMTitle').textContent !== data.groups.flatMap(g => g.items).find(i => i.no === 18).title) fail('下一题跳转错误');
  else pass('下一题 → 第 18 题');
  d.getElementById('ytPrev').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
  d.dispatchEvent(new window.KeyboardEvent('keydown', { key: 'Escape' }));
  if (!modal.hidden) fail('Esc 未关闭弹层'); else pass('Esc 关闭弹层');

  // 8b. 二/三段思路链（仅小作文）+ 大作文图表 + 隐藏题眼不渲染
  const all = data.groups.flatMap(g => g.items);
  const smalls = all.filter(i => i.thinking);
  if (smalls.length !== 19) fail('思路链条目 ' + smalls.length + ' != 19');
  else pass('19 篇小作文均有二/三段思路链');
  const badThink = smalls.filter(i => !Array.isArray(i.thinking.p2) || !Array.isArray(i.thinking.p3));
  if (badThink.length) fail('思路链结构异常 ' + badThink.map(i => i.no).join(','));
  const badImg = all.filter(i => !i.thinking && (!i.img || !fs.existsSync(path.join(PWA, i.img))));
  if (badImg.length) fail('大作文图表缺失 ' + badImg.map(i => i.no).join(','));
  else pass('30 篇大作文图表路径均存在');
  const card32 = cards.find(c => c.dataset.no === '32');
  if (card32) card32.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
  const thinkLines = d.querySelectorAll('#ytMEssay .yt-think');
  if (thinkLines.length !== 2) fail('NO32 思路链渲染 ' + thinkLines.length + ' 行');
  else pass('小作文弹层渲染二/两段思路链');
  // 思路链前置 + 优先背高亮：在范文之前，且带徽标/高亮类
  const thinkBox = d.querySelector('#ytMEssay .yt-thinks');
  const firstEssay = d.querySelector('#ytMEssay .yt-en');
  if (!thinkBox || !firstEssay || !(thinkBox.compareDocumentPosition(firstEssay) & 4)) fail('思路链未前置在范文之前');
  else if (!thinkBox.classList.contains('yt-thinks-top') || !thinkBox.querySelector('.wr-uni-badge')) fail('思路链缺优先背样式/徽标');
  else if (d.querySelector('#ytMEssay').firstElementChild !== thinkBox) fail('思路链未排到弹层最前');
  else pass('思路链前置在范文最前，带优先背高亮');
  // 有「图内文字」的小作文：思路链也排在 notes 之前
  const card45 = cards.find(c => c.dataset.no === '45');
  if (card45) {
    card45.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
    const tb45 = d.querySelector('#ytMEssay .yt-thinks');
    const nt45 = d.querySelector('#ytMEssay .yt-notes');
    if (!tb45 || !nt45 || !(tb45.compareDocumentPosition(nt45) & 4)) fail('NO45 思路链未排在图内文字之前');
    else pass('NO45 思路链排在图内文字之前');
  }
  const card36 = cards.find(c => c.dataset.no === '36');
  if (card36) card36.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
  const hidden = all.find(i => i.no === 36).hiddenTopic;
  const notes36 = d.querySelector('#ytMEssay .yt-notes').textContent;
  if (!hidden) fail('NO36 隐藏题眼缺失');
  else if (notes36.indexOf(hidden) >= 0) fail('NO36 隐藏题眼被渲染');
  else if (d.querySelector('#ytMEssay .yt-think')) fail('大作文不应显示思路链');
  else pass('大作文不显示思路链，隐藏题眼不渲染');

  // 9. 导航
  const navYati = d.querySelector('.nav-link[href="yati.html"]');
  if (!navYati || !navYati.classList.contains('active')) fail('顶栏押题入口缺失/未高亮');
  else pass('顶栏押题入口存在且当前页高亮');

  console.log(ok ? '\nYATI DOM ALL PASS' : '\nYATI DOM HAS FAILURES');
  process.exit(ok ? 0 : 1);
})();
