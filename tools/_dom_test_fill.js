/* 真实 DOM 验证占位符通用替换：所有 {{token}} 可点、候选词去重、滚动不关卡、整页嵌入。 */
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

  // 1. 所有占位符都可点（非 topic 也带 data-sw-token）
  const chips = [...d.querySelectorAll('#swFuncCards .sw-fill-ph')];
  const toks = [...new Set(chips.map(c => c.dataset.swToken))];
  if (toks.length < 10) fail('可替换 token 种类太少: ' + toks.length);
  else pass('功能句卡可替换 token ' + toks.length + ' 种（芯片 ' + chips.length + ' 个）');
  const taskChip = chips.find(c => c.dataset.swToken === 'task');
  if (!taskChip) fail('缺 {{task}} 芯片');
  const drillNonTopic = [...d.querySelectorAll('#swDrill [data-sw-token]:not([data-sw-topic])')];
  if (!drillNonTopic.length) fail('24 句必背里的非 topic 占位符不可点');
  else pass('24 句必背里非 topic 占位符也可替换（' + drillNonTopic.length + ' 个）');

  // 2. 点非 topic 芯片弹窗 + 候选去重
  click(taskChip);
  await wait(80);
  const pop = d.querySelector('.sw-topic-pop');
  if (!pop) fail('点 {{task}} 未弹替换窗');
  else if (pop.querySelector('.swt-title').textContent !== '替换 {{task}}') fail('弹窗标题错');
  else pass('点 {{task}} 弹对应替换窗');
  const ens = [...pop.querySelectorAll('.swt-item')].map(x => x.dataset.en);
  if (!ens.length || ens.length > 3) fail('替换词数量不合适: ' + ens.length);
  if (new Set(ens.map(x => x.toLowerCase())).size !== ens.length) fail('替换词有重复: ' + ens.join(' / '));
  else pass('替换词 ' + ens.length + ' 条且已去重');

  // 3. 滚动不关闭弹窗
  window.dispatchEvent(new window.Event('scroll'));
  await wait(20);
  if (!d.body.contains(pop)) fail('滚动后替换窗被移除');
  else pass('滚动不再移除替换窗（改为重新定位）');

  // 4. 选一条候选 → 整页所有 {{task}} 同步替换
  const picked = ens[0];
  click(pop.querySelector('.swt-item'));
  await wait(80);
  const after = [...d.querySelectorAll('#swFuncCards [data-sw-token="task"]')].map(x => x.textContent);
  if (after.some(x => x.indexOf('{{task}}') >= 0)) fail('选词后仍有未替换的 {{task}}');
  else if (!after.some(x => x === picked)) fail('英文句未换成 ' + picked + ': ' + after.join(' / '));
  else if (!after.some(x => x === '参加在线课程')) fail('中文句未填中文填法');
  else pass('选词后整页 {{task}} 同步替换（英文填英文 / 中文填中文）');
  const stored = JSON.parse(window.localStorage.getItem('sw_fills_v1') || '{}');
  if (!stored.task || stored.task.en !== picked) fail('填词状态未持久化');
  else pass('填词状态持久化到 sw_fills_v1');

  // 5. 不在词表里的 token 也能自己写
  click([...d.querySelectorAll('#swFuncCards [data-sw-token="noun"]')][0]);
  await wait(50);
  const pop2 = d.querySelector('.sw-topic-pop');
  if (!pop2) fail('无候选的 token 未弹窗');
  else {
    pop2.querySelector('.swt-en').value = 'regular practice';
    pop2.querySelector('.swt-cn').value = '定期练习';
    click(pop2.querySelector('.swt-apply'));
    await wait(80);
    const noun = [...d.querySelectorAll('#swFuncCards [data-sw-token="noun"]')][0].textContent;
    if (noun !== 'regular practice') fail('自己写未生效: ' + noun);
    else pass('无候选 token 可自己写并整页替换');
  }

  // 6. 第一段精简：12 种信型意图合为 {{intent}}，点芯片出 12 条候选，选中整页同步
  const intentChip = [...d.querySelectorAll('#swFuncCards [data-sw-token="intent"]')][0];
  if (!intentChip) fail('万能意图句 {{intent}} 芯片未渲染');
  else {
    click(intentChip);
    await wait(80);
    const ip = d.querySelector('.sw-topic-pop');
    if (!ip) fail('点 {{intent}} 未弹替换窗');
    else {
      const iEns = [...ip.querySelectorAll('.swt-item')].map(x => x.dataset.en);
      if (iEns.length !== 12) fail('意图候选应 12 条，实为 ' + iEns.length);
      else if (new Set(iEns).size !== 12) fail('意图候选有重复');
      else pass('{{intent}} 芯片弹出 12 种信型意图，去重');
      const target = iEns.find(x => x.indexOf('congratulate') >= 0);
      if (!target) fail('缺祝贺意图候选');
      else {
        click([...ip.querySelectorAll('.swt-item')].find(x => x.dataset.en === target));
        await wait(80);
        const shown = [...d.querySelectorAll('#swFuncCards [data-sw-token="intent"]')].map(x => x.textContent);
        if (shown.some(x => x.indexOf('{{intent}}') >= 0) || !shown.includes(target)) fail('意图选词后未整页同步: ' + shown.join(' | '));
        else pass('意图选词整页同步（点一次换信型，不必背 12 句）');
      }
    }
  }

  console.log(ok ? '\nFILL ALL PASS' : '\nFILL FAILED');
  process.exit(ok ? 0 : 1);
})();
