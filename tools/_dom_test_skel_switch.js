/* 真实 DOM 验证小作文「可切换骨架」：tab 标名字 / 点击只换骨架不动句池 / localStorage 记住选择。 */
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
try { window.eval(fs.readFileSync(path.join(PWA, 'js/common.js'), 'utf8')); } catch (e) {}
try { window.eval(fs.readFileSync(path.join(PWA, 'js/kwpop.js'), 'utf8')); } catch (e) {}
try { window.eval(fs.readFileSync(path.join(PWA, 'js/smallwriting.js'), 'utf8')); } catch (e) { fail('脚本执行异常: ' + e.message); }

const d = window.document;
const wait = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  await wait(250);
  const data = JSON.parse(swjson);
  const p2src = data.func_cards.find(c => c.id === 'sw_func_p2');
  if (!p2src || !p2src.skeletons || p2src.skeletons.length < 5) fail('第二段骨架不足 5 套');
  else pass('数据：第二段 ' + p2src.skeletons.length + ' 套骨架');

  const card = d.getElementById('sw_func_p2');
  const box = card.querySelector('.wr-tpl');
  const tabs = [...card.querySelectorAll('.sw-skel-tab')];
  if (tabs.length !== p2src.skeletons.length) fail('tab 数 ' + tabs.length + ' != ' + p2src.skeletons.length);
  else pass('渲染：' + tabs.length + ' 个骨架 tab');

  const names = tabs.map(t => t.textContent.trim());
  const want = p2src.skeletons.map(s => s.name);
  if (names.join('/') !== want.join('/')) fail('tab 名字不符: ' + names.join('/') + ' != ' + want.join('/'));
  else pass('tab 名字标出：' + names.join(' / '));

  if (!tabs[0].classList.contains('on')) fail('首套骨架未默认选中');
  const startEn = box.querySelector('.sw-skel-en').textContent;
  if (!startEn.includes('One point worth noting is that')) fail('默认骨架非「建议信」: ' + startEn.slice(0, 60));

  const sentBefore = [...card.querySelectorAll('.wr-sent')].map(x => x.textContent).join('|');
  const tipBefore = box.querySelector('.sw-skel-tip').textContent;

  tabs[1].dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
  await wait(30);
  const afterTabs = [...d.getElementById('sw_func_p2').querySelectorAll('.sw-skel-tab')];
  const afterEn = d.getElementById('sw_func_p2').querySelector('.wr-tpl .sw-skel-en').textContent;
  if (!afterEn.includes('paper-cutting and calligraphy')) fail('切到「通知邀请」后英文未变: ' + afterEn.slice(0, 60));
  else pass('点击 tab 切换骨架英文生效');
  if (!afterTabs[1].classList.contains('on') || afterTabs[0].classList.contains('on')) fail('切换后 on 态未跟随');
  else pass('切换后选中态跟随');
  const tipAfter = d.getElementById('sw_func_p2').querySelector('.wr-tpl .sw-skel-tip').textContent;
  if (tipAfter === tipBefore) fail('切换后提示未同步');
  else pass('切换后适用场景提示同步');
  const sentAfter = [...d.getElementById('sw_func_p2').querySelectorAll('.wr-sent')].map(x => x.textContent).join('|');
  if (sentAfter !== sentBefore) fail('切骨架动了句池 DOM');
  else pass('切骨架不动句池（编号 / 划词键位安全）');
  let saved = {};
  try { saved = JSON.parse(window.localStorage.getItem('sw_skel_sel_v1') || '{}'); } catch (e) {}
  if (saved.sw_func_p2 !== 1) fail('localStorage 未记住选择: ' + JSON.stringify(saved));
  else pass('localStorage 记住选择');

  // 重渲染后仍选中记忆中的骨架
  window.swFuncRender();
  await wait(20);
  const reTabs = [...d.getElementById('sw_func_p2').querySelectorAll('.sw-skel-tab')];
  if (!reTabs[1].classList.contains('on')) fail('重渲染后未恢复记忆选择');
  else pass('重渲染恢复记忆选择');

  // 第一 / 三段也做了可切换骨架（2026-12-11 增至 6 套：3 回复/通知 + 3 主动信）
  ['sw_func_p1', 'sw_func_p3'].forEach(id => {
    const c = d.getElementById(id);
    const src = data.func_cards.find(x => x.id === id);
    const n = c ? c.querySelectorAll('.sw-skel-tab').length : 0;
    if (n !== (src.skeletons || []).length) fail('卡片 ' + id + ' tab 数 ' + n + ' != ' + (src.skeletons || []).length);
  });
  pass('第一 / 三段骨架 tab 数量与数据一致');

  console.log(ok ? '\nSKEL SWITCH ALL PASS' : '\nSKEL SWITCH FAILED');
  process.exit(ok ? 0 : 1);
})();
