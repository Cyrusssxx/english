/* 守住 2026-12-02 衔接词升级：First / To start with 太简单 → 高级通用词。
   覆盖：24 句必背英文 + 整信 cn_paras 中文 + 功能句池 + 说明文字四处一致。 */
const fs = require('fs');
const path = require('path');
const data = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'pwa/data/small_writing.json'), 'utf8'));

let ok = true;
const fail = m => { ok = false; console.log('FAIL ' + m); };
const pass = m => console.log('OK   ' + m);

// 1. 必背句第一点/第二点无 First / To start with / More importantly / In addition
const byId = id => (data.banks || []).find(b => b.id === id);
const mustEn = ['p2_advice_s2', 'p2_intro_s3', 'p2_notice_s2', 'p2_thanks_s2', 'p2_inquire_s2', 'p2_opinion_s2']
  .map(id => { const b = byId(id); const it = b && (b.items.find(i => i.tier === 'must' || i.tier === 'core') || b.items[0]); return it ? it.en : ''; });
if (mustEn.some(en => /^(First|To start with|To begin with|First and foremost),/.test(en))) fail('必背第一点仍有简单衔接词');
if (!mustEn.every(en => /^One point worth noting is that /.test(en))) fail('必背第一点未统一为 One point worth noting is that');
if (mustEn.some(en => /One point deserves/.test(en))) fail('必背第一点残留旧词 One point deserves');
const adviceCn = ((data.letters || {}).advice || {}).cn_paras || [];
if (!adviceCn.some(p => /值得注意的一点是，/.test(p))) fail('整信中文第一点未同步为「值得注意的一点是，」');
else pass('第一点中英对齐：One point worth noting is that / 值得注意的一点是');
const bp2 = ['p2_advice_s3', 'p2_invite_s3'].map(id => { const b = byId(id); const it = b && b.items.find(i => i.tier === 'must'); return it ? it.en : ''; });
if (!bp2.every(en => /^Equally importantly,/.test(en))) fail('必背第二点未统一为 Equally importantly,');
else pass('必背第一/二点衔接词全部升级为高级词');

// 2. 整信英文 rows 与中文 cn_paras 对齐
const letterIds = ['advice', 'invite', 'thanks', 'congrats', 'notice', 'inquire', 'opinion'];
for (const t of letterIds) {
  const L = data.letters[t]; if (!L) continue;
  const rowsEn = (L.rows || []).map(r => r[1]).join(' ');
  if (/^(|.*\s)(First|To start with|To begin with|First and foremost),/m.test(rowsEn)) {
    if (/\b(First|To start with|To begin with|First and foremost),/.test(rowsEn)) fail(t + ' 整信英文仍有简单第一点衔接词');
  }
  const cn = (L.cn_paras || []).join(' ');
  if (/首先，/.test(cn)) fail(t + ' 整信中文仍有「首先，」');
}
pass('整信英文/中文衔接词对齐（无 First/To start with/首先）');

// 3. 功能句池那句 is critical 已升级
const pools = data.func_cards.flatMap(c => c.pool || []);
const crit = pools.find(s => /is critical for/.test(s.en));
if (!crit) fail('功能句池 is critical 句缺失');
else if (/^First,/.test(crit.en)) fail('功能句池 is critical 句仍是 First');
else if (!/^One point worth noting is that /.test(crit.en)) fail('功能句池 is critical 句未升级');
else pass('功能句池 is critical 句升级为高级词');

// 4. 说明文字口径
const linkers = (data.linkers || []).map(x => (x.banned || '') + (x.better || '')).join(' ');
if (!/One point worth noting is that/.test(linkers)) fail('linkers 说明未指向高级词');
if (!/First \/ To start with/.test(linkers)) fail('linkers 未点名 First/To start with 太简单');
const fw = (data.framework || []).map(x => (x.en || '') + (x.cn || '')).join(' ');
if (!/One point worth noting is that/.test(fw)) fail('framework 未指向高级词');
else pass('linkers / framework 说明文字口径一致');

// 5. 骨架 5 套保留（用户上轮挑好的，不受本次升级影响）
const p2 = data.func_cards.find(c => c.id === 'sw_func_p2');
if (!p2 || (p2.skeletons || []).length < 5) fail('第二段原有 5 套骨架被误删');
else pass('可切换骨架 ' + p2.skeletons.length + ' 套（原 5 套保留 + 新增主动信）');

// 6. 介绍说明骨架升级：Themed around + showcase + highlighting（2026-12-02）
const intro = (p2.skeletons || []).find(s => s.name === '介绍说明');
if (!intro || !/Themed around/.test(intro.en || '') || !/will showcase/.test(intro.en || '')
    || !/highlighting the public's appreciation for/.test(intro.en || '')) {
    fail('介绍说明骨架未升级到 Themed around / showcase / highlighting');
} else {
    const f = Object.assign({}, data.func_defaults, intro.def || {});
    const filled = (intro.en || '').replace(/\{\{(\w+)\}\}/g, (m, k) => (f[k] && f[k].en) || m);
    const upgraded = "Themed around traditional Chinese culture, the event will showcase paper-cutting and calligraphy, highlighting the public's appreciation for traditional Chinese art.";
    if (!filled.includes(upgraded)) {
        fail('介绍说明骨架填默认词后丢失 Themed around 高级句: ' + filled);
    } else pass('介绍说明骨架保留 Themed around 高级句 + 六句动作效果结构');
}
const themedPool = (p2.pool || []).find(s => /Themed around/.test(s.en || ''));
if (!themedPool || !/showcase/.test(themedPool.en) || !themedPool.def || !themedPool.def.value) {
    fail('功能句池 Themed around 句未同步升级或缺逐句默认词');
} else pass('功能句池 Themed around 句同步升级');

console.log(ok ? '\nLINKER UPGRADE ALL PASS' : '\nLINKER UPGRADE FAILED');
process.exit(ok ? 0 : 1);
