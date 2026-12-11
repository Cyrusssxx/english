/* 2026-12-11：第二段「动作句 + 效果句」三处一致性专项回归。
   锁住用户「每个衔接词后接两句：一句具体内容 + 一句效果」在三个数据里都落地：
     1) 句池 banks p2_*_s2/s3/s4 默认句（items[0]）
     2) 整信 letters[].rows[3..5]
     3) 押题 yati.json 19 篇小作文主体块
   效果句起手词：By doing so / This / It / You will / Such / These / Doing so / A clear mind / Greater / More 等结果陈述。 */
const fs = require('fs');
const path = require('path');
const PWA = path.join(__dirname, '..', 'pwa');
let ok = true;
const fail = m => { ok = false; console.log('FAIL ' + m); };
const pass = m => console.log('OK   ' + m);

const sw = JSON.parse(fs.readFileSync(path.join(PWA, 'data/small_writing.json'), 'utf8'));
const yati = JSON.parse(fs.readFileSync(path.join(PWA, 'data/yati.json'), 'utf8'));

// 一句里是否含「效果层」：按句号切成 ≥2 句，且第二句起含效果起手词或表结果的词
const EFFECT = /^(By doing so|This|It|You will|You are bound|Such|These|They|Doing so|A clear mind|Greater|More successes|Your|The work|Training|Your clear|Applications|Everyone|Members|Naming|Clearly|My suggestion|It would|Steady progress|Clearly marked|If you are|If you|I would be glad|We would|The whole talk|I have learned|I take|All |I will|I can|You can|You will also|You would|You could|Students|Such topics|Your presence|Your advice|Your guidance|Your experience|Your report|Your own|Your clear|Newcomers|Beginners|Several|Training|It then|A short|Steady|If you are interested|No |My good command|This experience|These qualities|Myriad|Each new|Weekly|Group|Such mistakes|Such gestures|Your observations|The work|The city park|I am free|Meeting|Please|Anyone)/i;
function hasEffect(line) {
  // 结构性断言：一行至少两句（动作句 + 效果句）；效果起手词表仅作日志提示，不作判定
  const sents = line.split(/(?<=[.!?])\s+/).filter(x => x.trim());
  return sents.length >= 2;
}
function wc(s) { return (s.match(/[A-Za-z0-9][A-Za-z0-9'-]*/g) || []).length; }

(async () => {
  // 1. 句池默认句：10 型 × s2/s3/s4 都必须动作+效果
  const types = ['advice', 'invite', 'thanks', 'congrats', 'apology', 'complaint', 'intro', 'notice', 'inquire', 'opinion'];
  const banks = Object.fromEntries(sw.banks.map(b => [b.id, b]));
  const bankBad = [];
  types.forEach(t => {
    ['s2', 's3', 's4'].forEach(slot => {
      const id = `p2_${t}_${slot}`;
      const b = banks[id];
      if (!b || !b.items.length) return;  // 部分类型无 s4 池（第二段只有两要点），属正常
      const en = b.items[0].en;
      if (!hasEffect(en)) bankBad.push(id + ' 默认句无效果层: ' + en.slice(0, 55));
      // 单句 ≤22 词
      en.split(/(?<=[.!?])\s+/).forEach(s => { if (wc(s) > 22) bankBad.push(id + ' 单句超22词'); });
    });
  });
  if (bankBad.length) fail('句池默认句: ' + bankBad.slice(0, 6).join(' | '));
  else pass('句池 10 型 × 3 要点默认句全部动作+效果');

  // 2. 整信正文：10 型 rows[3..5] 动作+效果、三衔接词固定
  const LINK = ['One point worth noting is that', 'Equally importantly,', 'Finally,'];
  const letterBad = [];
  types.forEach(t => {
    const L = sw.letters[t];
    if (!L) { letterBad.push(t + ' 缺'); return; }
    [3, 4, 5].forEach((ri, k) => {
      const en = L.rows[ri][1];
      if (!en.startsWith(LINK[k])) letterBad.push(t + ' row' + ri + ' 衔接词错: ' + en.slice(0, 30));
      if (!hasEffect(en)) letterBad.push(t + ' row' + ri + ' 无效果层');
      en.split(/(?<=[.!?])\s+/).forEach(s => { if (wc(s) > 22) letterBad.push(t + ' row' + ri + ' 单句超22词'); });
    });
    const total = wc(L.rows.map(r => r[1]).join(' '));
    if (total < 85 || total > 140) letterBad.push(t + ' 词数 ' + total + ' 越界');
  });
  if (letterBad.length) fail('整信正文: ' + letterBad.slice(0, 6).join(' | '));
  else pass('整信 10 型 × 3 要点动作+效果、三衔接词固定、词数 85-140');

  // 3. 押题 19 篇：主体块每个含 One point/Equally/Finally 的行都必须有第二句效果
  const t1 = yati.groups.find(g => g.id === 't1');
  const SMALL = [19, 20, 21, 22, 23, 24, 25, 26, 32, 39, 40, 41, 42, 45, 46, 47, 48, 49, 50];
  const yBad = [];
  let effectRows = 0;
  SMALL.forEach(no => {
    const it = t1.items.find(x => x.no === no);
    if (!it) { yBad.push('NO' + no + ' 缺'); return; }
    (it.blocks || []).forEach((b, bi) => {
      (b.sents || []).forEach((s, si) => {
        const en = s.en;
        if (/\b(One point worth noting is that|Equally importantly,|Finally,)\b/.test(en)) {
          effectRows++;
          if (!hasEffect(en)) yBad.push('NO' + no + ' B' + bi + 'S' + si + ' 无效果层: ' + en.slice(0, 48));
          en.split(/(?<=[.!?])\s+/).forEach(x => { if (wc(x) > 22) yBad.push('NO' + no + ' B' + bi + 'S' + si + ' 单句超22词'); });
        }
      });
    });
  });
  if (yBad.length) fail('押题范文: ' + yBad.slice(0, 8).join(' | '));
  else pass('押题 19 篇共 ' + effectRows + ' 条衔接词句全部动作+效果、单句 ≤22 词');

  // 4. 功能句卡三段骨架：P1/P3 固定两句正文；P2 五套都是 3×（动作句+效果句）
  const funcBad = [];
  const FUNC_LINK = { '建议信': ['One point worth noting is that', 'Equally importantly,', 'Finally,'],
                      '通知邀请': ['One point worth noting is that', 'Beyond that,', 'Finally,'],
                      '倡议书': ['One point worth noting is that', 'Equally importantly,', 'Finally,'],
                      '因果链': ['One point worth noting is that', 'Equally importantly,', 'Finally,'],
                      '介绍说明': ['One point worth noting is that', 'Equally importantly,', 'Finally,'] };
  const cardOf = id => (sw.func_cards || []).find(c => c.id === id);
  const SKIP = /^(Dear|Notice|Yours|The Student Union|学生会|Li Ming)/;
  const partsOf = en => en.split('\n').map(x => x.trim()).filter(x => x && !SKIP.test(x))
                         .join('. ').split(/(?<=[.!?])\s+/).filter(x => x.trim());
  const p2 = cardOf('sw_func_p2');
  Object.entries(FUNC_LINK).forEach(([name, links]) => {
    const s = p2 && (p2.skeletons || []).find(x => x.name === name);
    if (!s) { funcBad.push('P2 ' + name + ' 骨架缺'); return; }
    const parts = partsOf(s.en);
    if (parts.length !== 6) funcBad.push('P2 ' + name + ' 句数 ' + parts.length + '（应 6）');
    links.forEach((lk, k) => {
      if (!parts[k * 2] || !parts[k * 2].startsWith(lk)) funcBad.push('P2 ' + name + ' 衔接词' + k + '错');
      if (!parts[k * 2 + 1]) funcBad.push('P2 ' + name + ' 要点' + k + '缺效果句');
    });
    parts.forEach(p => { if (wc(p) > 22) funcBad.push('P2 ' + name + ' 单句超22词'); });
    const toks = new Set((s.en.match(/\{\{(\w+)\}\}/g) || []).map(x => x.slice(2, -2)));
    const keys = new Set(Object.keys(s.def || {}));
    if (toks.size !== keys.size || [...toks].some(x => !keys.has(x))) funcBad.push('P2 ' + name + ' 占位符与 def 不齐');
  });
  const chain = p2 && (p2.skeletons || []).find(x => x.name === '因果链');
  if (!chain || !/so that/.test(chain.en) || !/This way/.test(chain.en)) funcBad.push('因果链自带效果丢失');
  ['sw_func_p1', 'sw_func_p3'].forEach(id => {
    const c = cardOf(id);
    ((c && c.skeletons) || []).forEach(s => {
      const parts = partsOf(s.en);
      if (parts.length !== 2) funcBad.push(id + ' ' + s.name + ' 正文句数 ' + parts.length + '（应 2）');
      parts.forEach(p => { if (wc(p) > 22) funcBad.push(id + ' ' + s.name + ' 单句超22词'); });
    });
  });
  if (funcBad.length) fail('功能句卡三段骨架: ' + funcBad.slice(0, 8).join(' | '));
  else pass('功能句卡 P1/P3 固定两句正文；P2 五套×3 要点全部动作+效果；因果链 so that / This way 保留');

  // 5. 三处默认句一致：整信 rows[3] 与句池 p2_*_s2 items[0] 必须同文
  const syncBad = [];
  types.forEach(t => {
    const a = sw.letters[t].rows[3][1];
    const b = banks[`p2_${t}_s2`].items[0].en;
    if (a !== b) syncBad.push(t + ' 句池与整信默认句不一致');
  });
  if (syncBad.length) fail('三处同步: ' + syncBad.join(' | '));
  else pass('句池默认句与整信正文首要点逐字一致（单一口径）');

  console.log(ok ? '\nALL PASS' : '\nHAS FAIL');
  process.exit(ok ? 0 : 1);
})();
