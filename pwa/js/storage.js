/* 英语二精翻 PWA - 存储层：题库加载（内存缓存） + IndexedDB（生词本/句子收藏/进度/答题记录）
 * 改自 408 刷题 backend.js 的 openDB + dbAll/dbGet/dbPut/dbDelete 四件套。
 */

// ==================== 题库加载（内存缓存） ====================
const _yearCache = {};   // {year: data}
let _indexCache = null;  // index.json

// 带超时的 JSON fetch：网络慢/挂起时主动失败，避免页面无限"加载中"
async function fetchJSON(url, ms = 8000) {
    const ctrl = new AbortController();
    const id = setTimeout(() => ctrl.abort(), ms);
    try {
        const resp = await fetch(url, { signal: ctrl.signal });
        if (!resp.ok) throw new Error('加载失败: ' + resp.status + ' ' + url);
        return await resp.json();
    } finally {
        clearTimeout(id);
    }
}

async function loadIndex() {
    if (_indexCache) return _indexCache;
    _indexCache = await fetchJSON('data/index.json');
    return _indexCache;
}

async function loadYear(year) {
    if (_yearCache[year]) return _yearCache[year];
    const data = await fetchJSON(`data/${year}.json`);
    _yearCache[year] = data;
    return data;
}

/** 文章 id 形如 2022_text1，前4位即年份；en1_ 前缀走英语一独立目录 */
async function getArticle(aid) {
    if (typeof aid === 'string' && aid.startsWith('en1_')) {
        const m = /^en1_(\d{4})_/.exec(aid);
        const year = m ? m[1] : aid.slice(4, 8);
        return getEn1Article(year, aid);
    }
    const year = parseInt(aid.slice(0, 4), 10);
    if (!year) return null;
    const data = await loadYear(year);
    return (data.articles || []).find(a => a.id === aid) || null;
}

// ==================== 英语一（EN1）题库：独立目录 data/en1/${year}.json ====================
const _en1YearCache = {};   // {year: data}
let _en1IndexCache = null;  // en1_index.json

async function loadEn1Year(year) {
    if (_en1YearCache[year]) return _en1YearCache[year];
    const data = await fetchJSON(`data/en1/${year}.json`);
    _en1YearCache[year] = data;
    return data;
}

async function getEn1Article(year, aid) {
    try {
        const data = await loadEn1Year(year);
        return (data.articles || []).find(a => a.id === aid) || null;
    } catch (e) {
        console.warn(e);
        return null;
    }
}

async function loadEn1Index() {
    if (_en1IndexCache) return _en1IndexCache;
    _en1IndexCache = await fetchJSON('data/en1_index.json');
    return _en1IndexCache;
}

// 文章类型显示名
const TYPE_NAMES = {
    text1: '阅读 Text1', text2: '阅读 Text2', text3: '阅读 Text3', text4: '阅读 Text4',
    cloze: '完形填空', newtype: '新题型',
    translation: '翻译', writing_a: '写作 PartA', writing_b: '写作 PartB'
};

// ==================== IndexedDB ====================
const DB_NAME = 'english2';
// v2：新增 article_notes（文章备注）。升版本只是触发 onupgradeneeded，
// 真正的建表是幂等的（只补缺失的 store），老数据不受影响。
const DB_VER = 2;
let _dbPromise = null;

