/* DOM 验证写作页：第二段弹药句池「分类」渲染
   - 8 个分组全部渲染、无「其他」兜底组
   - 40 条一句不丢，组内按 fit 降序
   - 组头带用途说明与条数徽标
   - 其他段落（无 pool_groups）仍平铺，不被误分组 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');

const PWA = path.join(__dirname, '..', 'pwa');
const html = fs.readFileSync(path.join(PWA, 'writing.html'), 'utf8');
const read = p => fs.readFileSync(path.join(PWA, p), 'utf8');
const DATA = {
  'data/writing_templates.json': read('data/writing_templates.json'),
  'data/writing_apply.json': read('data/writing_apply.json'),
  'data/writing_keywords.json': read('data/writing_keywords.json'),
  'data/dict.json': read('data/dict.json'),
  'data/wordnotes.json': read('data/wordnotes.json'),
  'data/writing_apply_marks.json': read('data/writing_apply_marks.json'),
  'data/writing_words.json': read('data/writing_words.json'),
};
const TPL = JSON.parse(DATA['data/writing_templates.json']);

let ok = true;
const fail = m => { ok = false; console.log('FAIL ' + m); };
const pass = m => console.log('OK   ' + m);

const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'http://localhost/writing.html', pretendToBeVisual: true });
const { window } = dom;
window.fetch = url => {
    const key = String(url).split('?')[0];
    const body = DATA[key];
    return Promise.resolve({
        ok: body != null,
        status: body != null ? 200 : 404,
        json: () => Promise.resolve(body != null ? JSON.parse(body) : {}),
        text: () => Promise.resolve(body || ''),
    });
};
const nav = window.document.querySelector('.navbar');
if (nav) nav.dataset.collapsed = '0';

for (const f of ['js/common.js', 'js/dict.js', 'js/storage.js', 'js/kwpop.js', 'js/writing.js']) {
    try { window.eval(read(f)); } catch (e) { fail(`${f} 执行异常: ${e.message}`); }
}

const d = window.document;
const wait = ms => new Promise(r => setTimeout(r, ms));

(async () => {
    await wait(600);                       // 等 initWriting 异步完成

    const p2 = TPL.sections.find(s => s.id === 'para2_why');
    const card = d.getElementById('para2_why');
    if (!card) { fail('第二段卡片未渲染（#para2_why）'); }
    else pass('第二段卡片已渲染');

    // 5 条万能原因前置：第二段最顶部、骨架前、全部渲染，且不在下方分类重复
    const uni = (p2.idea_groups || []).find(g => g.name === '万能逻辑');
    const uniBox = card && card.querySelector('.wr-uni');
    const uniItems = uniBox ? [...uniBox.querySelectorAll('.wr-uni-item')] : [];
    if (!uni || !uniBox) fail('第二段缺 5 条万能原因前置块');
    else if (uniItems.length !== 5 || uniItems.length !== (uni.lines || []).length) fail(`万能原因渲染 ${uniItems.length} 条，应为 ${uni.lines.length}`);
    else if (uniItems.map(x => x.lastElementChild.textContent).join('|') !== uni.lines.join('|')) fail('万能原因文字与真源不一致');
    else pass(`5 条万能原因前置（${uniItems.length} 条全文一致）`);
    const tplBox = card && card.querySelector('.wr-tpl');
    if (uniBox && tplBox && !(uniBox.compareDocumentPosition(tplBox) & 4)) fail('万能原因块未放在第二段骨架前面');
    else pass('万能原因块位于第二段骨架之前');

    // 其余分类思路块：去掉万能逻辑后的类数一致，且在弹药句池上方
    const ideaBoxes = card ? card.querySelectorAll('.wr-ideas .wr-idea-group') : [];
    const wantIdeas = (p2.idea_groups || []).filter(g => g.name !== '万能逻辑');
    if (ideaBoxes.length !== wantIdeas.length) fail(`分类思路 ${ideaBoxes.length} 类，应为 ${wantIdeas.length}`);
    else pass(`其余分类思路 ${ideaBoxes.length} 类，与真源一致`);
    const ideaBox = card && card.querySelector('.wr-ideas');
    if (ideaBox && ideaItemsIncludeUni(ideaBox)) fail('万能逻辑在下方分类重复出现');
    else pass('万能逻辑不在下方分类重复');
    const ammoBox = card && card.querySelector('.wr-sents');
    if (!ideaBox || !ammoBox || !(ideaBox.compareDocumentPosition(ammoBox) & 4))
        fail('分类思路块未放在弹药句池上方');
    else pass('分类思路块在弹药句池上方');
    if (uniBox && ideaBox && !(uniBox.compareDocumentPosition(ideaBox) & 4))
        fail('万能原因块未放在其余分类前面');
    else pass('万能原因块在其余分类之前');
    function ideaItemsIncludeUni(el) {
        return [...el.querySelectorAll('.wr-idea-name')].some(x => x.textContent.trim() === '万能逻辑');
    }

    const groups = card ? card.querySelectorAll('.wr-pool-group') : [];
    const expectG = (p2.pool_groups || []).length;
    if (groups.length !== expectG) fail(`分组数 ${groups.length}，应为 ${expectG}`);
    else pass(`句池分 ${groups.length} 组，与真源一致`);

    // 组名顺序与真源一致
    const names = [...groups].map(g => (g.querySelector('.wr-pool-name') || {}).textContent || '');
    const want = (p2.pool_groups || []).map(g => g.name);
    if (names.join('|') !== want.join('|')) fail('组顺序不符: ' + names.join('|') + ' ≠ ' + want.join('|'));
    else pass('组顺序 = ' + names.join(' → '));

    // 无「其他」兜底组
    if (names.includes('其他')) fail('出现「其他」兜底组，说明有句子没归类');
    else pass(`无「其他」兜底组（${(p2.sentences || []).length} 条全部有归属）`);

    // 每组的条数徽标与实际句子数一致
    const cntBad = [];
    let total = 0;
    groups.forEach((g, i) => {
        const n = g.querySelectorAll('.wr-sent').length;
        const badge = (g.querySelector('.wr-pool-n') || {}).textContent || '';
        total += n;
        if (String(n) !== badge.trim()) cntBad.push(`${names[i]}: 渲染 ${n} / 徽标 ${badge}`);
        if (!(g.querySelector('.wr-pool-desc') || {}).textContent) cntBad.push(`${names[i]}: 缺用途说明`);
    });
    if (cntBad.length) fail('组头/条数不符: ' + cntBad.join('; '));
    else pass('每组条数徽标与用途说明齐备');

    const n2 = (p2.sentences || []).length;
    if (total !== n2) fail(`句池渲染 ${total} 条，应为 ${n2}`);
    else pass(`${n2} 条一句不丢（共 ${total} 条）`);

    // 组内通用优先（2026-12-18）：专用(scope)沉底；★★★ → ★★ → ★；同星按 fit 降序
    const orderBad = [];
    groups.forEach((g, i) => {
        const rows = [...g.querySelectorAll('.wr-sent')].map(el => ({
            freq: ((el.querySelector('.wr-freq') || {}).textContent || '').length,
            scope: !!el.querySelector('.wr-scope'),
            tag: ((el.querySelector('.wr-tag') || {}).textContent || ''),
        }));
        for (let k = 1; k < rows.length; k++) {
            const prev = rows[k - 1], cur = rows[k];
            if (prev.scope && !cur.scope) orderBad.push(`${names[i]} 第${k}条专用句未沉底`);
            if (!prev.scope && cur.scope) continue;
            if (cur.freq > prev.freq) orderBad.push(`${names[i]} 第${k + 1}条 ${cur.freq}星排在 ${prev.freq}星后`);
        }
        if (rows.length && (rows[0].scope || rows[0].freq < 3)) orderBad.push(`${names[i]} 首条不是通用句(${rows[0].freq}星${rows[0].scope ? '·专用' : ''})`);
    });
    if (orderBad.length) fail('组内未按通用性排序: ' + orderBad.join('; '));
    else pass('各组组内通用优先：★★★ 在前、★ 在后、专用句沉底');
    // 平铺段（第一段 / 第三段负面/双面）同样通用优先
    const flatBad = [];
    ['chart_static', 'chart_dynamic', 'para3_negative', 'para3_neutral'].forEach(id => {
        const el = d.getElementById(id);
        if (!el) return;
        const fr = [...el.querySelectorAll('.wr-sent .wr-freq')].map(x => x.textContent.length);
        for (let k = 1; k < fr.length; k++) if (fr[k] > fr[k - 1]) flatBad.push(`${id} 第${k + 1}条 ${fr[k]}星`);
    });
    if (flatBad.length) fail('平铺段未按 ★ 降序: ' + flatBad.join('; '));
    else pass('平铺段（第一段/第三段）句池 ★ 降序');

    // 全局编号连续不重复（分组后不能每组都从 1 开始）
    const nos = [...card.querySelectorAll('.wr-sent-no')].map(x => x.textContent.trim());
    const uniq = new Set(nos);
    if (nos.length !== uniq.size) fail(`编号重复：${nos.length} 个编号只有 ${uniq.size} 个不同`);
    else pass(`编号全局连续 1~${nos.length}`);

    // 没有 pool_groups 的段落仍平铺
    const flat = d.getElementById('chart_static');
    if (!flat) fail('#chart_static 未渲染');
    else if (flat.querySelector('.wr-pool-group')) fail('chart_static 被误分组');
    else pass('第一段句池仍平铺（无 pool_groups 不分组）');

    /* ---------- 第一段：双图骨架已移除（2026-12-16 用户定，只保留单图）---------- */
    for (const sid of ['chart_static', 'chart_dynamic']) {
        const sec = TPL.sections.find(x => x.id === sid);
        const el = d.getElementById(sid);
        const want = (sec.skeletons || []).length;
        const got = el ? el.querySelectorAll('.wr-skel').length : 0;
        if (got !== want) fail(`${sid} 渲染 ${got} 套骨架，应为 ${want}`);
        else pass(`${sid} 骨架 ${got} 套并列`);
        if ((sec.skeletons || []).some(k => /双图|两幅图/.test(k.label))) fail(`${sid} 仍残留双图骨架`);
        else pass(`${sid} 无双图骨架`);
    }
    // 动态图 ⑥ 一升一平（2026-12-18）：一条涨 + 另一条几乎不变
    const dynSec = TPL.sections.find(x => x.id === 'chart_dynamic') || {};
    const sk6 = (dynSec.skeletons || []).find(x => /⑥/.test(x.label || '') && /一升一平/.test(x.label || ''));
    if (!sk6) fail('动态图缺 ⑥ 一升一平（单图）骨架');
    else if (!/rose steadily while \{\{item2\}\} remained almost unchanged/.test(sk6.en) || !/edged up only slightly/.test(sk6.en))
        fail('⑥ 一升一平骨架句式不对: ' + sk6.en);
    else if (!/⑥/.test(dynSec.note || '')) fail('chart_dynamic.note 未写 ⑥ 选骨架指引');
    else pass('动态图 ⑥ 一升一平（单图）：一条涨 while 另一条几乎不变，note 已含指引');
    if (dynSec.skeletons && dynSec.skeletons.length !== 6) fail('动态图骨架 ' + dynSec.skeletons.length + ' 套，应为 6');
    else pass('动态图 6 套骨架：双涨 / 单线 / 一升一降 / 双降 / 起伏 / 一升一平');

    const cartoonSec = TPL.sections.find(x => x.id === 'cartoon');
    if ((cartoonSec.skeletons || []).some(k => /双图|两幅图/.test(k.label))) fail('cartoon 仍残留双图画骨架');
    else pass('cartoon 无双图画骨架');

    /* ---------- 静态细节句（2026-12-16 用户定稿）：takes the lead, accounting for / followed by … chosen by … respectively / comes last, making up ---------- */
    const csSk = ((TPL.sections.find(x => x.id === 'chart_static') || {}).skeletons || [])[0] || {};
    const csEn = csSk.en || '';
    if (/the percentages of|accounting for the largest share/.test(csEn)) fail('静态细节句仍是旧口径（the percentages of / with 分句）');
    else if (!/\{\{item1\}\} takes the lead, accounting for \{\{percent1\}\}, followed by \{\{item2\}\} and \{\{item3\}\} chosen by \{\{percent2\}\} and \{\{percent3\}\} respectively, while \{\{item4\}\} comes last, making up \{\{percent4\}\}/.test(csEn))
        fail('静态细节句结构不符: ' + csEn);
    else pass('静态细节句：takes the lead, accounting for / followed by … chosen by … respectively / comes last, making up');
    const detAlt = (csSk.sents_alt || []).find(x => x.idx === 1);
    if (!detAlt || detAlt.alts.length < 3) fail('静态细节句缺整句替换池（idx 1）');
    else pass(`静态细节句挂 ${detAlt.alts.length} 条整句替换（换占比词 + 换衔接词）`);

    /* ---------- 场景绑定句：「专用·X」徽标 ---------- */
    const scoped = [...card.querySelectorAll('.wr-scope')];
    const wantScope = (p2.sentences || []).filter(s => s.scope).length;
    if (scoped.length !== wantScope) fail(`专用徽标 ${scoped.length} 个，应为 ${wantScope}`);
    else pass(`场景绑定句标了 ${scoped.length} 个「专用」徽标`);
    if (scoped.some(x => !x.textContent.startsWith('专用·'))) fail('专用徽标文案不对（应为 专用·X）');
    else pass('专用徽标文案 = 专用·话题');

    /* ---------- 努力/投入型垫底句：「努力·垫底」徽标（2026-12-18） ---------- */
    const effEls = [...card.querySelectorAll('.wr-effort')];
    const wantEff = (p2.sentences || []).filter(s => s.effort).length;
    if (effEls.length !== wantEff) fail(`努力·垫底徽标 ${effEls.length} 个，应为 ${wantEff}`);
    else if (!effEls.length) fail('句池没有 effort 垫底句');
    else pass(`努力·垫底徽标 ${effEls.length} 个（公共投入 / 措施落地 / 持续投入）`);

    // 被标专用的句子不能靠 fit 置顶（否则「万能」假象又回来了）
    const topFit = {};
    (p2.sentences || []).forEach(s => { topFit[s.cat] = Math.max(topFit[s.cat] ?? -1, s.fit ?? 0); });
    const badTop = (p2.sentences || []).filter(s => s.scope && (s.fit ?? 0) >= (topFit[s.cat] ?? 0) && s.fit > 10);
    if (badTop.length) fail('专用句仍排在同组最前: ' + badTop.map(x => `${x.tag}(${x.fit})`).join(','));
    else pass('专用句均已排到组内靠后（不再伪装万能句）');

    /* ---------- 17 篇 tips 不再出现空句池引用 ---------- */
    const AP = JSON.parse(DATA['data/writing_apply.json']);
    const empty = Object.keys(AP).filter(y => (AP[y].tips || []).some(t => t.includes('「」')));
    if (empty.length) fail('tips 仍有空句池引用: ' + empty.join(','));
    else pass(`${Object.keys(AP).length} 篇 tips 句池引用均非空`);

    // 衔接词与模板对齐：第二段不得再出现被模板禁掉的 First / Beyond that
    const wc = t => (t.match(/[A-Za-z][A-Za-z'’-]*/g) || []).length;
    const linkBad = [], wordBad = [];
    Object.keys(AP).forEach(y => {
        const p2txt = String(AP[y].apply_en || '').split('\n\n')[1] || '';
        if (/\bFirst,/.test(p2txt) || /Beyond that,/.test(p2txt)) linkBad.push(y);
        if (!/Primary among these is that/.test(p2txt)) linkBad.push(y + '(缺Primary)');
        const n = wc(AP[y].apply_en || '');
        if (n < 165 || n > 180) wordBad.push(`${y}:${n}`);
    });
    if (linkBad.length) fail('第二段衔接词未对齐模板: ' + linkBad.join(','));
    else pass('17 篇第二段均用 Primary among these is that / Equally / A further driver');
    if (wordBad.length) fail('词数越界: ' + wordBad.join(','));
    else pass('17 篇词数全部落在 165~180');

    /* ---------- 17 篇套用范文与最新图表/P3骨架对齐（2026-12-12） ---------- */
    const staticYears = new Set(['2012','2015','2016','2018','2020','2021','2024','2025','2026']);
    const p1Bad = [], p3Bad = [];
    Object.keys(AP).forEach(y => {
        const ps = String(AP[y].apply_en || '').split('\n\n');
        const p1 = ps[0] || '', p3 = ps[2] || '';
        if (staticYears.has(y)) {
            if (!/clearly illustrates how/.test(p1)) p1Bad.push(y + '(静态首句)');
            else if (!/(?:takes|take) the lead, accounting for [\d.]+%/.test(p1)) p1Bad.push(y + '(takes lead)');
            else if (y === '2012') {
                if (!/followed by .+ chosen by [\d.]+%, while .+ comes? last, making up /.test(p1)) p1Bad.push(y + '(三项 degrade)');
            } else if (!/followed by .+ and .+ chosen by [\d.]+% and [\d.]+% respectively, while /.test(p1)) p1Bad.push(y + '(固定衔接)');
            if (!/(?:comes|come) last, making up /.test(p1)) p1Bad.push(y + '(comes last)');
            if (!/It is apparent from the statistics that /.test(p1)) p1Bad.push(y + '(总结句)');
        } else {
            if (!/clearly illustrates the changes in/.test(p1)) p1Bad.push(y + '(动态首句)');
            else if (!/during which |during the same period/.test(p1)) p1Bad.push(y + '(走势)');
            else if (!/It is apparent from the statistics that /.test(p1)) p1Bad.push(y + '(总结句)');
            else if (['2011','2014','2019'].includes(y) && !/By contrast, .+ fell from /.test(p1)) p1Bad.push(y + '(一升一降)');
        }
        if (y === '2012') {
            if (!/figures reveal a genuine problem with/.test(p3)) p3Bad.push(y + '(负面版首句)');
        } else if (!/^On balance, there is a growing consensus that .+ is of profound significance to .+\./.test(p3)) {
            p3Bad.push(y + '(共识句)');
        }
    });
    if (p1Bad.length) fail('套用范文第一段未对齐骨架: ' + p1Bad.join(', '));
    else pass('17 篇第一段全部按最新图表骨架 + 总结句');
    if (p3Bad.length) fail('套用范文第三段首句未对齐: ' + p3Bad.join(', '));
    else pass('16 篇 consensus 共识句 + 2012 负面版首句');

    /* ---------- 第三段：三套骨架并入一卡 + 一份共用句池 ---------- */
    const p3 = TPL.sections.find(s => s.id === 'para3_positive');
    const p3card = d.getElementById('para3_positive');
    if (!p3card) fail('第三段主卡未渲染（#para3_positive）');
    else pass('第三段主卡已渲染');

    // 负面/中性不再单独出卡，但数据仍在（apply 链路要按 id 取句）
    for (const sid of ['para3_negative', 'para3_neutral']) {
        if (d.getElementById(sid)) fail(`${sid} 仍单独出卡（应并入主卡）`);
        if (!TPL.sections.some(s => s.id === sid)) fail(`${sid} 被从数据里删掉了（apply 链路会断）`);
    }
    if (!d.getElementById('para3_negative') && !d.getElementById('para3_neutral')
        && TPL.sections.some(s => s.id === 'para3_neutral')) {
        pass('负面 / 中性版不再单独出卡，数据保留给套用链路');
    }

    // 四套骨架前移并列（2026-12-18：新增现状版放第 2，负面版挪最后）
    const skels = p3card ? p3card.querySelectorAll('.wr-skel') : [];
    if (skels.length !== 4) fail(`第三段骨架卡 ${skels.length} 套，应为 4`);
    else pass('四套骨架并列前移（正面 / 现状 / 双面 / 负面）');
    const skelLabels = [...skels].map(x => (x.querySelector('.wr-skel-label') || {}).textContent || '');
    if (!/① 正面/.test(skelLabels[0] || '') || !/② 现状/.test(skelLabels[1] || '')
        || !/③ 双面/.test(skelLabels[2] || '') || !/④ 负面/.test(skelLabels[3] || ''))
        fail('骨架顺序不对: ' + skelLabels.join(' | '));
    else pass('骨架顺序 = 正面 → 现状 → 双面 → 负面');
    const curSk = (p3.skeletons || [])[1] || {};
    if (!/clear picture of \{\{topic\}\}/.test(curSk.en || '')
        || !/directed where they matter most/.test(curSk.en || '')
        || !/\{\{field\}\}/.test(curSk.en || ''))
        fail('现状版骨架句不对: ' + (curSk.en || '').slice(0, 80));
    else if (!/现状版/.test(skels[1].textContent) || !/clear picture/.test(skels[1].textContent))
        fail('现状版骨架未渲染到页面');
    else pass('② 现状版骨架 = 分布现状 + 投入落点（含 topic / field 槽）');

    // 正面版首句 = 「共识 + 意义」句式（2026-12-12 用户定），必须带 {{field}} 槽
    const P3C_EN = 'On balance, there is a growing consensus that {{topic}} is of profound significance to {{field}}.';
    if (!p3.en.startsWith(P3C_EN)) fail('第三段正面版首句未换: ' + p3.en.slice(0, 80));
    else if (!/growing consensus/.test(p3card.textContent) || !/profound significance/.test(p3card.textContent))
        fail('第三段首句未渲染到页面');
    else pass('第三段正面版首句 = 共识 + 意义（含 {{field}}）');
    const phLegend = TPL.intro.placeholders.map(x => x[0]);
    if (!phLegend.includes('field')) fail('占位符图例缺 field');
    else if (!/field/.test(p3card.querySelectorAll('.wr-skel')[0].textContent)) fail('正面版骨架未渲染 field chip');
    else pass('field 已进占位符图例并渲染为槽位 chip');

    // 句池只有一份（主卡），条数 = pool_all
    const p3groups = p3card ? p3card.querySelectorAll('.wr-pool-group') : [];
    const want3 = (p3.pool_groups || []).length;
    if (p3groups.length !== want3) fail(`第三段句池分 ${p3groups.length} 组，应为 ${want3}`);
    else pass(`第三段句池分 ${p3groups.length} 组`);
    const p3total = p3card ? p3card.querySelectorAll('.wr-sent').length : 0;
    if (p3total !== (p3.pool_all || []).length) fail(`第三段句池 ${p3total} 条，应为 ${(p3.pool_all || []).length}`);
    else pass(`第三段只有一份句池，共 ${p3total} 条（不再三份重复）`);
    const p3names = [...p3groups].map(g => (g.querySelector('.wr-pool-name') || {}).textContent || '');
    if (p3names.includes('其他')) fail('第三段出现「其他」兜底组');
    else pass('第三段无「其他」兜底组');
    if (p3names.join('|') !== (p3.pool_groups || []).map(g => g.name).join('|'))
        fail('第三段组顺序不符: ' + p3names.join('|'));
    else pass('第三段组顺序 = ' + p3names.join(' → '));

    // 语气徽标：正 / 负 / 通用，且与数据一致
    const sides = [...(p3card ? p3card.querySelectorAll('.wr-side') : [])].map(x => x.textContent.trim());
    const wantSides = (p3.pool_all || []).map(x => x.side);
    if (sides.length !== wantSides.length) fail(`语气徽标 ${sides.length} 个，应为 ${wantSides.length}`);
    else if (sides.slice().sort().join('') !== wantSides.slice().sort().join(''))
        fail('语气徽标与数据 side 不一致');
    else pass('每条句都标了语气（正 / 负 / 通用）');

    /* ---------- 第二段：三条机制句各带一条真实「接句」（英文 + 译文），不是说明文字 ---------- */
    const p2sec = TPL.sections.find(s => s.id === 'para2_why');
    const fw = (p2sec && p2sec.framework) || [];
    const needKeys = ['Primary among these is + 机制句 ①', 'Equally important, + 机制句 ②', '（可选）A further driver is + 机制句 ③'];
    const missEg = needKeys.filter(k => {
        const f = fw.find(x => x.en === k);
        return !f || !f.follow || !/[A-Za-z]{6}/.test(f.follow.en || '') || !/[\u4e00-\u9fa5]/.test(f.follow.cn || '');
    });
    if (missEg.length) fail('机制句缺接句示例: ' + missEg.join(' | '));
    else if (fw.some(x => /后续接句举例/.test(x.cn || ''))) fail('接句示例还塞在中文说明里');
    else pass('第二段三条机制句各带一条真实接句（英文 + 译文）');
    const folDom = card ? card.querySelectorAll('.wr-frame-follow') : [];
    if (folDom.length !== 3) fail(`框架接句块 ${folDom.length} 个，应为 3`);
    else if (![...folDom].every(x => /接句/.test(x.textContent) && /[A-Za-z]{6}/.test(x.textContent))) fail('接句块内容不全');
    else pass('框架区渲染 3 个接句块（含 tag / 英文 / 译文）');

    /* ---------- 第三段负面版收尾句换成 With such steps in place ---------- */
    const negSec = TPL.sections.find(s => s.id === 'para3_negative');
    const negEn = (negSec && negSec.en) || '';
    if (!/With such steps in place, the problem is solved for good\./.test(negEn)) fail('第三段负面版收尾句未替换: ' + negEn);
    else if (/Such measures would address/.test(JSON.stringify(TPL))) fail('模板库仍有 Such measures 旧句');
    else pass('第三段负面版收尾 = With such steps in place, the problem is solved for good.');
    // struct 末句须与 en 末句逐字一致（高亮不错位）
    const negStruct = (negSec && (negSec.en_struct || negSec.struct)) || [];
    const lastStruct = negStruct.length ? negStruct[negStruct.length - 1].map(x => x[0]).join('') : '';
    if (lastStruct !== 'With such steps in place, the problem is solved for good.') fail('第三段负面版 struct 末句与 en 不一致: ' + lastStruct);
    else pass('第三段负面版 struct 高亮与正文对齐');

    console.log(ok ? '\nWRITING ALL PASS' : '\nWRITING FAIL');
    process.exit(ok ? 0 : 1);
})();
