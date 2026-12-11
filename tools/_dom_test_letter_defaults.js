/* 整信背诵默认填词专项（2026-12-11）：
   ① 10 型整信正文/段译无 {{token}} 空槽、默认词芯片带 is-default；
   ② 用户选词优先于默认、恢复后回到默认（不是空槽）；
   ③ 复制整封带默认词；④ 默认词填进去后无 to/ enjoy + 动词原形等语法坑。 */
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
// 类型切换会 swLetterTabs() 重建按钮，必须每次现查，不能缓存节点
const clickType = id => { const b = d.querySelector('#swTypeTabs [data-t="' + id + '"]'); if (!b) fail('找不到类型 tab: ' + id); else click(b); };

(async () => {
  await wait(250);
  const data = JSON.parse(swjson);
  const types = (data.types || []).map(t => t.id);

  // 0. 10 型整信主题词两两不同（2026-12-11：此前 invite/thanks/congrats 全撞 notice 演讲比赛）
  const topics = types.map(t => data.letters[t].topic_def.en);
  if (new Set(topics).size !== topics.length) fail('整信主题词重复: ' + topics.join(' | '));
  else pass('10 型整信主题词两两不同');

  // 1. 每种类型：正文 + 段译均无空槽
  const empty = [];
  const noDef = [];
  for (const id of types) {
    clickType(id);
    await wait(20);
    const txt = d.getElementById('swLetter').textContent || '';
    if (/\{\{[a-z0-9_]+\}\}/.test(txt)) empty.push(id + ':' + (txt.match(/\{\{[a-z0-9_]+\}\}/g) || [])[0]);
    const chips = [...d.querySelectorAll('#swLetter .sw-ph')];
    if (!chips.length || chips.some(c => !c.classList.contains('is-default') && !c.classList.contains('is-filled'))) noDef.push(id);
  }
  if (empty.length) fail('整信仍有空槽: ' + empty.slice(0, 5).join(' '));
  else pass(types.length + ' 型整信正文/段译零空槽');
  if (noDef.length) fail('芯片未默认填词: ' + noDef.join(' '));
  else pass('每种类型整信芯片均 is-default / is-filled');

  // 2. 默认词语法：invite 的 gain 是动词短语、benefit 跟 help you、notice 的 time 用 on
  clickType('invite');
  await wait(30);
  let s = d.getElementById('swLetter').textContent || '';
  if (!/have a chance to enjoy a lively stage performance/.test(s)) fail('invite gain 默认词不是戏剧节语境动词短语');
  else pass('invite gain 默认词动词短语（戏剧节语境），接在 to 后通顺');
  if (/translation techniques|take an online course/.test(s)) fail('invite 残留翻译技巧/网课错配');
  else pass('invite 无翻译技巧/网课错配');
  if (!/help you build up your confidence/.test(s)) fail('invite benefit 默认词未接 help you');
  else pass('invite benefit 默认词跟在 help you 后（无 enjoy + 动词原形）');
  clickType('notice');
  await wait(30);
  s = d.getElementById('swLetter').textContent || '';
  if (!/take place on Friday afternoon/.test(s)) fail('notice time 默认词与介词不搭');
  else pass('notice take place on + 时间默认词通顺');

  // 3. 用户选词优先 + 恢复回默认
  clickType('invite');
  await wait(30);
  const chip = [...d.querySelectorAll('#swLetter .sw-topic-ph')][0];
  if (!chip) fail('整信无 topic 芯片');
  else {
    click(chip);
    await wait(50);
    const en = d.querySelector('.swt-en');
    if (!en) fail('点 topic 未弹替换窗');
    else {
      en.value = 'the book fair';
      d.querySelector('.swt-cn').value = '书展';
      click(d.querySelector('.swt-apply'));
      await wait(50);
      if (!(d.getElementById('swLetter').textContent || '').includes('the book fair')) fail('用户词未覆盖默认');
      else pass('用户词 the book fair 覆盖默认词');
      const click2 = [...d.querySelectorAll('#swLetter .sw-topic-ph')][0];
      click(click2);
      await wait(40);
      const clear = d.querySelector('.swt-clear');
      if (clear) { click(clear); await wait(50); }
      // 当前在 invite 型：恢复应回到本型默认话题，不是全局 charity sale
      const inviteDef = data.letters.invite.topic_def.en;
      if (!(d.getElementById('swLetter').textContent || '').includes(inviteDef)) fail('恢复后未回到 invite 本型默认词 ' + inviteDef);
      else pass('恢复后回到本型默认词 ' + inviteDef);
    }
  }

  // 4. 复制整封带默认词（未选词也不该留 {{}}）
  let copied = null;
  window.navigator.clipboard = { writeText: txt => { copied = txt; return Promise.resolve(); } };
  click(d.getElementById('swCopyLetter'));
  await wait(60);
  if (!copied || /\{\{[a-z0-9_]+\}\}/.test(copied)) fail('复制整封仍有空槽: ' + (copied || '').slice(0, 100));
  else if (!copied.includes(data.letters.invite.topic_def.en)) fail('复制整封未带 invite 本型默认词');
  else pass('复制整封带本型默认词、零空槽');

  // 5. 逐信话题贴合本型正文，且 opinion/complaint 不再错配成义卖
  clickType('opinion'); await wait(30);
  s = d.getElementById('swLetter').textContent || '';
  if (!s.includes(data.letters.opinion.topic_def.en)) fail('opinion 未用本型话题');
  else if (/charity sale/.test(s)) fail('opinion 仍残留义卖活动错配');
  else pass('opinion 话题贴合正文创作语境，无义卖错配');
  clickType('complaint'); await wait(30);
  s = d.getElementById('swLetter').textContent || '';
  if (!s.includes('the laptop I purchased')) fail('complaint 未用笔记本电脑话题');
  else if (/charity sale/.test(s)) fail('complaint 仍残留义卖活动错配');
  else pass('complaint 话题贴合正文笔记本电脑，无义卖错配');

  console.log(ok ? '\nLETTER DEFAULTS ALL PASS' : '\nLETTER DEFAULTS FAILED');
  process.exit(ok ? 0 : 1);
})();