function openDB() {
    if (_dbPromise) return _dbPromise;
    _dbPromise = new Promise((resolve, reject) => {
        const req = indexedDB.open(DB_NAME, DB_VER);
        let settled = false;
        const done = (fn, arg) => {
            if (settled) return;
            settled = true;
            clearTimeout(timer);
            fn(arg);
        };
        // open 既不 success 也不 error 的场景只有一种：升级被别的标签页挡住（onblocked）。
        // 没有超时兜底的话这个 Promise 会永远挂着，表现为「作答恢复不出来、做题也不落库」，
        // 而握着旧版连接的那个标签页一切正常——很难自查，所以这里必须给明确报错。
        const timer = setTimeout(() => done(() => {
            _dbPromise = null;
            reject(new Error('打开本地数据库超时：多半是本站其它标签页挡住了升级，请关掉其它标签页后刷新'));
        }), 10000);
        req.onblocked = () => done(() => {
            _dbPromise = null;
            reject(new Error('数据库升级被其它标签页挡住：请关掉本站其它标签页后刷新本页'));
        });
        req.onupgradeneeded = () => {
            const db = req.result;
            // 幂等建库：只新增缺失的 store，不动老数据
            if (!db.objectStoreNames.contains('vocab')) {
                db.createObjectStore('vocab', { keyPath: 'word' });
            }
            if (!db.objectStoreNames.contains('fav_sentences')) {
                db.createObjectStore('fav_sentences', { keyPath: 'sentence_id' });
            }
            if (!db.objectStoreNames.contains('article_progress')) {
                db.createObjectStore('article_progress', { keyPath: 'article_id' });
            }
            if (!db.objectStoreNames.contains('quiz_answers')) {
                db.createObjectStore('quiz_answers', { keyPath: 'question_id' });
            }
            if (!db.objectStoreNames.contains('article_notes')) {
                db.createObjectStore('article_notes', { keyPath: 'article_id' });
            }
        };
        req.onsuccess = () => done(() => {
            const db = req.result;
            // 别的标签页要升级时立刻让路，否则两边互相卡死——这正是升级被挡的源头。
            // close 后把缓存清掉，下次调用会重新打开（拿到新版本）。
            db.onversionchange = () => { db.close(); _dbPromise = null; };
            resolve(db);
        });
        req.onerror = () => done(() => {
            _dbPromise = null;
            reject(req.error || new Error('打开本地数据库失败'));
        });
    });
    return _dbPromise;
}

/** 自检：库版本 + 各表条数 + 最近几条作答。console 里执行 `await diagDB()`
 *  可以直接回答「作答记录到底还在不在」。 */
async function diagDB() {
    const db = await openDB();
    const out = { version: db.version, stores: {}, recent: [] };
    for (const s of ['vocab', 'fav_sentences', 'article_progress', 'quiz_answers', 'article_notes']) {
        if (!db.objectStoreNames.contains(s)) { out.stores[s] = '缺表'; continue; }
        const rows = await dbAll(s);
        out.stores[s] = rows.length;
        if (s === 'quiz_answers') {
            out.recent = rows.slice(-6).map(r =>
                `${r.article_id} ${r.question_id} 你选${r.user_answer} ${r.is_correct ? '√' : '×'}`);
        }
    }
    console.table(out.stores);
    if (out.recent.length) console.log('最近作答：\n' + out.recent.join('\n'));
    return out;
}

// Promise 化的通用读写
async function dbAll(store) {
    const db = await openDB();
    return new Promise((res, rej) => {
        const r = db.transaction(store).objectStore(store).getAll();
        r.onsuccess = () => res(r.result);
        r.onerror = () => rej(r.error);
    });
}

async function dbGet(store, key) {
    const db = await openDB();
    return new Promise((res, rej) => {
        const r = db.transaction(store).objectStore(store).get(key);
        r.onsuccess = () => res(r.result);
        r.onerror = () => rej(r.error);
    });
}

async function dbPut(store, val) {
    const db = await openDB();
    return new Promise((res, rej) => {
        const tx = db.transaction(store, 'readwrite');
        const r = tx.objectStore(store).put(val);
        r.onsuccess = () => res(r.result);
        tx.onerror = () => rej(tx.error);
    });
}

async function dbDelete(store, key) {
    const db = await openDB();
    return new Promise((res, rej) => {
        const tx = db.transaction(store, 'readwrite');
        tx.objectStore(store).delete(key);
        tx.oncomplete = () => res();
        tx.onerror = () => rej(tx.error);
    });
}

