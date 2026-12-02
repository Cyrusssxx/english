/* 真实 DOM 验证功能句「占位符默认填词」：句子直接显示填好的词、可点替换、
   用户选词优先于默认、恢复后回到默认、逐句默认词优先于全局默认、例句行已删。 */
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
window.fetch = url => {
  let body = null;
  if (url.indexOf('small_writing.json') >= 0) body = swjson;
  if (url.indexOf('writing_words.json') >= 0) body = wordsjson;
  return Promise.resolve({ ok: body !== null, status: body !== null ? 200 : 404, json: () => Promise.resolve(JSON.parse(body || '{}')) });
};
try { window.eval(fs.readFileSync(path.join(PWA, 'js/common.js'), 'utf8')); } catch (e) {}
try { window.eval(fs.readFileSync(path.join(PWA, 'js/kwpop.js'), 'utf8')); } catch (e) {}
try { window.eval(fs.readFileSync(path.join(PWA, 'js/smallwriting.js'), 'utf8')); } catch (e) { fail('脚本执行异常: ' + e.message); }

const d = window.document;
const wait = ms => new Promise(r => setTimeout(r, ms));
const click = el => el.dispatchEvent(new window.MouseEvent('click', { bubbles: true, cancelable: true }));

(async () => {
  await wait(250);
  const data = JSON.parse(swjson);
  const p2 = d.getElementById('sw_func_p2');

  // 1. 功能句卡里不再有未填的 {{token}}（topic 也默认填词）
  const raw = p2.textContent;
  if (/\{\{[a-z0-9_]+\}\}/.test(raw)) fail('功能句卡仍有空槽: ' + (raw.match(/\{\{[a-z0-9_]+\}\}/g) || []).slice(0, 4));
  else pass('功能句卡全部占位符已默认填词');

  // 2. 逐句默认词优先于全局：第一句 action 用动名词（求职），不取全局同词
  const firstEn = p2.querySelector('.wr-sent .wr-sent-en .wr-sent-txt').textContent;
  if (!firstEn.startsWith('Before starting your job search')) fail('逐句默认词未生效: ' + firstEn.slice(0, 60));
  if (firstEn.indexOf('starting your job search') < 0 || firstEn.indexOf('learning about different cities in China') < 0) {
    fail('笔记例句默认词未填进模板: ' + firstEn.slice(0, 80));
  } else pass('逐句默认词填好（求职/了解城市/决定工作地点）');

  // 3. 默认词芯片带 is-default、保留 data-sw-token，可点
  const defChips = [...p2.querySelectorAll('.sw-fill-ph.is-default')];
  if (!defChips.length || defChips.some(c => !c.dataset.swToken)) fail('默认词芯片缺少 is-default 或 data-sw-token');
  else pass('默认词芯片 ' + defChips.length + ' 个，均可点替换');
  const actionChip = defChips.find(c => c.dataset.swToken === 'action');
  if (!actionChip || actionChip.textContent !== 'starting your job search') fail('action 芯片未显示逐句默认词');

  // 4. 点默认词 → 弹窗「当前」显示默认词；选一条候选 → 用户词覆盖（is-filled）
  click(actionChip);
  await wait(80);
  const pop = d.querySelector('.sw-topic-pop');
  if (!pop) fail('点默认词未弹替换窗');
  else {
    const cur = pop.querySelector('.swt-cur').textContent;
    if (!cur.includes('starting your job search')) fail('弹窗当前值不是默认词: ' + cur);
    else pass('弹窗当前显示默认词');
    const item = pop.querySelector('.swt-item');
    if (item) {
      const picked = item.dataset.en;
      click(item);
      await wait(80);
      const after = [...d.querySelectorAll('#sw_func_p2 [data-sw-token="action"]')].map(x => x.textContent);
      if (!after.some(x => x === picked)) fail('用户选词未覆盖默认: ' + after.join(' / '));
      else if (!d.querySelector('#sw_func_p2 .sw-fill-ph.is-filled[data-sw-token="action"]')) fail('用户选词未标 is-filled');
      else pass('用户选词 ' + picked + ' 覆盖默认，标记为 is-filled');
    }
  }

  // 5. 恢复按钮 → 回到默认词（不是空槽）
  const filled = d.querySelector('#sw_func_p2 .sw-fill-ph.is-filled[data-sw-token="action"]');
  if (filled) {
    click(filled);
    await wait(60);
    const pop2 = d.querySelector('.sw-topic-pop');
    if (pop2) { click(pop2.querySelector('.swt-clear')); await wait(80); }
    const back = d.querySelector('#sw_func_p2 [data-sw-token="action"]');
    if (!back || back.textContent !== 'starting your job search') fail('恢复后未回到默认词: ' + (back && back.textContent));
    else pass('恢复后回到逐句默认词');
  }

  // 6. 例句行已删（数据里也不该再有 eg）
  if (d.querySelector('.wr-sent-eg')) fail('DOM 仍有例句行');
  const withEg = (data.func_cards || []).reduce((n, c) => n + (c.pool || []).filter(s => s.eg).length, 0);
  if (withEg) fail('数据仍有 eg 字段 ' + withEg + ' 条');
  else pass('例句行与 eg 字段均删除');

  console.log(ok ? '\nFUNC DEFAULTS ALL PASS' : '\nFUNC DEFAULTS FAILED');
  process.exit(ok ? 0 : 1);
})();
