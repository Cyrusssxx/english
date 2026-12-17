/* 真实 DOM 验证小作文页：jsdom 加载 HTML + 执行 smallwriting.js，mock fetch 返回真实 small_writing.json。
   守：第二段 50 句清单（讲义 9 组）/ 填空自测 / 中文切换 / 衔接词口径一致。 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');

const PWA = path.join(__dirname, '..', 'pwa');
const html = fs.readFileSync(path.join(PWA, 'smallwriting.html'), 'utf8');
const swjson = fs.readFileSync(path.join(PWA, 'data/small_writing.json'), 'utf8');

let ok = true;
const fail = m => { ok = false; console.log('FAIL ' + m); };
const pass = m => console.log('OK   ' + m);

const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'http://localhost/smallwriting.html', pretendToBeVisual: true });
const { window } = dom;
window.fetch = url => {
  let body = null;
  if (url.indexOf('small_writing.json') >= 0) body = swjson;
  return Promise.resolve({ ok: body !== null, status: body !== null ? 200 : 404, json: () => Promise.resolve(JSON.parse(body || '{}')) });
};
const nav = window.document.querySelector('.navbar');
if (nav) nav.dataset.collapsed = '0';
// kwLoad 走 kwpop.js，若无重点词库也须 resolve；common 里可能有 DOM 依赖，按需吞掉
try { window.eval(fs.readFileSync(path.join(PWA, 'js/common.js'), 'utf8')); } catch (e) {}
try { window.eval(fs.readFileSync(path.join(PWA, 'js/kwpop.js'), 'utf8')); } catch (e) {}
try { window.eval(fs.readFileSync(path.join(PWA, 'js/smallwriting.js'), 'utf8')); } catch (e) { fail('脚本执行异常: ' + e.message + '\n' + e.stack); }

const d = window.document;
const wait = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  await wait(250);
  const data = JSON.parse(swjson);

  // 1. 讲义 50 句清单渲染出全部句子
  const lines = [...d.querySelectorAll('#swDrill .sw-drill-line')];
  const expected = (data.sentence50.groups || []).reduce((n, g) => n + (g.items || []).length, 0);
  if (lines.length !== expected) fail('50 句 DOM 数 ' + lines.length + ' != 数据 ' + expected);
  else if (expected !== 50) fail('讲义句数 ' + expected + ' != 50');
  else pass('清单渲染 ' + lines.length + ' 句（讲义 1~50）');

  // 2. 按讲义 9 个功能组分组，默认全展开，编号连续 1~50
  const grps = [...d.querySelectorAll('#swDrill .sw-drill-grp')];
  const gtitles = grps.map(g => (g.querySelector('.sw-drill-gt') || {}).textContent || '');
  if (grps.length !== 9) fail('功能分组数错: ' + grps.length + '（应 9）');
  else pass('按讲义功能分 9 组');
  ['活动的基本信息', '活动的主题目的', '通用型'].forEach(t => {
    if (!gtitles.some(x => x.indexOf(t) >= 0)) fail('缺功能组标题: ' + t);
  });
  if (grps.some(g => !g.hasAttribute('open'))) fail('功能组未全部默认展开');
  else pass('9 组标题齐全且默认全展开');
  const starts = [...d.querySelectorAll('#swDrill .sw-drill-list')].map(o => Number(o.getAttribute('start') || 1));
  if (starts.join(',') !== data.sentence50.groups.map(g => g.from).join(',')) fail('分组起始编号与数据不符: ' + starts.join(','));
  else pass('编号连续：' + starts.join(' / '));

  // 2b. 默认展开 + 按信型自动填 {{topic}}，切型后整块同步
  const outer = d.getElementById('swDrillBlock');
  if (!outer || !outer.hasAttribute('open')) fail('第二段 50 句块未默认展开');
  else pass('第二段 50 句块默认展开');
  const typeBtns = [...d.querySelectorAll('#swDrill .sw-drill-type')];
  if (typeBtns.length !== data.types.length) fail('信型填词条 ' + typeBtns.length + ' != ' + data.types.length);
  else pass('信型填词条 ' + typeBtns.length + ' 个');
  const t0 = data.types[0].id;
  const def0 = (data.letters[t0] || {}).topic_def || {};
  const topic0 = d.querySelector('#swDrill .sw-topic-ph');
  if (!topic0 || topic0.textContent.trim() !== def0.en) fail('默认信型 topic 未填词: ' + (topic0 && topic0.textContent.trim()));
  else pass('默认信型 {{topic}} 已填「' + def0.en + '」');
  const adviceBtn = typeBtns.find(b => b.dataset.t === 'advice');
  if (!adviceBtn) fail('缺建议信填词按钮');
  else {
    adviceBtn.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
    const defA = (data.letters.advice || {}).topic_def || {};
    const topicA = d.querySelector('#swDrill .sw-topic-ph');
    if (!topicA || topicA.textContent.trim() !== defA.en) fail('切到建议信后 topic 未同步: ' + (topicA && topicA.textContent.trim()));
    else pass('切建议信：整块 {{topic}} 同步为「' + defA.en + '」');
  }

  // 3. 中文默认隐藏、按钮可切换
  const box = d.getElementById('swDrill');
  if (!box || box.classList.contains('show-cn')) fail('中文默认未隐藏');
  else pass('中文默认隐藏（先自己背）');
  const cnBtn = d.getElementById('swDrillCnBtn');
  if (!cnBtn) fail('缺显示中文按钮');
  else {
    cnBtn.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
    if (!box.classList.contains('show-cn') || cnBtn.textContent !== '隐藏中文') fail('点显示中文未生效');
    else pass('点显示中文：中文展开 + 按钮文案切换');
    cnBtn.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
    if (box.classList.contains('show-cn')) fail('再点未隐藏中文');
    else pass('再点隐藏中文');
  }

  // 4. 占位符芯片渲染 + 填空自测开关
  const phs = [...d.querySelectorAll('#swDrill .sw-drill-ph')];
  if (!phs.length) fail('占位符未渲染成可点芯片');
  else pass('占位符芯片 ' + phs.length + ' 个');
  const fillBtn = d.getElementById('swDrillFillBtn');
  if (!fillBtn) fail('缺填空自测按钮');
  else {
    fillBtn.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
    if (!d.body.classList.contains('sw-drill-on')) fail('填空自测未开启');
    else pass('填空自测开启（占位符变空白）');
    phs[0].dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
    if (!phs[0].classList.contains('on')) fail('点填空空白未显示答案');
    else pass('点填空空白：显示填什么');
    fillBtn.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
    if (d.body.classList.contains('sw-drill-on') || phs[0].classList.contains('on')) fail('退出填空未复位');
    else pass('退出填空：状态复位');
  }

  // 5. 清单不污染划词高亮键位（无 data-k）
  if (d.querySelector('#swDrill [data-k]')) fail('集中清单误挂 data-k，会打乱高亮键位');
  else pass('集中清单纯展示，不进高亮键位');

  // 6. 衔接词口径：禁用栏点名旧三连，推荐栏给稳组/换皮组，保留简单正确原则
  const banned = data.linkers.map(x => x.banned).join(' | ');
  const better = data.linkers.map(x => x.better).join(' ');
  if (!/First \/ To start with/.test(banned)) fail('衔接词禁用栏未点名 First / To start with');
  if (!/One point worth noting is that/.test(better) || !/Equally importantly/.test(better)) fail('衔接词推荐栏缺高级词 One point worth noting / Equally importantly');
  if (!/简单正确 > 华丽套话/.test(better)) fail('缺「简单正确 > 华丽套话」原则');
  else pass('衔接词口径统一：禁用 First/To start with、推荐高级词、含简单正确原则');

  // 7. 拼装框架不再写死旧三连衔接词，指向功能句卡骨架口径
  const fw = (data.framework || []).map(x => x.en).join(' ');
  if (/More importantly, \+ 要点/.test(fw) || /To start with, \+ 要点/.test(fw)) fail('拼装框架仍写死旧三连衔接词');
  if (!/Equally importantly,/.test(fw)) fail('拼装框架缺骨架口径 Equally importantly');
  else pass('拼装框架衔接词改为骨架口径（不写死旧三连）');

  // 8. 结合型口径：框架含双动词来意句 + 第二功能取 s2 的规则；p1s2 末尾有 ammo 双动词句
  const fwCn = (data.framework || []).map(x => x.cn || '').join(' ');
  if (!/结合型/.test(fwCn) || !/第二个功能/.test(fwCn)) fail('拼装框架未写入结合型组织规则');
  else pass('拼装框架含结合型规则（双动词来意 + 第二功能取 s2）');
  const p1s2 = (data.banks || []).find(b => b.id === 'p1s2') || { items: [] };
  const last = p1s2.items[p1s2.items.length - 1] || {};
  if (!/introduce .* and invite/.test(last.en || '') || last.tier !== 'ammo' || last.must !== false)
    fail('p1s2 末尾缺双动词来意句（或误设为必背）');
  else pass('p1s2 末尾双动词来意句就位（ammo，不动必背数）');

  // 9. 句池功能重复句隐藏（2026-12-11）：每组保留好句、藏次句；只过滤检索页，不破坏引用
  const HIDDEN = [
    ['p1s2', 11, 'On behalf of the Students\' Union, I would like to invite'],
    ['p1s2', 12, 'On behalf of the Students\' Union, I would like to inform'],
    ['p1s2', 8, 'I would appreciate the chance to discuss'],
    ['p2_advice_s2', 2, 'It would be wise to {{action}} regularly'],
    ['p2_congrats_s2', 1, 'As far as {{topic}} is concerned, your success'],
    ['p3', 1, 'You are kindly requested to {{expect}}'],
  ];
  const KEEP = [
    ['p1s2', 6, 'It gives me great pleasure to invite you'],
    ['p1s2', 2, 'In order to further promote'],
    ['p1s2', 0, 'This letter concerns'],
    ['p2_advice_s2', 1, 'In particular, you are advised to {{action}} around'],
    ['p2_congrats_s2', 0, 'One point worth noting is that your achievement'],
    ['p3', 0, 'I would appreciate it very much if you could {{expect}}'],
  ];
  const bankOf = id => (data.banks || []).find(b => b.id === id);
  const badHide = [], badKeep = [];
  HIDDEN.forEach(([bid, i, pre]) => {
    const it = bankOf(bid).items[i];
    if (!it.hidden || !it.en.startsWith(pre)) badHide.push(bid + '#' + i);
  });
  KEEP.forEach(([bid, i, pre]) => {
    const it = bankOf(bid).items[i];
    if (it.hidden || !it.en.startsWith(pre)) badKeep.push(bid + '#' + i);
  });
  if (badHide.length) fail('该隐藏未隐藏/文本错位: ' + badHide.join(','));
  else pass('6 组次句均 hidden:true');
  if (badKeep.length) fail('保留句被误藏/文本错位: ' + badKeep.join(','));
  else pass('6 组保留句仍可见');
  const hiddenTierBad = HIDDEN.filter(([bid, i]) => {
    const t = bankOf(bid).items[i].tier;
    return t === 'core' || t === 'must';
  });
  if (hiddenTierBad.length) fail('隐藏了必背句: ' + hiddenTierBad.map(x => x[0] + '#' + x[1]).join(','));
  else pass('隐藏句全是 ammo，不进必背清单');

  // 检索页 DOM：隐藏句文本不出现，保留句出现
  const bankText = [...d.querySelectorAll('#swBankBlock .sw-line')].map(x => x.textContent).join('\n');
  const visibleHidden = HIDDEN.filter(([bid, i, pre]) => bankText.indexOf(pre.replace('{{', '')) >= 0);
  if (visibleHidden.length) fail('检索页仍显示隐藏句: ' + visibleHidden.map(x => x[0] + '#' + x[1]).join(','));
  else pass('检索页不渲染 6 句隐藏句（保留句已由数据层断言）');

  // 整信引用不受影响（数据层）：src 指向 hidden 句的 row，en 仍完整保留
  // 默认视图只渲染 intro 一种类型，DOM 层查 inquire/notice 会假阳性，故走数据层
  const letters = data.letters;
  const hiddenRefs = [];
  Object.keys(letters).forEach(t => {
    [].concat(letters[t].rows || [], ...(letters[t].variants || []).map(v => v.rows || [])).forEach(r => {
      const m = /^(p\w+)#(\d+)$/.exec(r[0] || '');
      if (!m) return;
      const it = bankOf(m[1]).items[Number(m[2])];
      if (it && it.hidden) hiddenRefs.push(t + '/' + r[0] + (r[1] ? '（正文在）' : '（正文缺失!）'));
    });
  });
  const lost = hiddenRefs.filter(x => /缺失/.test(x));
  if (lost.length) fail('hidden 句的整信正文丢失: ' + lost.join(','));
  else pass('hidden 句的整信引用仍在（' + hiddenRefs.length + ' 处，正文完整）');

  // 第二段主体：分类思路块前置到骨架上方（优先背），类数/分类名与真源一致
  const p2Card = d.querySelector('#sw_func_p2');
  const p2Data = (data.func_cards || []).find(c => c.id === 'sw_func_p2');
  const wantIdeas = (p2Data && p2Data.idea_groups) || [];
  const ideaBoxes = p2Card ? p2Card.querySelectorAll('.wr-ideas .wr-idea-group') : [];
  if (!wantIdeas.length) fail('真源 sw_func_p2 无 idea_groups');
  else if (ideaBoxes.length !== wantIdeas.length) fail('分类思路 DOM ' + ideaBoxes.length + ' 类，应为 ' + wantIdeas.length);
  else pass('分类思路 ' + ideaBoxes.length + ' 类，与真源一致');
  const idNams = [...ideaBoxes].map(x => x.querySelector('.wr-idea-name') && x.querySelector('.wr-idea-name').textContent);
  const badNames = wantIdeas.map(g => g.name).filter(n => idNams.indexOf(n) < 0);
  if (badNames.length) fail('分类名缺失: ' + badNames.join(','));
  else pass('分类名齐全: ' + idNams.join(' / '));
  const ideaBox = p2Card && p2Card.querySelector('.wr-ideas');
  const skelBox = p2Card && p2Card.querySelector('.wr-tpl');
  const ammoBox = p2Card && p2Card.querySelector('.wr-sents');
  if (!ideaBox || !ammoBox || !(ideaBox.compareDocumentPosition(ammoBox) & 4)) fail('分类思路块未在弹药句池上方');
  else pass('分类思路块在弹药句池上方');
  if (!ideaBox || !skelBox || !(ideaBox.compareDocumentPosition(skelBox) & 4)) fail('分类思路块未前置到骨架上方');
  else pass('分类思路块前置在骨架上方（优先背）');
  if (!ideaBox || !ideaBox.classList.contains('wr-ideas-top') || !ideaBox.querySelector('.wr-uni-badge')) fail('思路块缺前置高亮样式/优先背徽标');
  else pass('思路块带优先背徽标与高亮样式');
  // 第一段顶部：⭐ 优先背 · 万能开头公式（.wr-prio）渲染在骨架前，三行与真源一致
  const p1Card = d.querySelector('#sw_func_p1');
  const p1Data = (data.func_cards || []).find(c => c.id === 'sw_func_p1');
  const prioBox = p1Card && p1Card.querySelector('.wr-prio');
  const prioItems = prioBox ? [...prioBox.querySelectorAll('.wr-uni-item')] : [];
  const wantPrio = (p1Data && p1Data.priority_block && p1Data.priority_block.lines) || [];
  if (!prioBox || !prioBox.querySelector('.wr-uni-badge')) fail('第一段缺优先背万能开头公式块');
  else if (prioItems.length !== wantPrio.length || prioItems.map(x => x.lastElementChild.textContent).join('|') !== wantPrio.join('|')) fail('第一段万能开头公式文字/行数不符');
  else if (!(prioBox.compareDocumentPosition(p1Card.querySelector('.wr-tpl')) & 4)) fail('第一段万能开头公式未排在骨架之前');
  else pass('第一段优先背万能开头公式：' + prioItems.length + ' 行，位于骨架上方');

  // p1/p3 不应出现思路块
  const stray = ['sw_func_p1', 'sw_func_p3'].filter(id => {
    const c = d.querySelector('#' + id);
    return c && c.querySelector('.wr-ideas');
  });
  if (stray.length) fail('非主体卡出现思路块: ' + stray.join(','));
  else pass('仅第二段主体卡有思路块');

  // 弹药句池通用优先（2026-12-18）：各卡每组内 ★ 非增（★★★ 通用 → ★★ 常用 → ★ 专场）
  const gBad = [];
  ['sw_func_p1', 'sw_func_p2', 'sw_func_p3'].forEach(id => {
    const card = d.querySelector('#' + id);
    if (!card) { gBad.push(id + ' 未渲染'); return; }
    [...card.querySelectorAll('.wr-pool-group')].forEach(g => {
      const name = ((g.querySelector('.wr-pool-name') || {}).textContent || '').trim();
      const fr = [...g.querySelectorAll('.wr-sent .wr-freq')].map(x => x.textContent.length);
      for (let k = 1; k < fr.length; k++) if (fr[k] > fr[k - 1]) gBad.push(`${id}/${name} 第${k + 1}条 ${fr[k]}星排在 ${fr[k - 1]}星后`);
    });
    const all = [...card.querySelectorAll('.wr-sents .wr-sent')];
    if (all.length && ((all[0].querySelector('.wr-freq') || {}).textContent || '').length < 3) gBad.push(id + ' 首句不是 ★★★');
  });
  if (gBad.length) fail('小作文句池未按通用性排序: ' + gBad.join('; '));
  else pass('小作文句池各组内 ★ 降序，首句为 ★★★ 通用句');
  // 第一段「先背 · 常用信型」组：3 星句全部排在 2 星句前面
  const p1Back = d.querySelector('#sw_func_p1 .wr-pool-group');
  if (p1Back) {
    const fr = [...p1Back.querySelectorAll('.wr-sent .wr-freq')].map(x => x.textContent.length);
    const first2 = fr.indexOf(2);
    if (first2 >= 0 && fr.slice(first2).some(x => x === 3)) fail('第一段先背组 3 星未全部前置');
    else pass('第一段「先背 · 常用信型」：★★★ 全部前置（' + fr.filter(x => x === 3).length + ' 条）');
  }

  console.log(ok ? '\nALL PASS' : '\nSOME FAILED');
  process.exit(ok ? 0 : 1);
})();