/** 单事务批量写（一次性 put 多个记录），避免逐条 await dbPut 造成的"事务洪水" */
async function dbPutMany(store, vals) {
    if (!vals || !vals.length) return;
    const db = await openDB();
    await new Promise((res, rej) => {
        const tx = db.transaction(store, 'readwrite');
        const os = tx.objectStore(store);
        for (const v of vals) os.put(v);
        tx.oncomplete = res;
        tx.onerror = () => rej(tx.error);
    });
}

function now() {
    const d = new Date(), p = n => String(n).padStart(2, '0');
    return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`;
}

/** 全局自增序号：保证加入顺序稳定（added_at 秒级相同会乱序），存 localStorage */
function nextSeq() {
    const v = (parseInt(localStorage.getItem('en2_vocabSeq') || '0', 10) || 0) + 1;
    localStorage.setItem('en2_vocabSeq', String(v));
    return v;
}

// ==================== 词书（多词书系统） ====================
// 词书元数据存 localStorage；词-词书归属存 vocab 记录的 decks 数组（随备份导出）。
const DEFAULT_DECK_ID = 'default';
const ALL_DECKS = '__all__';

/** 读取词书列表（始终保证内置「我的生词本」存在且置顶） */
function getDecks() {
    let list;
    try { list = JSON.parse(localStorage.getItem('en2_decks') || 'null'); } catch (e) { list = null; }
    if (!Array.isArray(list)) list = [];
    if (!list.some(d => d.id === DEFAULT_DECK_ID)) {
        list.unshift({ id: DEFAULT_DECK_ID, name: '我的生词本', builtin: true, order: 0, created_at: now() });
    }
    return list;
}
function saveDecks(list) { localStorage.setItem('en2_decks', JSON.stringify(list)); }
function ensureDefaultDeck() { saveDecks(getDecks()); }
function getDeck(id) { return getDecks().find(d => d.id === id) || null; }
function deckName(id) { const d = getDeck(id); return d ? d.name : '未知词书'; }

/** 当前收藏/记录目标词书 id（默认内置词书） */
function getActiveDeck() {
    const id = localStorage.getItem('en2_activeDeck') || DEFAULT_DECK_ID;
    return getDeck(id) ? id : DEFAULT_DECK_ID;
}
function setActiveDeck(id) { localStorage.setItem('en2_activeDeck', id); }

/** 背单词过滤的词书 id（默认全部） */
function getStudyDeck() {
    const id = localStorage.getItem('en2_studyDeck') || ALL_DECKS;
    return (id === ALL_DECKS || getDeck(id)) ? id : ALL_DECKS;
}
function setStudyDeck(id) { localStorage.setItem('en2_studyDeck', id); }

/** 精翻点词「加入生词本」的目标词书：背词范围指定了具体词书就用它，否则用收藏目标词书 */
function getVocabTarget() {
    const study = getStudyDeck();
    return study === ALL_DECKS ? getActiveDeck() : study;
}

/** 新建词书，返回新 id */
function createDeck(name) {
    name = String(name || '').trim();
    if (!name) return null;
    const list = getDecks();
    const id = 'd' + Date.now().toString(36) + Math.random().toString(36).slice(2, 5);
    list.push({ id, name, builtin: false, order: list.length, created_at: now() });
    saveDecks(list);
    return id;
}
function renameDeck(id, name) {
    name = String(name || '').trim();
    if (!name) return;
    const list = getDecks();
    const d = list.find(x => x.id === id);
    if (d) { d.name = name; saveDecks(list); }
}

/** 确保一个固定 id 的内置词书存在（已存则直接返回；可删、重导幂等），返回该 id。 */
function ensureDeck(id, name) {
    const list = getDecks();
    if (!list.some(d => d.id === id)) {
        list.push({ id, name, builtin: false, order: list.length, created_at: now() });
        saveDecks(list);
    }
    return id;
}
/** 删除词书（内置禁删）：从所有 vocab.decks 移除该 id，空记录随之删除 */
async function deleteDeck(id) {
    if (id === DEFAULT_DECK_ID) return;
    saveDecks(getDecks().filter(d => d.id !== id));
    for (const v of await dbAll('vocab')) {
        const decks = Array.isArray(v.decks) ? v.decks : [DEFAULT_DECK_ID];
        if (!decks.includes(id)) continue;
        const nd = decks.filter(x => x !== id);
        if (nd.length) { v.decks = nd; await dbPut('vocab', v); }
        else await dbDelete('vocab', v.word);
    }
    if (getActiveDeck() === id) setActiveDeck(DEFAULT_DECK_ID);
    if (getStudyDeck() === id) setStudyDeck(ALL_DECKS);
}

/** 一次性迁移：给历史无 decks 字段的生词补 ['default']（带完成标记）。
 *  每个迁移用 dbPutMany 单事务批量写，几百上千词也只开一次事务，不再洪水式逐条写。 */
async function migrateVocabDecks() {
    ensureDefaultDeck();
    // 1) 历史无 decks 字段 → 补 ['default']
    if (localStorage.getItem('en2_decksMigrated') !== '1') {
        const all = await dbAll('vocab');
        const changed = all
            .filter(v => !Array.isArray(v.decks) || !v.decks.length)
            .map(v => ({ ...v, decks: [DEFAULT_DECK_ID] }));
        if (changed.length) await dbPutMany('vocab', changed);
        localStorage.setItem('en2_decksMigrated', '1');
    }
    // 2) fav 星标并入当前收藏词书（单事务）
    if (localStorage.getItem('en2_favMigrated') !== '1') {
        const target = getActiveDeck();
        const all = await dbAll('vocab');
        const changed = [];
        for (const v of all) {
            if (!v.fav) continue;
            const decks = new Set(Array.isArray(v.decks) ? v.decks : [DEFAULT_DECK_ID]);
            decks.add(target);
            const nv = { ...v, decks: [...decks] };
            delete nv.fav;
            changed.push(nv);
        }
        if (changed.length) await dbPutMany('vocab', changed);
        localStorage.setItem('en2_favMigrated', '1');
    }
    // 3) 补齐 seq（按来源顺序重排，单事务一次写）
    if (localStorage.getItem('en2_seqMigrated') !== '2') {
        const all = (await dbAll('vocab'));
        const key = v => {
            const aid = v.article_id || '';
            const m = /_s(\d+)$/.exec(v.sentence_id || '');
            if (!aid) return 'zzzzzz_' + (v.added_at || '');
            return aid + '_' + (m ? String(m[1]).padStart(5, '0') : '');
        };
        all.sort((a, b) => key(a).localeCompare(key(b)) || (a.added_at || '').localeCompare(b.added_at || ''));
        const changed = all.map(v => ({ ...v, seq: nextSeq() }));
        await dbPutMany('vocab', changed);
        localStorage.setItem('en2_seqMigrated', '2');
    }
}

// ==================== 业务操作 ====================

/** 生词本：加词（word 已存在则更新释义并并入词书；保留已有复习状态 srs） */
async function addVocab(word, meaning, phonetic, sentenceId, articleId, exampleEn, exampleCn, deckId) {
    deckId = deckId || getActiveDeck();
    const old = await dbGet('vocab', word);
    const decks = new Set(Array.isArray(old && old.decks) ? old.decks : (old ? [DEFAULT_DECK_ID] : []));
    decks.add(deckId);
    await dbPut('vocab', {
        word, meaning, phonetic: phonetic || '',
        sentence_id: sentenceId, article_id: articleId,
        example_en: exampleEn || (old && old.example_en) || '',
        example_cn: exampleCn || (old && old.example_cn) || '',
        srs: old && old.srs ? old.srs : undefined,
        decks: [...decks],
        seq: (old && old.seq) || nextSeq(),
        added_at: (old && old.added_at) || now()
    });
}

/** 批量加词到某词书（单事务）：已存在只并入词书、不覆盖释义/srs。返回新增到该词书的数量 */
async function addWordsBulk(items, deckId) {
    deckId = deckId || getActiveDeck();
    const db = await openDB();
    const existing = {};
    (await dbAll('vocab')).forEach(v => { existing[v.word] = v; });
    const puts = [];
    let added = 0;
    for (const it of items) {
        const word = it.word;
        if (!word) continue;
        const old = existing[word];
        if (old) {
            const decks = new Set(Array.isArray(old.decks) ? old.decks : [DEFAULT_DECK_ID]);
            if (!decks.has(deckId)) { decks.add(deckId); old.decks = [...decks]; puts.push(old); added++; }
        } else {
            puts.push({
                word, meaning: it.meaning || '', phonetic: it.phonetic || '',
                sentence_id: it.sentence_id || '', article_id: it.article_id || '',
                example_en: it.example_en || '', example_cn: it.example_cn || '',
                srs: undefined, decks: [deckId], seq: nextSeq(), added_at: now()
            });
            added++;
        }
    }
    await new Promise((res, rej) => {
        const tx = db.transaction('vocab', 'readwrite');
        for (const p of puts) tx.objectStore('vocab').put(p);
        tx.oncomplete = res; tx.onerror = () => rej(tx.error);
    });
    return added;
}

/** 从某词书移出该词；decks 空则删除整条记录 */
async function removeVocabFromDeck(word, deckId) {
    const v = await dbGet('vocab', word);
    if (!v) return;
    const decks = (Array.isArray(v.decks) ? v.decks : [DEFAULT_DECK_ID]).filter(x => x !== deckId);
    if (decks.length) { v.decks = decks; await dbPut('vocab', v); }
    else await dbDelete('vocab', word);
}

/** 切换某词在指定词书的归属，返回切换后是否在该书。
 *  移除到空时回退到内置词书，绝不删除记录（避免背词途中单词凭空消失）。 */
async function toggleWordInDeck(word, deckId) {
    const v = await dbGet('vocab', word);
    if (!v) return false;
    const decks = new Set(Array.isArray(v.decks) ? v.decks : [DEFAULT_DECK_ID]);
    if (decks.has(deckId)) {
        decks.delete(deckId);
        if (decks.size === 0) decks.add(DEFAULT_DECK_ID);
        v.decks = [...decks]; await dbPut('vocab', v); return false;
    }
    decks.add(deckId); v.decks = [...decks]; await dbPut('vocab', v); return true;
}

/** 取某词书的生词（__all__ 返回全部；缺省 decks 视为 default） */
async function vocabByDeck(deckId) {
    const all = await dbAll('vocab');
    if (!deckId || deckId === ALL_DECKS) return all;
    return all.filter(v => (Array.isArray(v.decks) ? v.decks : [DEFAULT_DECK_ID]).includes(deckId));
}

/** 各词书生词计数：{__all__:n, deckId:n, ...} */
async function deckCounts() {
    const counts = { [ALL_DECKS]: 0 };
    for (const v of await dbAll('vocab')) {
        counts[ALL_DECKS]++;
        const decks = Array.isArray(v.decks) ? v.decks : [DEFAULT_DECK_ID];
        for (const id of decks) counts[id] = (counts[id] || 0) + 1;
    }
    return counts;
}

/** 某词书学习统计（基于 vocab.srs）：
 *  total 总数 / newCount 未学 / learning 学习中 / mastered 已掌握(interval≥21天) / dueToday 今日待复习 */
async function deckStats(deckId) {
    const all = await vocabByDeck(deckId);
    const today = new Date().toISOString().slice(0, 10);
    let newCount = 0, learning = 0, mastered = 0, dueToday = 0;
    for (const v of all) {
        const s = v.srs;
        if (!s) { newCount++; continue; }
        if ((s.interval || 0) >= 21) mastered++; else learning++;
        if (s.due && s.due <= today) dueToday++;
    }
    return { total: all.length, newCount, learning, mastered, dueToday };
}

/** 句子收藏切换，返回收藏后状态 */
async function toggleFavSentence(sent, articleId) {
    const existing = await dbGet('fav_sentences', sent.id);
    if (existing) {
        await dbDelete('fav_sentences', sent.id);
        return false;
    }
    await dbPut('fav_sentences', { sentence_id: sent.id, article_id: articleId, en: sent.en, cn: sent.cn, added_at: now() });
    return true;
}

/** 学习进度：记录文章内最后停留的句子 */
async function saveProgress(articleId, sentenceId) {
    await dbPut('article_progress', { article_id: articleId, last_sentence_id: sentenceId, updated_at: now() });
}

/** 答题记录 */
async function saveAnswer(questionId, articleId, userAnswer, isCorrect) {
    await dbPut('quiz_answers', { question_id: questionId, article_id: articleId, user_answer: userAnswer, is_correct: isCorrect ? 1 : 0, answered_at: now() });
}

/** 清空某篇文章的全部作答记录 */
async function clearAnswers(articleId) {
    const all = await dbAll('quiz_answers');
    for (const a of all) {
        if (a.article_id === articleId) await dbDelete('quiz_answers', a.question_id);
    }
}

// ==================== 数据备份：导出 / 导入 ====================
// ==================== 文章备注（article_notes） ====================
/* 每篇文章一段自由文本，顶栏「备注」小块点开即写。keyPath = article_id，
 * 英一（en1_ 前缀）与英二共用同一张表，跟着备份一起导出/导入。
 */
async function getArtNote(aid) {
    if (!aid) return '';
    try {
        const r = await dbGet('article_notes', aid);
        return r && r.text ? r.text : '';
    } catch (e) {
        console.warn('读取备注失败', e);
        return '';
    }
}

/** 存备注。传空串等于清空（记录保留，text 置空，便于备份里追溯）。 */
async function saveArtNote(aid, text) {
    if (!aid) return false;
    try {
        await dbPut('article_notes', { article_id: aid, text: text || '', updated_at: now() });
        return true;
    } catch (e) {
        console.warn('保存备注失败', e);
        return false;
    }
}

async function backupExport() {
    const payload = {
        version: 1, exported_at: now(), source: 'english-reading',
        vocab: await dbAll('vocab'),
        fav_sentences: await dbAll('fav_sentences'),
        article_progress: await dbAll('article_progress'),
        quiz_answers: await dbAll('quiz_answers'),
        article_notes: await dbAll('article_notes'),
        decks: getDecks(),
        active_deck: getActiveDeck(),
        expressions_fav: (() => { try { return JSON.parse(localStorage.getItem('ex_fav_v1') || '[]'); } catch (e) { return []; } })()
    };
    const blob = new Blob([JSON.stringify(payload, null, 1)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = '英二精翻备份-' + new Date().toISOString().slice(0, 10) + '.json';
    a.click();
    URL.revokeObjectURL(a.href);
}

async function backupImport(input) {
    const f = input.files && input.files[0];
    if (!f) return;
    const rd = new FileReader();
    rd.onload = async () => {
        try {
            const body = JSON.parse(rd.result);
            // 兼容「词句练习收藏」单独导出的 JSON（纯 en|zh 字符串数组）：只合并收藏，不动其它数据
            if (Array.isArray(body) && body.every(x => typeof x === 'string' && x.indexOf('|') > 0)) {
                let cur = [];
                try { cur = JSON.parse(localStorage.getItem('ex_fav_v1') || '[]'); } catch (e) { cur = []; }
                if (!Array.isArray(cur)) cur = [];
                const merged = [...new Set(cur.concat(body))];
                localStorage.setItem('ex_fav_v1', JSON.stringify(merged));
                toast('收藏导入成功，新增 ' + (merged.length - cur.length) + ' 条');
                input.value = '';
                return;
            }
            if (!Array.isArray(body.vocab)) throw new Error('备份文件格式不正确');
            const db = await openDB();
            for (const store of ['vocab', 'fav_sentences', 'article_progress', 'quiz_answers', 'article_notes']) {
                const rows = Array.isArray(body[store]) ? body[store] : [];
                await new Promise((res, rej) => {
                    const tx = db.transaction(store, 'readwrite');
                    tx.objectStore(store).clear();
                    for (const r of rows) tx.objectStore(store).put(r);
                    tx.oncomplete = res; tx.onerror = () => rej(tx.error);
                });
            }
            // 词书元数据（localStorage）一并还原；清除迁移标记以便下次加载补齐缺失的 decks
            if (Array.isArray(body.decks)) localStorage.setItem('en2_decks', JSON.stringify(body.decks));
            if (body.active_deck) localStorage.setItem('en2_activeDeck', body.active_deck);
            // 词句练习收藏：合并而非覆盖，避免导入旧备份清掉本机已有收藏
            if (Array.isArray(body.expressions_fav)) {
                let cur = [];
                try { cur = JSON.parse(localStorage.getItem('ex_fav_v1') || '[]'); } catch (e) { cur = []; }
                if (!Array.isArray(cur)) cur = [];
                const merged = [...new Set(cur.concat(body.expressions_fav.filter(x => typeof x === 'string')))];
                localStorage.setItem('ex_fav_v1', JSON.stringify(merged));
            }
            localStorage.removeItem('en2_decksMigrated');
            toast('导入成功，即将刷新…');
            setTimeout(() => location.reload(), 1000);
        } catch (e) {
            toast('导入失败: ' + e.message);
        }
        input.value = '';
    };
    rd.readAsText(f);
}

/** 导出错题清单（按题型聚合，CSV）
 *  从 IndexedDB 的 quiz_answers 拉所有 is_correct===0 的记录，
 *  按 qtype 分组、按错题数从多到少排序，
 *  下载为 CSV（Excel 可打开）+ 同步弹窗展示统计。
 *  用途：让你把错题清单直接贴给 ZCode，做方法导图「题型」列的"个人化"题号替换。
 */
async function exportWrong() {
    const all = await dbAll('quiz_answers');
    const wrong = all.filter(a => !a.is_correct);
    if (!wrong.length) {
        alert('暂无错题记录（你还没在 PWA 做过题，或者全部答对了）');
        return;
    }
    // 按「科目/年份」去重拉题库拿 qtype：en1_ 前缀 = 英语一，走 data/en1/${y}.json
    const byId = {};
    for (const a of wrong) if (a.question_id) byId[a.question_id] = a;
    const need = new Set();
    for (const a of wrong) {
        const m = (a.article_id || '').match(/^(en1_)?(\d{4})/);
        if (m) need.add((m[1] ? 'en1/' : '') + m[2]);
    }
    const byType = {};   // {qtype: [{tag, stem, answer, user}]}
    for (const key of need) {
        let data;
        try { data = await (await fetch(`data/${key}.json`)).json(); }
        catch (e) { console.warn(`跳过 ${key}.json：${e.message}`); continue; }
        for (const art of (data.articles || [])) {
            for (const q of (art.questions || [])) {
                const myWrong = byId[q.id];
                if (!myWrong) continue;
                // 英二 2022_text1_q3 ｜ 英一 en1_2022_newtype_q41 / en1_2022_cloze_q01
                const m = q.id.match(/^(en1_)?(\d{4})_(?:text(\d)|(newtype|cloze))_q(\d+)/);
                if (!m) continue;
                const tname = m[3] ? ('T' + m[3]) : (m[4] === 'newtype' ? '新题型' : '完形');
                const tag = (m[1] ? '英一' : '') + m[2] + tname + '-' + m[5];
                (byType[q.qtype || '未分类'] = byType[q.qtype || '未分类'] || []).push({
                    tag,
                    stem: (q.stem || '').slice(0, 80),
                    answer: q.answer || '',
                    my: myWrong.user_answer || '',
                    qid: q.id
                });
            }
        }
    }
    if (!Object.keys(byType).length) {
        alert('错题记录没法匹配到题库（题目 id 已变化）');
        return;
    }
    // 按错题数降序
    const types = Object.entries(byType).sort((a, b) => b[1].length - a[1].length);
    // 生成 CSV
    const esc = s => `"${String(s).replace(/"/g, '""')}"`;
    const lines = ['题型,题号,题干(前80字),你的答案,正确答案,question_id'];
    for (const [t, arr] of types) {
        for (const r of arr) {
            lines.push([t, r.tag, r.stem, r.my, r.answer, r.qid].map(esc).join(','));
        }
    }
    const csv = '\uFEFF' + lines.join('\n');   // 加 BOM 让 Excel 正确识别 UTF-8
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    // 文件名不写死科目：导出内容可能同时含英一（英一2022新题型-41）与英二
    a.download = '考研错题-' + new Date().toISOString().slice(0, 10) + '.csv';
    a.click();
    URL.revokeObjectURL(a.href);
    // 弹个汇总方便直接复制贴给我
    const summary = '=== 你的错题（按题型，错的多的在前）===\n' +
        types.map(([t, arr]) => `\n【${t}】共 ${arr.length} 题\n` + arr.map(r => r.tag).join(', ')).join('\n') +
        '\n\n总错题数：' + types.reduce((s, [, a]) => s + a.length, 0);
    console.log(summary);
    if (navigator.clipboard) {
        try { await navigator.clipboard.writeText(summary); } catch (e) {}
    }
    alert('已下载错题 CSV 到本机。\n\n汇总已尝试复制到剪贴板（请检查）；如未复制，下面这段在 console 也可查看：\n\n' +
        types.map(([t, arr]) => `【${t}】${arr.length} 题：${arr.map(r => r.tag).join(', ')}`).join('\n'));
}

// ==================== Service Worker 注册 ====================
if ('serviceWorker' in navigator) {
    // updateViaCache:'none'：每次都去网络检查 sw.js 是否有变化，不被 GitHub Pages 的 HTTP 缓存挡住
    // controllerchange 自动刷新：新 SW 接管页面后立即 reload，让当前页面用上新缓存（避免刷新多次仍是旧版）
    const hadController = !!navigator.serviceWorker.controller;
    let swReloading = false;
    navigator.serviceWorker.addEventListener('controllerchange', () => {
        if (!hadController) return;        // 首次安装不强制刷新（已是最新）
        if (swReloading) return;           // 防止重载循环
        swReloading = true;
        // 新 SW 已接管：顶部提示 + 延迟刷新，避免阅读中被无提示的刷新打断
        //（此前直接 location.reload()，用户点“全文翻译”等操作时恰好撞上 SW 更新会被误以为按钮触发了刷新）
        try {
            const tip = document.createElement('div');
            tip.setAttribute('id', 'swUpdateTip');
            Object.assign(tip.style, {
                position: 'fixed', top: '0', left: '0', right: '0', zIndex: '99999',
                background: 'rgba(32,36,40,0.92)', color: '#fff',
                fontSize: '13px', textAlign: 'center', padding: '7px 12px',
                boxShadow: '0 2px 10px rgba(0,0,0,0.3)', letterSpacing: '0.3px'
            });
            tip.textContent = '💡 已更新到新版本，2 秒后自动刷新…';
            (document.body || document.documentElement).appendChild(tip);
        } catch (e) { /* 提示失败也照常刷新 */ }
        setTimeout(() => location.reload(), 2000);
    });
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' })
            .catch(e => console.warn('SW注册失败（file:// 下属正常，请用 start.bat 启动）', e));
    });
}
